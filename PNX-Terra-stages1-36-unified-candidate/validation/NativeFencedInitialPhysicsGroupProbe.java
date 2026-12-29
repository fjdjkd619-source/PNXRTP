package org.powernukkitx.terra.validation;

import io.netty.buffer.Unpooled;
import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.ReadOptions;
import org.powernukkitx.block.*;
import org.powernukkitx.entity.item.EntityFallingBlock;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.OwnedNormalUpdateBatch;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.terra.crosschunk.physics.*;
import java.io.ByteArrayInputStream;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/**
 * Actual native four-chunk private publication fixture around (15,15).
 * Controlled dry gravity pool crosses all four chunk boundaries. Test-only
 * reentry of previously completed native chunks is NOT a production path.
 * Every participant's receipt and actual terrain is persisted in one sync
 * LevelDB batch. All two-layer blocks in all four owners are hashed, not
 * only the altered pool. This does not certify external cascades/fluids,
 * general actor removal, or full production recovery.
 */
public final class NativeFencedInitialPhysicsGroupProbe extends PluginBase {
    static final List<ChunkPos> OWNERS=List.of(new ChunkPos(18,18),new ChunkPos(18,19),new ChunkPos(19,18),new ChunkPos(19,19));
    static final List<ChunkPos> REQUESTED=List.of(new ChunkPos(18,18));
    static final String WORLD="world|20261228|dimension=0";
    static final String KEY=InitialPhysicsGroupReceipt.EXTRA_DATA_KEY;
    static final int LOW_X=299,HIGH_X=308,LOW_Z=299,HIGH_Z=308,FLOOR=190,TOP=200;
    record Col(int x,int z,int start,int count){}
    static final List<Col> COLUMNS=List.of(new Col(303,303,195,2),new Col(304,303,196,1),
            new Col(303,304,194,3),new Col(304,304,195,2));
    static final List<PhysicsIntent> ROOTS=COLUMNS.stream().map(c->new PhysicsIntent(c.x(),c.start()-1,c.z(),true)).toList();
    static final int GRAVEL_COUNT=COLUMNS.stream().mapToInt(Col::count).sum();
    static final BlockState STONE=BlockStone.PROPERTIES.getDefaultState(),AIR=BlockAir.STATE,GRAVEL=BlockGravel.PROPERTIES.getDefaultState();
    private Level.ChunkPrewarmView retain;
    private OwnedNormalUpdateBatch batch;
    private boolean drained=false;
    private Map<ChunkPos,IChunk> chunks;
    private Map<ChunkPos,String> initialRawActorDigests;
    private InitialPhysicsGroupReceipt initial;
    private GenerationPublicationHold hold;
    private Level level;
    private String mode;
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static MessageDigest sha(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    static String hex(byte[] b){return HexFormat.of().formatHex(b);}
    @Override public void onDisable(){if(batch!=null)batch.close();if(retain!=null)retain.close();}
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{
                must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked diagnostic only");
                must(getServer().getOnlinePlayers().isEmpty(),"no real players");
                level=getServer().getDefaultLevel();must(level.getName().equals("world")&&level.getSeed()==20261228&&level.getDimension()==0,"fixture world");
                mode=System.getProperty("pnxterra.privategroup.mode","");
                Map<ChunkPos,CompletableFuture<IChunk>> requested=new TreeMap<>();
                for(var p:OWNERS)requested.put(p,level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE));
                CompletableFuture.allOf(requested.values().toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                    if(error!=null&&!mode.equals("group-fenced-inspect-held")){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",error);return;}
                    try{
                        if(mode.equals("group-fenced-inspect-held")){
                            chunks=new TreeMap<>();for(var p:OWNERS){must(requested.get(p).isCompletedExceptionally(),"cold held COMPLETE returned");var c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());must(c!=null&&c.hasPersistentGenerationPublicationHold()&&!c.isInitiated()&&!c.isAvailable()&&level.getChunkIfLoaded(p.x(),p.z())==null,"cold held exposed");chunks.put(p,c);}
                            inspectHeld();return;
                        }
                        chunks=new TreeMap<>();requested.forEach((p,f)->chunks.put(p,f.join()));
                        run();
                    }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
                }));
            }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
        },20);
    }
    private LevelDBProvider provider(){return (LevelDBProvider)chunks.get(OWNERS.getFirst()).getProvider();}
    private List<IChunk> group(){return OWNERS.stream().map(chunks::get).toList();}
    private void checkIdentities(){
        for(var p:OWNERS){var c=chunks.get(p);
            must(c==level.getChunkIfLoaded(p.x(),p.z())&&c.getGenerationState()==ChunkGenerationState.COMPLETE&&c.isInitiated()&&c.isLoaded(),"exact native COMPLETE owner");
        }
    }
    private void makePrivate(){
        retain=level.beginChunkPrewarm();
        for(var p:OWNERS){
            Chunk c=(Chunk)chunks.get(p);
            must(retain.retainLoadedChunk(p.x(),p.z())&&level.isChunkInUse(Level.chunkHash(p.x(),p.z())),"retained owner");
            must(c.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION),"test-only private reentry");
            must(c.beginGenerationPublication()&&c.isGenerationPublicationPending()&&!c.isAvailable(),"private owner");
        }
    }
    private void checkPrivate(){
        checkIdentities();
        for(var p:OWNERS){Chunk c=(Chunk)chunks.get(p);
            must(c.isGenerationPublicationPending()&&!c.isAvailable()&&level.isChunkInUse(Level.chunkHash(p.x(),p.z())),"published or unretained group owner");
        }
    }
    static boolean pool(int x,int y,int z){return x>=LOW_X&&x<=HIGH_X&&z>=LOW_Z&&z<=HIGH_Z&&y>=FLOOR&&y<=TOP;}
    static BlockState expected(int x,int y,int z,int layer,boolean landed){
        if(layer==1)return AIR;
        if(y==FLOOR||x==LOW_X||x==HIGH_X||z==LOW_Z||z==HIGH_Z)return STONE;
        for(var col:COLUMNS)if(x==col.x()&&z==col.z()){
            int start=landed?FLOOR+1:col.start();
            if(y>=start&&y<start+col.count())return GRAVEL;
        }
        return AIR;
    }
    private void placePool(){
        for(int x=LOW_X;x<=HIGH_X;x++)for(int z=LOW_Z;z<=HIGH_Z;z++)for(int y=FLOOR;y<=TOP;y++){
            var c=chunks.get(ChunkPos.fromBlock(x,z));
            c.setBlockState(x&15,y,z&15,expected(x,y,z,0,false),0);
            c.setBlockState(x&15,y,z&15,AIR,1);
        }
    }
    static ChunkSection decode(byte[] payload,int sy){
        if(payload==null)return null;
        var buf=Unpooled.wrappedBuffer(payload);
        try{
            int version=buf.readUnsignedByte(),layers=buf.readUnsignedByte(),stored=buf.readByte();
            must(version==9&&stored==sy&&layers>=1&&layers<=2,"bad native section");
            var section=new ChunkSection((byte)sy);
            for(int l=0;l<layers;l++)section.blockLayer()[l].readFromStoragePersistent(buf,h->{
                BlockState state=Registries.BLOCKSTATE.get(h);
                if(state==null||state.getIdentifier().equals("minecraft:unknown"))throw new IllegalStateException("unknown raw block");
                return state;
            });
            must(!buf.isReadable(),"trailing native section");return section;
        }finally{buf.release();}
    }
    /** Positional canonical digest of every native block in both layers.
     * An initial/landed substitution only replaces the known pool; outside it
     * all native values must independently match between transitions. */
    private String terrainDigest(ChunkPos p,boolean raw,Boolean expectedPool)throws Exception{
        var c=chunks.get(p);var db=provider().getStorage().getDb();
        var hash=sha();hash.update("pnxterra-group-native-terrain-v1\0".getBytes(StandardCharsets.US_ASCII));
        var memo=new IdentityHashMap<BlockState,byte[]>();
        ByteBuffer coords=ByteBuffer.allocate(20);
        for(int sy=-4;sy<=19;sy++){
            ChunkSection section=raw?decode(db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(p.x(),p.z(),sy), new ReadOptions().verifyChecksums(true)),sy):null;
            for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int l=0;l<2;l++){
                int wx=p.x()*16+x,wz=p.z()*16+z,y=sy*16+ly;
                BlockState state;
                if(expectedPool!=null&&pool(wx,y,wz))state=expected(wx,y,wz,l,expectedPool);
                else state=raw?(section==null?AIR:section.getBlockState(x,ly,z,l)):c.getBlockState(x,y,z,l);
                byte[] canonical=memo.get(state);
                if(canonical==null){canonical=PnxBlockStateCodec.encode(state);memo.put(state,canonical);}
                coords.clear();coords.putInt(wx).putInt(y).putInt(wz).putInt(l).putInt(canonical.length);
                hash.update(coords.array());hash.update(canonical);
            }
        }
        return hex(hash.digest());
    }
    private Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> inputs(boolean raw)throws Exception{
        Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> map=new TreeMap<>();
        for(var p:OWNERS)map.put(p,new InitialPhysicsOwnerClosure.Projection(p,terrainDigest(p,raw,false),
                ROOTS.stream().filter(r->r.chunk().equals(p)).toList()));
        return map;
    }
    private Map<ChunkPos,String> readReceipt(boolean raw)throws Exception{
        Map<ChunkPos,String> stored=new TreeMap<>();
        for(var p:OWNERS){var c=chunks.get(p);String value=c.getExtraData().getString(KEY);
            if(raw){
                byte[] bytes=provider().getStorage().getDb().get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),new ReadOptions().verifyChecksums(true));
                must(bytes!=null,"missing raw group metadata");
                try(var reader=NbtUtils.createReader(new ByteArrayInputStream(bytes))){
                    var n=(NbtMap)reader.readTag();must(value.equals(n.getString(KEY)),"raw/live group receipt differs");
                    value=n.getString(KEY);
                }
            }
            stored.put(p,value);
        }return stored;
    }
    private void save(InitialPhysicsGroupReceipt receipt)throws Exception{
        checkPrivate();
        for(var c:group()){c.getExtraData().putString(KEY,receipt.encode());c.setChanged();}
        if(receipt.phase()==InitialPhysicsGroupReceipt.Phase.SETTLED)provider().getStorage().writePrivateGenerationGroupDurableAndReleaseHold(group(),hold);
        else provider().getStorage().writePrivateGenerationGroupDurable(group());
        must(readReceipt(true).values().stream().allMatch(receipt.encode()::equals),"group receipt raw mismatch");
        for(var c:group())must(((Chunk)c).hasPersistentGenerationPublicationHold()==(receipt.phase()!=InitialPhysicsGroupReceipt.Phase.SETTLED),"hold phase mismatch");
        checkPrivate();
    }
    private void provePool(boolean landed)throws Exception{
        for(var p:OWNERS){
            String expected=terrainDigest(p,false,landed);
            must(terrainDigest(p,false,null).equals(expected),"live full terrain outside expected pool "+p);
            must(terrainDigest(p,true,null).equals(expected),"raw full terrain differs "+p);
            must(terrainDigest(p,true,false).equals(initial.members().stream().filter(m->m.target().equals(p)).findFirst().orElseThrow().projectionSha256()),"initial outside pool changed "+p);
        }
    }
    private String effectsDigest(boolean raw)throws Exception{
        MessageDigest hash=sha();hash.update("pnxterra-native-fixture-group-effects-v1\0".getBytes(StandardCharsets.US_ASCII));
        for(var p:OWNERS)hash.update(HexFormat.of().parseHex(terrainDigest(p,raw,null)));
        return hex(hash.digest());
    }
    private Map<ChunkPos,String> actorDigests()throws Exception{
        var db=provider().getStorage().getDb();Map<ChunkPos,String> result=new TreeMap<>();
        for(var p:OWNERS){
            byte[] digest=db.get(LevelDBActorStorage.getDigestKey(p.x(),p.z(),chunks.get(p).getDimensionData()),new ReadOptions().verifyChecksums(true));
            List<Long> actorIds=LevelDBActorStorage.readDigest(digest);
            MessageDigest hash=sha();hash.update("native-fixture-actor-digests-v1\0".getBytes(StandardCharsets.US_ASCII));
            for(long id:new TreeSet<>(actorIds)){
                byte[] raw=db.get(LevelDBActorStorage.getActorKey(id),new ReadOptions().verifyChecksums(true));
                must(raw!=null,"dangling raw actor digest");
                try(var reader=NbtUtils.createReaderLE(new ByteArrayInputStream(raw))){
                    var n=(NbtMap)reader.readTag();must(!n.getString("identifier").equals("minecraft:falling_block"),"persisted in-flight falling actor");
                }
                hash.update(ByteBuffer.allocate(Long.BYTES).putLong(id).array());hash.update(raw);
            }
            result.put(p,hex(hash.digest()));
        }return result;
    }
    private void noFallingActors(){
        for(var c:group())must(c.getEntities().values().stream().noneMatch(e->e instanceof EntityFallingBlock&&!e.isClosed()),"in-flight native falling actor");
    }
    private int liveFallingActors(){return(int)group().stream().flatMap(c->c.getEntities().values().stream())
            .filter(e->e instanceof EntityFallingBlock&&!e.isClosed()).count();}
    private int landed(){
        int n=0;
        for(var col:COLUMNS){var c=chunks.get(ChunkPos.fromBlock(col.x(),col.z()));
            for(int y=FLOOR+1;y<FLOOR+1+col.count();y++)if(c.getBlockState(col.x()&15,y,col.z()&15,0).getIdentifier().equals("minecraft:gravel"))n++;
        }return n;
    }
    private void halt()throws Exception{Thread.sleep(10000);throw new AssertionError("controlled kill did not arrive");}

    private void inspectHeld()throws Exception{
        initial=InitialPhysicsGroupReceipt.prepare(WORLD,REQUESTED,inputs(true));
        var phase=InitialPhysicsGroupReceipt.recover(initial,readReceipt(true));
        must(phase==InitialPhysicsGroupReceipt.Recovery.EFFECT_RECOVERY_REQUIRED||phase==InitialPhysicsGroupReceipt.Recovery.DISPATCH_NOT_STARTED,"unexpected held phase");
        for(var c:group())must(((Chunk)c).requireGenerationPublicationHold().equals(holdFor(initial)),"raw matching group hold");
        provePool(false);actorDigests();noFallingActors();
        getLogger().info("GROUP_FENCED_COLD_HELD phase="+phase+" owners=4 cells=786432 publicOwners=0");
    }
    private static GenerationPublicationHold holdFor(InitialPhysicsGroupReceipt value){
        return GenerationPublicationHold.create(hex(sha().digest(value.encode().getBytes(StandardCharsets.UTF_8))),OWNERS.stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
    }
    private void run()throws Exception{
        checkIdentities();
        if(mode.equals("group-inspect")){
            initial=InitialPhysicsGroupReceipt.prepare(WORLD,REQUESTED,inputs(true));
            var receiptMap=readReceipt(true);
            must(InitialPhysicsGroupReceipt.recover(initial,receiptMap)==InitialPhysicsGroupReceipt.Recovery.NATIVE_EFFECTS_SETTLED,"SETTLED expected");
            provePool(true);noFallingActors();
            var receipt=InitialPhysicsGroupReceipt.decode(receiptMap.get(OWNERS.getFirst()));
            must(receipt.effectsSha256().equals(effectsDigest(true)),"stored effects digest changed");
            for(var c:group())must(!((Chunk)c).hasPersistentGenerationPublicationHold()&&!((Chunk)c).isGenerationPublicationPending(),"cold settled still held");
            actorDigests();getLogger().info("GROUP_FENCED_COLD_SETTLED owners=4 cells=786432 effects="+receipt.effectsSha256());return;
        }
        must(Set.of("group-fenced-pending","group-fenced-continuous","group-mid-effect").contains(mode),"unknown mode");
        makePrivate();placePool();initial=InitialPhysicsGroupReceipt.prepare(WORLD,REQUESTED,inputs(false));hold=holdFor(initial);
        must(initial.owners().equals(OWNERS)&&initial.activeRootCount()==4,"exact direct closure");
        for(var c:group())((Chunk)c).armGenerationPublicationHold(hold);
        save(initial);provePool(false);noFallingActors();initialRawActorDigests=actorDigests();
        if(mode.equals("group-fenced-pending")){getLogger().info("GROUP_FENCED_PENDING_DURABLE owners=4 cells=786432");halt();return;}
        var owners=new HashMap<Long,IChunk>();for(var p:OWNERS)owners.put(Level.chunkHash(p.x(),p.z()),chunks.get(p));
        batch=level.enqueueOwnedNormalUpdates(ROOTS.stream().map(r->new OwnedNormalUpdateBatch.Root(r.x(),r.y(),r.z())).toList(),owners,()->{
            save(initial.beginNativeEffects());provePool(false);
            getLogger().info("GROUP_FENCED_RUNNING_BEFORE_FIRST_EFFECT owners=4");
        });
        batch.drained().whenComplete((count,failure)->{
            if(failure!=null){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);return;}
            must(count==batch.total()&&batch.hasStarted(),"direct drain");
            drained=true;getLogger().info("GROUP_FENCED_DIRECT_DRAIN subjects="+count+" NOT_SETTLEMENT");
        });
        getServer().getScheduler().scheduleDelayedTask(this,()->observe(0),mode.equals("group-mid-effect")?1:20);
    }
    private void observe(int round){
        try{
            checkPrivate();
            if(mode.equals("group-mid-effect")){
                int live=liveFallingActors();
                if(live==0){must(round<30,"no native falling actor");getServer().getScheduler().scheduleDelayedTask(this,()->observe(round+1),1);return;}
                // Earlier ordinary autosave must NOT persist partial effects.
                provider().saveChunks(group());
                for(var p:OWNERS)must(terrainDigest(p,true,null).equals(terrainDigest(p,true,false)),"partial effects escaped private storage");
                must(actorDigests().equals(initialRawActorDigests),"partial native actor persistence");
                getLogger().info("GROUP_FENCED_MID_EFFECT_NATIVE_ACTIVE count="+live+" rawBaseline=4");
                halt();return;
            }
            int landed=landed();
            if(!drained||landed!=GRAVEL_COUNT||liveFallingActors()!=0){
                must(round<30,"native gravity did not settle: landed="+landed+" actors="+liveFallingActors()+" drained="+drained);
                getServer().getScheduler().scheduleDelayedTask(this,()->observe(round+1),20);return;
            }
            // New Core distinguishes direct drain from synchronous causal
            // queue drain; legacy clean Stage76 has no such method.
            try{
                var method=batch.getClass().getMethod("synchronousCascadesDrained");
                var cascades=(CompletableFuture<?>)method.invoke(batch);
                must(cascades.isDone()&&!cascades.isCompletedExceptionally()&&((Integer)cascades.join())>0,"owned synchronous cascade not drained");
                getLogger().info("GROUP_FENCED_OWNED_CAUSAL_DRAIN subjects="+cascades.join()+" NOT_SETTLEMENT");
            }catch(NoSuchMethodException legacy){
                // Old historical fixture still usable for Stage77 red/green.
            }
            try{
                var pendingMethod=batch.getClass().getMethod("actorCascadesPending");
                var processedMethod=batch.getClass().getMethod("actorCascadesProcessed");
                int pending=(Integer)pendingMethod.invoke(batch);
                if(pending!=0){must(round<30,"warm actor descendants did not drain");getServer().getScheduler().scheduleDelayedTask(this,()->observe(round+1),20);return;}
                must((Integer)processedMethod.invoke(batch)==48,"warm real native actor descendant count");
                getLogger().info("GROUP_FENCED_OWNED_ACTOR_CASCADE_DRAIN subjects=48 pending=0");
            }catch(NoSuchMethodException legacy){
                // Old historical Core did not own late actor descendants.
            }
            // Certify full live owner terrain and no actor before atomic write.
            for(var p:OWNERS){
                must(terrainDigest(p,false,null).equals(terrainDigest(p,false,true)),"unexpected live state outside exact landed pool");
                must(terrainDigest(p,false,false).equals(initial.members().stream().filter(m->m.target().equals(p)).findFirst().orElseThrow().projectionSha256()),"outside pool changed before settlement");
            }
            noFallingActors();
            String effects=effectsDigest(false);
            save(initial.beginNativeEffects().settleWithNativeEffects(effects));
            provePool(true);must(effects.equals(effectsDigest(true)),"settled raw native effects hash");
            must(actorDigests().equals(initialRawActorDigests),"actor digest changed outside controlled effects");
            noFallingActors();checkPrivate();
            getLogger().info("GROUP_FENCED_SETTLED_DURABLE owners=4 gravel="+landed+" cells=786432 effects="+effects);
            halt();
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    }
}
