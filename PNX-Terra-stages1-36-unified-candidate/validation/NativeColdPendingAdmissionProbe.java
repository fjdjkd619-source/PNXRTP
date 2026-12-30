package org.powernukkitx.terra.validation;

import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.*;
import org.powernukkitx.block.BlockStone;
import org.powernukkitx.block.Block;
import org.powernukkitx.entity.Entity;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.*;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.math.Vector3;
import org.powernukkitx.nbt.tag.*;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.physics.*;

import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Read-only proof and disposable, restored raw mutation controls. */
public class NativeColdPendingAdmissionProbe extends PluginBase {
    static final List<ChunkPos> OWNERS=NativeFencedInitialPhysicsGroupProbe.OWNERS;
    static final List<ChunkPos> REQUESTED=NativeFencedInitialPhysicsGroupProbe.REQUESTED;
    static final List<PhysicsIntent> ROOTS=NativeFencedInitialPhysicsGroupProbe.ROOTS;
    static final String KEY=InitialPhysicsGroupReceipt.EXTRA_DATA_KEY;
    static final ChunkPos TARGET=OWNERS.getFirst();
    protected Level level;protected Map<ChunkPos,Chunk> chunks;protected InitialPhysicsGroupReceipt expected;protected DB db;
    private LevelDBStorage storage;protected String mode;
    protected ColdPendingNativePreflight.Reservation runtimeReservation;
    protected org.powernukkitx.level.OwnedNormalUpdateBatch runtimeBatch;
    private boolean runtimeStarted;
    protected Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks=Map.of();
    private boolean frozenMode;
    private Map<ChunkPos,List<String>> frozenRaw=Map.of();
    private void loadFrozenExpected()throws IOException{
        expected=InitialPhysicsGroupReceipt.decode(Files.readString(Path.of("independent-group.txt")));
        var values=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();
        for(String l:Files.readAllLines(Path.of("independent-ticks.tsv"))){
            String[] f=l.split("\t");must(f.length==10,"frozen expected row");
            var a=new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(f[2]),Long.parseLong(f[3]),f[4],f[5]);
            var b=new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(f[6]),Long.parseLong(f[7]),f[8],f[9]);
            must(values.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),new NativeFrozenTickCheckpoint.Proof(a,b))==null,"duplicate frozen row");
        }
        frozenTicks=Map.copyOf(values);NativeFrozenTickCheckpoint.requireBoundHold(expected,frozenTicks);
        var raw=new TreeMap<ChunkPos,List<String>>();
        for(String l:Files.readAllLines(Path.of("independent-raw-ticks.tsv"))){
            String[] f=l.split("\t");must(f.length==4,"raw frozen row");
            must(raw.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),List.of(f[2],f[3]))==null,"duplicate raw frozen row");
        }
        frozenRaw=Map.copyOf(raw);must(frozenRaw.keySet().equals(frozenTicks.keySet()),"raw frozen owner set");
    }
    private final Map<ChunkPos,Integer> loadCallbacks=new TreeMap<>();
    static class LoadListener implements org.powernukkitx.event.Listener {
        final NativeColdPendingAdmissionProbe probe;LoadListener(NativeColdPendingAdmissionProbe probe){this.probe=probe;}
        @org.powernukkitx.event.EventHandler
        public void onChunkLoad(org.powernukkitx.event.level.ChunkLoadEvent event){
            var c=event.getChunk();
            var pos=new ChunkPos(c.getX(),c.getZ());
            if(c.getLevel()==probe.level&&OWNERS.contains(pos)){
                probe.loadCallbacks.merge(pos,1,Integer::sum);probe.onObservedNativeLoad(pos);
            }
        }
    }


    protected void onObservedNativeLoad(ChunkPos pos){}
    protected InitialPhysicsGroupReceipt commitRuntimeSettlement(Map<ChunkPos,String> expectedFinal)throws Exception{
        return runtimeReservation.settlePrivateRuntime(runtimeBatch,expectedFinal);
    }
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
        try{
            must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked private fixture only");
            must(getServer().getOnlinePlayers().isEmpty(),"no real players");
            level=getServer().getDefaultLevel();must(level.getName().equals("world")&&level.getSeed()==20261228&&level.getDimension()==0,"fixture world");
            mode=System.getProperty("pnxterra.privategroup.mode","");
            frozenMode=mode.endsWith("-frozen");if(frozenMode){mode=mode.substring(0,mode.length()-7);loadFrozenExpected();}
            if(mode.equals("cold-private-settled-annotated")){
                must(!ClassLoader.class.getModule().isOpen("java.lang",getClass().getModule()),"unexpected Java module open flag");
                getServer().getPluginManager().registerEvents(new LoadListener(this),this);
                mode="cold-private-settled";
            }else if(Set.of("cold-private-settle","cold-private-settled","cold-private-precommit","cold-private-postsync","cold-private-postsync-red","cold-wal-held-recover").contains(mode)){
                var listener=new LoadListener(this);
                getServer().getPluginManager().registerEvent(org.powernukkitx.event.level.ChunkLoadEvent.class,listener,
                        org.powernukkitx.event.EventPriority.NORMAL,(l,event)->listener.onChunkLoad((org.powernukkitx.event.level.ChunkLoadEvent)event),this);
            }
            Map<ChunkPos,CompletableFuture<IChunk>> requested=new TreeMap<>();
            for(var p:OWNERS)requested.put(p,level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE));
            CompletableFuture.allOf(requested.values().toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                try{
                    if(mode.equals("cold-private-settled")){
                        must(error==null,"cold settled normal load failed");
                        chunks=new TreeMap<>();requested.forEach((p,f)->chunks.put(p,(Chunk)f.join()));
                        storage=((LevelDBProvider)level.getProvider()).getStorage();db=storage.getDb();
                        var settled=InitialPhysicsGroupReceipt.decode(chunks.get(TARGET).getExtraData().getString(KEY));
                        if(!frozenMode)expected=new InitialPhysicsGroupReceipt(settled.worldSha256(),settled.members(),settled.activeRootCount(),settled.rootsSha256(),InitialPhysicsGroupReceipt.Phase.PENDING,"-");
                        verifySettled(settled);getLogger().info("COLD_PRIVATE_ATOMIC_SETTLED_COLD_PASS owners=4 cells=786432 callbacks="+loadCallbacks+" effects="+settled.effectsSha256());return;
                    }
                    must(error!=null,"ordinary cold generation unexpectedly returned");
                    chunks=new TreeMap<>();
                    for(var p:OWNERS){must(requested.get(p).isCompletedExceptionally(),"cold public completion");var c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());must(c!=null&&c.hasPersistentGenerationPublicationHold()&&!c.isInitiated()&&!c.isAvailable(),"unheld physical owner");chunks.put(p,c);}
                    storage=((LevelDBProvider)level.getProvider()).getStorage();db=storage.getDb();
                    var stored=InitialPhysicsGroupReceipt.decode(chunks.get(TARGET).getExtraData().getString(KEY));
                    if(!frozenMode)expected=new InitialPhysicsGroupReceipt(stored.worldSha256(),stored.members(),stored.activeRootCount(),stored.rootsSha256(),InitialPhysicsGroupReceipt.Phase.PENDING,"-");
                    run();
                }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
            }));
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    },20);}
    Map<ChunkPos,List<PhysicsIntent>> roots(){
        var values=new TreeMap<ChunkPos,List<PhysicsIntent>>();
        for(var p:OWNERS)values.put(p,ROOTS.stream().filter(r->r.chunk().equals(p)).toList());
        return values;
    }
    protected ColdPendingNativePreflight.Proof verify()throws IOException{
        return frozenMode?ColdPendingNativePreflight.verifyFrozen(level,expected,REQUESTED,roots(),chunks,frozenTicks)
                :ColdPendingNativePreflight.verify(level,expected,REQUESTED,roots(),chunks);
    }
    void inaccessible(){
        for(var p:OWNERS){var c=chunks.get(p);must(c==level.getPhysicalChunkIfLoaded(p.x(),p.z())&&!c.isInitiated()&&!c.isAvailable()&&c.hasPersistentGenerationPublicationHold(),"cold owner activated");
            must(level.getChunkIfLoaded(p.x(),p.z())==null&&!level.isChunkLoaded(p.x(),p.z())&&!level.loadChunk(p.x(),p.z(),false),"public owner exposed");}
    }
    void reject(String label,String reason)throws Exception{
        try{verify();throw new AssertionError("unexpected proof "+label);}
        catch(IllegalStateException refused){must(refused.getMessage().contains(reason),"wrong rejection "+label+" "+refused.getMessage());}
        inaccessible();getLogger().info("COLD_PENDING_NEGATIVE "+label+" refused");
    }
    void mutate(String label,byte[] key,byte[] replacement,String reason)throws Exception{
        byte[] before=db.get(key,new ReadOptions().verifyChecksums(true));
        try{
            if(replacement==null)db.delete(key,new WriteOptions().sync(true));else db.put(key,replacement,new WriteOptions().sync(true));
            reject(label,reason);
            must(Arrays.equals(db.get(key,new ReadOptions().verifyChecksums(true)),replacement),"read-only verifier altered mutation");
        }finally{
            if(before==null)db.delete(key,new WriteOptions().sync(true));else db.put(key,before,new WriteOptions().sync(true));
        }
        must(Arrays.equals(db.get(key,new ReadOptions().verifyChecksums(true)),before),"mutation restoration");
    }
    static byte[] encode(CompoundTag tag,boolean le)throws IOException{
        var out=new ByteArrayOutputStream();try(var writer=le?NbtUtils.createWriterLE(out):NbtUtils.createWriter(out)){writer.writeTag(tag.toNetwork());}return out.toByteArray();
    }
    static CompoundTag decode(byte[] bytes,boolean le)throws IOException{
        try(var r=le?NbtUtils.createReaderLE(new ByteArrayInputStream(bytes)):NbtUtils.createReader(new ByteArrayInputStream(bytes))){return CompoundTag.fromNetwork((NbtMap)r.readTag());}
    }
    byte[] key(LevelDBKeyUtil k){return k.getKey(TARGET.x(),TARGET.z());}
    CompoundTag limboActor(){
        return Entity.getDefaultNBT(new Vector3(TARGET.x()*16+8.5,195,TARGET.z()*16+8.5))
                .putString("identifier","minecraft:armor_stand").putLong("UniqueID",-4294967295L).putByte("LimboVersion",2);
    }
    void normalControls(ColdPendingNativePreflight.Proof initial,boolean red)throws Exception{
        int x=TARGET.x()*16+8,z=TARGET.z()*16+8;
        var normal=new CompoundTag().putInt("x",x).putInt("y",195).putInt("z",z).putInt("layer",0).putString("id","minecraft:stone");
        var list=new ListTag<CompoundTag>();list.add(normal);
        byte[] rawKey=key(LevelDBKeyUtil.PNX_EXTRA_DATA),before=db.get(rawKey,new ReadOptions().verifyChecksums(true));
        byte[] changed=encode(decode(before,false).putList("pendingNormalTickBlocks",list),false);
        try{
            db.put(rawKey,changed,new WriteOptions().sync(true));
            if(red){must(verify().equals(initial),"old raw normal tick admission did not reproduce");getLogger().info("COLD_NORMAL_RED raw persisted normal tick ignored");}
            else reject("raw-pending-normal-tick","unsupported persisted/loaded normal tick records");
        }finally{db.put(rawKey,before,new WriteOptions().sync(true));}
        var extra=chunks.get(TARGET).getExtraData();
        must(!extra.contains("pendingNormalTickBlocks"),"unexpected initial live normal records");
        try{
            extra.putList("pendingNormalTickBlocks",list);
            if(red){must(verify().equals(initial),"old live normal tick admission did not reproduce");getLogger().info("COLD_NORMAL_RED loaded normal tick ignored");}
            else reject("loaded-pending-normal-tick","unsupported persisted/loaded normal tick records");
        }finally{extra.remove("pendingNormalTickBlocks");}
        var foreign=new Level.QueuedUpdate(Block.get(BlockStone.PROPERTIES.getDefaultState(),level,x+256,195,z,0),null);
        var owned=new Level.QueuedUpdate(Block.get(BlockStone.PROPERTIES.getDefaultState(),level,x,195,z,0),null);
        var queue=level.getNormalUpdateQueue();
        try{
            queue.add(foreign);must(verify().equals(initial),"unrelated normal queue should not block exact group");
            queue.add(owned);
            if(red){must(verify().equals(initial),"old native global normal queue gap did not reproduce");getLogger().info("COLD_NORMAL_RED exact-owner Level normal queue ignored");}
            else reject("runtime-global-normal-queue","runtime normal queue contains a cold owner");
            must(queue.contains(foreign)&&queue.contains(owned),"preflight consumed a normal queue entry");
        }finally{queue.remove(owned);queue.remove(foreign);}
        if(!red){
            try{
                for(int i=0;i<24577;i++)queue.add(foreign);
                reject("runtime-normal-queue-budget","Cold normal queue inspection budget exceeded");
                must(queue.stream().filter(q->q==foreign).count()==24577,"bounded inspection consumed queued records");
            }finally{queue.removeIf(q->q==foreign);}
        }
        must(verify().equals(initial),"proof changed after restored controls");
        inaccessible();
        getLogger().info(red?"COLD_NORMAL_SCOPE_RED three missing normal-tick checks":"COLD_NORMAL_SCOPE_GREEN raw/live/global normal records refused; unrelated queue preserved");
    }
    void refused(Runnable action,String reason){
        try{action.run();throw new AssertionError("unexpected cold reservation permission "+reason);}
        catch(IllegalStateException|IllegalArgumentException ex){must(ex.getMessage().contains(reason),"wrong reservation refusal "+ex);}
    }
    void reservationControls(ColdPendingNativePreflight.Proof initial)throws Exception{
        var provider=(LevelDBProvider)level.getProvider();
        Map<ChunkPos,Chunk> subset=new TreeMap<>(chunks);subset.remove(TARGET);
        try{ColdPendingNativePreflight.reserve(level,expected,REQUESTED,roots(),subset);throw new AssertionError("subset reserved");}
        catch(IllegalStateException ex){must(ex.getMessage().contains("exact reservation owners"),"subset refusal");}
        for(Chunk c:chunks.values())must(!c.hasColdGenerationRecoveryPin(),"failed subset leaked pin");
        // Mutate raw metadata on the disposable copy: reserve first, then raw proof fails.
        byte[] rawKey=key(LevelDBKeyUtil.PNX_EXTRA_DATA),before=db.get(rawKey,new ReadOptions().verifyChecksums(true));
        var wrong=decode(before,false).putString(KEY,expected.beginNativeEffects().encode());
        try{
            db.put(rawKey,encode(wrong,false),new WriteOptions().sync(true));
            try{ColdPendingNativePreflight.reserve(level,expected,REQUESTED,roots(),chunks);throw new AssertionError("raw mismatch reserved");}
            catch(IllegalStateException ex){must(ex.getMessage().contains("raw/live receipt differs"),"wrong failed proof "+ex);}
            for(Chunk c:chunks.values())must(!c.hasColdGenerationRecoveryPin(),"failed raw proof leaked pin");
        }finally{db.put(rawKey,before,new WriteOptions().sync(true));}
        try(var reservation=ColdPendingNativePreflight.reserve(level,expected,REQUESTED,roots(),chunks)){
            must(reservation.proof().equals(initial),"pinned proof differs");
            for(var p:OWNERS){
                var c=chunks.get(p);
                must(c.hasColdGenerationRecoveryPin()&&level.isChunkInUse(p.x(),p.z()),"owner not retained");
                must(!level.unloadChunk(p.x(),p.z(),false,false),"forced Level unload escaped pin");
                must(!provider.unloadChunk(p.x(),p.z(),false),"forced provider unload escaped pin");
                must(!c.unload(false,false),"direct native unload escaped pin");
                refused(()->provider.setChunk(p.x(),p.z(),provider.getEmptyChunk(p.x(),p.z())),"persistently held");
                refused(()->provider.putChunk(c.getIndex(),provider.getEmptyChunk(p.x(),p.z())),"persistently held");
                refused(()->c.setX(p.x()+1),"position is pinned");
                refused(()->c.setZ(p.z()+1),"position is pinned");
                refused(()->c.stageGenerationPublicationHoldRelease(initial.hold()),"release identity mismatch");
                c.initChunk();must(!c.isInitiated()&&!c.isAvailable(),"cold native init escaped hold");
                must(!c.confirmGenerationPublication(),"cold publication escaped hold");
            }
            inaccessible();
            refused(()->level.reserveColdGenerationOwners(initial.hold(),chunks.values()),"exclusive primary Level context");
            var foreign=CompletableFuture.runAsync(()->{
                refused(reservation::proof,"Foreign cold recovery thread");
                refused(reservation::close,"Foreign cold recovery thread");
                refused(()->level.reserveColdGenerationOwners(initial.hold(),chunks.values()),"exclusive primary Level context");
            });
            foreign.get(10,java.util.concurrent.TimeUnit.SECONDS);
            must(reservation.proof().equals(initial)&&verify().equals(initial),"retained raw/live proof changed");
        }
        for(Chunk c:chunks.values())must(!c.hasColdGenerationRecoveryPin(),"successful close leaked pin");
        inaccessible();
        try(var repeat=ColdPendingNativePreflight.reserve(level,expected,REQUESTED,roots(),chunks)){
            must(repeat.proof().equals(initial),"repeat reservation proof changed");
        }
        must(verify().equals(initial),"final raw checkpoint changed");
        for(Chunk c:chunks.values())must(!c.hasColdGenerationRecoveryPin(),"repeat close leaked pin");
        inaccessible();getLogger().info("COLD_RESERVATION_GREEN four exact owners; forced Level/provider/native eviction and replacement refused; wrong-thread/subset/raw-proof failure closed; repeat retained proof exact");
    }
    void assertRuntimeHidden(){
        inaccessible();
        for(var p:OWNERS){
            Chunk c=chunks.get(p);
            must(c.hasPrivateColdGenerationRuntime()&&c.hasColdGenerationRecoveryPin(),"private runtime marker absent");
            must(level.getChunk(p.x(),p.z(),false)==null,"ordinary sync cold owner exposed");
            must(level.getChunkAsync(p.x(),p.z(),false).isCompletedExceptionally(),"ordinary async cold owner exposed");
            must(!level.loadChunk(p.x(),p.z(),true),"ordinary generate load exposed");
        }
    }
    void verifyFrozenRawBytes()throws Exception{
        if(!frozenMode)return;
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var p:OWNERS){
                var c=chunks.get(p);var expectedRaw=frozenRaw.get(p);int i=0;
                for(var key:List.of(LevelDBKeyUtil.PENDING_TICKS,LevelDBKeyUtil.RANDOM_TICKS)){
                    byte[] raw=db.get(key.getKey(p.x(),p.z(),c.getDimensionData()),opt);
                    String digest=raw==null?"-":HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(raw));
                    must(digest.equals(expectedRaw.get(i++)),"frozen raw native tick bytes changed "+p+" "+key);
                }
            }
        }
        getLogger().info("COLD_FROZEN_RAW_TICK_BYTES_PASS owners=4 scheduled/random keys=8");
    }
    void runtimeReceipt(InitialPhysicsGroupReceipt receipt)throws Exception{
        verifyFrozenRawBytes();
        for(var p:OWNERS){
            var c=chunks.get(p);
            must(c.getExtraData().getString(KEY).equals(receipt.encode()),"runtime receipt differs");
            var raw=decode(db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),new ReadOptions().verifyChecksums(true)),false);
            must(raw.getString(KEY).equals(receipt.encode())&&raw.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(c.requireGenerationPublicationHold().encode()),"raw runtime receipt/hold mismatch");
        }
    }
    void runtimeTerrain(boolean landed)throws Exception{
        final var domain="pnxterra-group-native-terrain-v1\0".getBytes(StandardCharsets.US_ASCII);
        var read=new ReadOptions().verifyChecksums(true);
        var cells=0;
        for(var p:OWNERS){
            var c=chunks.get(p);var hash=java.security.MessageDigest.getInstance("SHA-256");hash.update(domain);
            var memo=new IdentityHashMap<org.powernukkitx.block.BlockState,byte[]>();var ints=ByteBuffer.allocate(20);
            for(int sy=-4;sy<=19;sy++){
                var section=NativeFencedInitialPhysicsGroupProbe.decode(db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(p.x(),p.z(),sy),read),sy);
                for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int layer=0;layer<2;layer++){
                    int wx=p.x()*16+x,wz=p.z()*16+z,y=sy*16+ly;
                    var raw=section==null?org.powernukkitx.block.BlockAir.STATE:section.getBlockState(x,ly,z,layer);
                    var want=NativeFencedInitialPhysicsGroupProbe.pool(wx,y,wz)?NativeFencedInitialPhysicsGroupProbe.expected(wx,y,wz,layer,landed):raw;
                    var live=c.getBlockState(x,y,z,layer);
                    must(live.equals(want),"private actual terrain mismatch "+wx+","+y+","+wz+" layer="+layer+" want="+want+" live="+live);
                    byte[] canonical=memo.get(raw);if(canonical==null){canonical=org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec.encode(raw);memo.put(raw,canonical);}
                    ints.clear();ints.putInt(wx).putInt(y).putInt(wz).putInt(layer).putInt(canonical.length);
                    hash.update(ints.array());hash.update(canonical);cells++;
                }
            }
            String digest=HexFormat.of().formatHex(hash.digest());
            must(digest.equals(expected.members().stream().filter(m->m.target().equals(p)).findFirst().orElseThrow().projectionSha256()),"durable raw terrain left PENDING baseline");
        }
        must(cells==786432,"full native terrain cells");
    }
    Map<ChunkPos,String> finalTerrainProof(boolean rawSettled)throws Exception{
        var result=new TreeMap<ChunkPos,String>();var read=new ReadOptions().verifyChecksums(true);
        var domain="pnxterra-group-native-terrain-v1\0".getBytes(StandardCharsets.US_ASCII);
        for(var p:OWNERS){
            var oldHash=java.security.MessageDigest.getInstance("SHA-256");oldHash.update(domain);
            var finalHash=java.security.MessageDigest.getInstance("SHA-256");finalHash.update(domain);
            var memo=new IdentityHashMap<org.powernukkitx.block.BlockState,byte[]>();var ints=ByteBuffer.allocate(20);
            for(int sy=-4;sy<=19;sy++){
                var section=NativeFencedInitialPhysicsGroupProbe.decode(db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(p.x(),p.z(),sy),read),sy);
                for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int layer=0;layer<2;layer++){
                    int wx=p.x()*16+x,wz=p.z()*16+z,y=sy*16+ly;
                    var raw=section==null?org.powernukkitx.block.BlockAir.STATE:section.getBlockState(x,ly,z,layer);
                    boolean pool=NativeFencedInitialPhysicsGroupProbe.pool(wx,y,wz);
                    var before=pool?NativeFencedInitialPhysicsGroupProbe.expected(wx,y,wz,layer,false):raw;
                    var after=pool?NativeFencedInitialPhysicsGroupProbe.expected(wx,y,wz,layer,true):raw;
                    must(raw.equals(rawSettled?after:before),"raw native pool mismatch");
                    if(rawSettled)must(chunks.get(p).getBlockState(x,y,z,layer).equals(after),"cold settled live state mismatch");
                    for(int i=0;i<2;i++){
                        var state=i==0?before:after;byte[] canonical=memo.get(state);
                        if(canonical==null){canonical=org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec.encode(state);memo.put(state,canonical);}
                        var h=i==0?oldHash:finalHash;ints.clear();ints.putInt(wx).putInt(y).putInt(wz).putInt(layer).putInt(canonical.length);
                        h.update(ints.array());h.update(canonical);
                    }
                }
            }
            must(HexFormat.of().formatHex(oldHash.digest()).equals(expected.members().stream().filter(m->m.target().equals(p)).findFirst().orElseThrow().projectionSha256()),"reconstructed original full terrain differs");
            result.put(p,HexFormat.of().formatHex(finalHash.digest()));
        }
        return result;
    }
    protected void verifySettled(InitialPhysicsGroupReceipt settled)throws Exception{
        verifyFrozenRawBytes();
        must(settled.equals(expected.beginNativeEffects().settleWithNativeEffects(ColdPendingNativePreflight.settledEffectsDigest(finalTerrainProof(true)))),"independent full final receipt differs");
        for(var p:OWNERS){
            Chunk c=chunks.get(p);
            must(c.isInitiated()&&c.isAvailable()&&!c.isGenerationPublicationPending()&&!c.hasPersistentGenerationPublicationHold()
                    &&!c.hasPrivateColdGenerationRuntime()&&!c.hasColdGenerationRecoveryPin(),"ordinary released lifecycle not ready");
            must(level.getChunkIfLoaded(p.x(),p.z())==c&&level.getChunk(p.x(),p.z(),true)==c&&level.getChunkAsync(p.x(),p.z(),false).join()==c
                    &&level.loadChunk(p.x(),p.z(),false),"released normal access not restored");
            var raw=decode(db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),new ReadOptions().verifyChecksums(true)),false);
            must(!raw.contains(GenerationPublicationHold.EXTRA_DATA_KEY)&&raw.getString(KEY).equals(settled.encode())
                    &&c.getExtraData().getString(KEY).equals(settled.encode()),"settled raw/live receipt mismatch");
            must(loadCallbacks.getOrDefault(p,0)==1,"ordinary ChunkLoadEvent must occur exactly once for "+p+" got "+loadCallbacks);
        }
        must(runtimeLanded()==8&&runtimeFalling()==0,"settled actual actor state");
        must(!level.hasQueuedNormalUpdatesForColdOwners(chunks.values()),"unexpected settled normal queue");
    }
    int runtimeLanded(){
        int n=0;
        for(var col:NativeFencedInitialPhysicsGroupProbe.COLUMNS){
            var c=chunks.get(ChunkPos.fromBlock(col.x(),col.z()));
            for(int y=NativeFencedInitialPhysicsGroupProbe.FLOOR+1;y<NativeFencedInitialPhysicsGroupProbe.FLOOR+1+col.count();y++)
                if(c.getBlockState(col.x()&15,y,col.z()&15,0).getIdentifier().equals("minecraft:gravel"))n++;
        }
        return n;
    }
    long runtimeFalling(){
        return chunks.values().stream().flatMap(c->c.getEntities().values().stream())
                .filter(e->e instanceof org.powernukkitx.entity.item.EntityFallingBlock&&!e.isClosed()).count();
    }
    /** Fault-only direct native settlement callback, on a marked disposable
     * copy. Actual normal and adapter full-readback success are tested separately. */
    void settlementCrash(Map<ChunkPos,String> independent,boolean beforeCommit)throws Exception{
        var field=runtimeReservation.getClass().getDeclaredField("nativeReservation");field.setAccessible(true);
        var nativeReservation=(Level.ColdGenerationReservation)field.get(runtimeReservation);
        var settled=expected.beginNativeEffects().settleWithNativeEffects(ColdPendingNativePreflight.settledEffectsDigest(independent));
        nativeReservation.commitSettled(runtimeBatch,()->{
            runtimeReceipt(expected.beginNativeEffects());runtimeTerrain(true);
            for(Chunk c:chunks.values()){c.getExtraData().putString(KEY,settled.encode());c.setChanged();}
            if(beforeCommit){
                must(loadCallbacks.isEmpty(),"unexpected ordinary callback before native sync");
                getLogger().info("COLD_PRIVATE_ATOMIC_PRECOMMIT liveSettled=4 rawRunning=4 public=0");
                Thread.sleep(10000);throw new AssertionError("controlled kill did not arrive");
            }
        },()->{
            verifyFrozenRawBytes();
            must(finalTerrainProof(true).equals(independent)&&loadCallbacks.isEmpty(),"raw prepublic terrain or callback mismatch");
            for(var p:OWNERS){
                var c=chunks.get(p);
                var raw=decode(db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),new ReadOptions().verifyChecksums(true)),false);
                must(raw.getString(KEY).equals(settled.encode())&&!raw.contains(GenerationPublicationHold.EXTRA_DATA_KEY)
                        &&!c.hasPersistentGenerationPublicationHold()&&c.isGenerationPublicationPending()
                        &&c.hasPrivateColdGenerationRuntime()&&!c.isInitiated()&&!c.isAvailable(),"post-sync owner escaped before ordinary lifecycle");
                if(!mode.equals("cold-private-postsync-red")){
                    must(!c.confirmGenerationPublication(),"premature direct confirm escaped private runtime");
                    c.setAvailable(true);must(!c.isAvailable(),"premature direct availability escaped private runtime");
                }
            }
            if(mode.equals("cold-private-postsync-red")){
                var c=chunks.get(TARGET);
                must(c.confirmGenerationPublication(),"old early confirm did not reproduce");
                c.setAvailable(true);must(c.isAvailable()&&!c.isInitiated(),"old private availability flag did not reproduce");
                getLogger().info("COLD_PRIVATE_ATOMIC_POSTSYNC_RED earlyDirectAvailability=true ordinaryInit=false");
                Thread.sleep(10000);throw new AssertionError("controlled kill did not arrive");
            }
            CompletableFuture.runAsync(()->{for(var p:OWNERS)must(level.getChunkIfLoaded(p.x(),p.z())==null
                    &&level.getChunkAsync(p.x(),p.z(),false).isCompletedExceptionally(),"foreign thread saw post-sync private runtime");})
                    .get(10,java.util.concurrent.TimeUnit.SECONDS);
            getLogger().info("COLD_PRIVATE_ATOMIC_POSTSYNC_PREPUBLIC rawSettled=4 rawHold=0 public=0 callbacks=0 effects="+settled.effectsSha256());
            Thread.sleep(10000);throw new AssertionError("controlled kill did not arrive");
        });
        throw new AssertionError("fault witness unexpectedly published");
    }
    protected ColdPendingNativePreflight.Reservation reserveRuntime()throws IOException{
        return frozenMode?ColdPendingNativePreflight.reserveFrozen(level,expected,REQUESTED,roots(),chunks,frozenTicks)
                :ColdPendingNativePreflight.reserve(level,expected,REQUESTED,roots(),chunks);
    }
    void coldRuntime(ColdPendingNativePreflight.Proof initial)throws Exception{
        runtimeReservation=reserveRuntime();
        must(runtimeReservation.proof().equals(initial),"reservation proof");
        runtimeReservation.activatePrivateRuntime();
        assertRuntimeHidden();
        var group=OWNERS.stream().map(chunks::get).toList();
        try{storage.writePrivateGenerationGroupDurable(group);throw new AssertionError("ordinary storage accepted private cold runtime");}
        catch(IOException refused){must(refused.getMessage().contains("exact retained private"),"storage refused for wrong reason");}
        runtimeReservation.inPrivateRuntime(()->{
            for(var p:OWNERS){
                var c=chunks.get(p);
                must(level.getChunkIfLoaded(p.x(),p.z())==c&&level.getChunk(p.x(),p.z(),true)==c
                        &&level.isScopedColdGenerationOwner(c)&&!c.isInitiated()&&!c.isAvailable(),"scope identity");
            }
            must(level.getChunkAsync(TARGET.x(),TARGET.z(),false).isCompletedExceptionally(),"async scope exposed");
            var ownerMap=new HashMap<Long,IChunk>();for(var p:OWNERS)ownerMap.put(Level.chunkHash(p.x(),p.z()),chunks.get(p));
            int testX=TARGET.x()*16+8,testZ=TARGET.z()*16+8;
            // Flat and normal worlds differ at y=1: choose an actual known
            // unsupported native neighbor rather than assuming a test material.
            int unsupportedY=Integer.MIN_VALUE;
            for(int y=level.getDimensionData().getMinHeight();y<level.getDimensionData().getMaxHeight()-1;y++){
                String id=level.getBlock(testX,y,testZ,0,false).getId();
                if(!Set.of("minecraft:air","minecraft:stone","minecraft:gravel").contains(id)){unsupportedY=y+1;break;}
            }
            must(unsupportedY!=Integer.MIN_VALUE,"fixture unsupported native material");
            var unsupportedRoot=new org.powernukkitx.level.OwnedNormalUpdateBatch.Root(testX,unsupportedY,testZ);
            refused(()->level.enqueueOwnedNormalUpdates(List.of(unsupportedRoot),ownerMap,()->{}),"Unsupported private cold normal material");
            refused(()->level.getChunk(TARGET.x()-1,TARGET.z(),true),"escaped exact owners");
            refused(()->level.getBlockState(TARGET.x()*16-1,190,TARGET.z()*16,0,false),"escaped exact owners");
            var first=NativeFencedInitialPhysicsGroupProbe.COLUMNS.getFirst();
            must(level.getTickCachedBlock(first.x(),first.start(),first.z(),0,false).getId().equals("minecraft:gravel"),"scoped actual terrain");
            return null;
        });
        assertRuntimeHidden();
        var first=NativeFencedInitialPhysicsGroupProbe.COLUMNS.getFirst();
        must(level.getTickCachedBlock(first.x(),first.start(),first.z(),0,false).getId().equals("minecraft:air"),"private cached block escaped scope");
        runtimeReceipt(expected);runtimeTerrain(false);
        var owners=new HashMap<Long,IChunk>();for(var p:OWNERS)owners.put(Level.chunkHash(p.x(),p.z()),chunks.get(p));
        runtimeBatch=runtimeReservation.inPrivateRuntime(()->level.enqueueOwnedNormalUpdates(
                ROOTS.stream().map(r->new org.powernukkitx.level.OwnedNormalUpdateBatch.Root(r.x(),r.y(),r.z())).toList(),owners,()->{
                    var running=expected.beginNativeEffects();
                    for(var c:group){c.getExtraData().putString(KEY,running.encode());c.setChanged();}
                    storage.writePrivateGenerationGroupDurable(group);
                    runtimeReceipt(running);runtimeTerrain(false);
                    runtimeStarted=true;getLogger().info("COLD_PRIVATE_RUNNING_DURABLE_BEFORE_NATIVE_EFFECT");
                }));
        assertRuntimeHidden();
        if(mode.equals("cold-private-settle")){
            var expectedFinal=finalTerrainProof(false);
            try{runtimeReservation.settlePrivateRuntime(runtimeBatch,expectedFinal);throw new AssertionError("premature settlement published");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("effects have not drained"),"premature settlement wrong refusal");}
            runtimeReceipt(expected);must(loadCallbacks.isEmpty(),"cold runtime emitted ordinary load event");
            getLogger().info("COLD_PRIVATE_PREMATURE_SETTLEMENT_REFUSED");
        }
        getServer().getScheduler().scheduleDelayedTask(this,()->observeRuntime(0),mode.equals("cold-private-mid")?1:20);
    }
    void observeRuntime(int round){
        try{
            assertRuntimeHidden();
            must(!runtimeBatch.hasFailed(),"private runtime batch failed");
            long live=runtimeFalling();int landed=runtimeLanded();
            if(mode.equals("cold-private-mid")&&live>0){
                must(runtimeStarted,"native effect before RUNNING");runtimeReceipt(expected.beginNativeEffects());
                ((LevelDBProvider)level.getProvider()).saveChunks(OWNERS.stream().<IChunk>map(chunks::get).toList());
                getLogger().info("COLD_PRIVATE_MID_NATIVE_EFFECT live="+live+" landed="+landed+" public=0");return;
            }
            boolean actorLane=Set.of("cold-private-actor-cascade","cold-private-settle","cold-private-precommit","cold-private-postsync","cold-private-postsync-red").contains(mode);
            if(!runtimeStarted||!runtimeBatch.drained().isDone()||landed!=8||live!=0
                    ||(actorLane&&runtimeBatch.actorCascadesPending()!=0)){
                must(round<30,"private native effects not settled: "+landed+" "+live+" started="+runtimeStarted);
                getServer().getScheduler().scheduleDelayedTask(this,()->observeRuntime(round+1),mode.equals("cold-private-mid")?1:20);return;
            }
            must(runtimeBatch.drained().join()==24&&runtimeBatch.synchronousCascadesDrained().join()==48,"exact private direct/cascade counts");
            runtimeReceipt(expected.beginNativeEffects());runtimeTerrain(true);
            for(var c:chunks.values())must(c.getEntities().isEmpty()&&c.getBlockEntities().isEmpty(),"unexpected private runtime actor");
            assertRuntimeHidden();
            boolean normal=level.hasQueuedNormalUpdatesForColdOwners(chunks.values());
            int scheduled=chunks.values().stream().mapToInt(c->c.getBlockUpdateScheduler().forEachPending((x,y,z,st,t)->{})).sum();
            int random=chunks.values().stream().mapToInt(c->c.getRandomBlockUpdateScheduler().forEachPending((x,y,z,st,t)->{})).sum();
            getLogger().info("COLD_PRIVATE_POST_EFFECT_QUEUE ownerNormal="+normal+" scheduled="+scheduled+" random="+random);
            if(actorLane){
                int expectedScheduled=frozenTicks.values().stream().mapToInt(p->p.scheduled().count()).sum();
                int expectedRandom=frozenTicks.values().stream().mapToInt(p->p.random().count()).sum();
                must(!normal&&scheduled==expectedScheduled&&random==expectedRandom&&runtimeBatch.actorCascadesPending()==0&&runtimeBatch.actorCascadesProcessed()==48,
                        "late native actor cascades not exactly consumed");
                getLogger().info("COLD_PRIVATE_LATE_ACTOR_CASCADE_PASS direct=24 synchronous=48 actorLate=48 pending=0 ownerNormal=false");
            }
            if(Set.of("cold-private-precommit","cold-private-postsync","cold-private-postsync-red").contains(mode)){
                settlementCrash(finalTerrainProof(false),mode.equals("cold-private-precommit"));return;
            }
            if(mode.equals("cold-private-settle")){
                must(loadCallbacks.isEmpty(),"private runtime had public load callback");
                var independent=finalTerrainProof(false);
                var wrong=new TreeMap<>(independent);wrong.put(TARGET,"0".repeat(64));
                try{runtimeReservation.settlePrivateRuntime(runtimeBatch,wrong);throw new AssertionError("wrong independent final evidence published");}
                catch(IllegalStateException refused){must(refused.getMessage().contains("independent final terrain mismatch"),"wrong proof refusal "+refused);}
                assertRuntimeHidden();runtimeReceipt(expected.beginNativeEffects());runtimeTerrain(true);
                getLogger().info("COLD_PRIVATE_WRONG_FINAL_TERRAIN_REFUSED");
                var settled=commitRuntimeSettlement(independent);
                if(settled==null)return; // diagnostic subclass may intentionally stop at a proved refusal.
                verifySettled(settled);
                getLogger().info("COLD_PRIVATE_ATOMIC_SETTLED_PASS owners=4 landed=8 fullCells=786432 callbacks="+loadCallbacks+" effects="+settled.effectsSha256());
                return;
            }
            getLogger().info("COLD_PRIVATE_NATURAL_EFFECTS_PASS direct=24 causal=48 landed=8 fullCells=786432 rawPendingBaseline=4 persistentHold=4 public=0 noRelease");
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    }
    void run()throws Exception{
        inaccessible();
        for(var e:chunks.entrySet()){
            Chunk c=e.getValue();
            var actorField=Chunk.class.getDeclaredField("entityNBT");actorField.setAccessible(true);
            var tileField=Chunk.class.getDeclaredField("blockEntityNBT");tileField.setAccessible(true);
            var al=(List<?>)actorField.get(c);var tl=(List<?>)tileField.get(c);
            getLogger().info("COLD_PENDING_OWNER "+e.getKey()+" rawActorCount="+(al==null?0:al.size())+" rawTileCount="+(tl==null?0:tl.size())
                    +" liveActors="+c.getEntities().size()+" liveTiles="+c.getBlockEntities().size()+" generationQueue="+c.getGenerationBlockUpdateQueue().pendingCount()
                    +" scheduled="+c.getBlockUpdateScheduler().forEachPending((x,y,z,st,t)->{})+" random="+c.getRandomBlockUpdateScheduler().forEachPending((x,y,z,st,t)->{})
                    +" state="+c.getGenerationState()+" resolved="+c.isStorageResolved()+" empty="+c.isColdHeldRuntimeContentEmpty());
        }
        if(mode.equals("cold-normal-ticks")){
            reject("ordinary-normal-world-existing-ticks","not exact empty cold-held native owner");
            getLogger().info("COLD_PENDING_NORMAL_TICKS_REFUSED");return;
        }
        if(mode.equals("cold-running")){
            reject("running-receipt","raw common receipt is not exact PENDING");
            runtimeTerrain(false);
            getLogger().info("COLD_PENDING_RUNNING_REFUSED");return;
        }
        var proof=verify();must(proof.inspectedCells()==786432&&proof.terrainSha256().size()==4,"exact full native proof");
        if(frozenMode&&mode.equals("cold-lease-active-mutate")){
            var lease=ColdPendingNativePreflight.reserveFrozen(level,expected,REQUESTED,roots(),chunks,frozenTicks);
            lease.activatePrivateRuntime();
            var c=chunks.get(TARGET);var scheduler=c.getRandomBlockUpdateScheduler();long ver=scheduler.getStorageChangeVersion();
            int x=TARGET.x()*16+8,z=TARGET.z()*16+8;
            var block=Block.get(BlockStone.PROPERTIES.getDefaultState(),level,x,195,z,0);
            try{lease.inPrivateRuntime(()->{scheduler.addLoaded(block,x,195,z,scheduler.getLastTick()+100000,0,true);return null;});throw new AssertionError("active frozen mutation accepted");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("lost exact owner"),"active mutation refused for wrong reason "+refused);}
            must(!scheduler.hasStorageChanges()&&scheduler.getStorageChangeVersion()==ver&&c.hasColdGenerationRecoveryPin(),"active loaded mutation guard");
            runtimeReceipt(expected);assertRuntimeHidden();
            getLogger().info("COLD_FROZEN_ACTIVE_MUTATION_REFUSED loaded-add unchanged storageVersion; raw held PENDING; no publication");return;
        }
        if(frozenMode&&mode.equals("cold-lease-mutate")){
            // addLoaded does not mark storage dirty; it must still invalidate the exact pin.
            try(var lease=ColdPendingNativePreflight.reserveFrozen(level,expected,REQUESTED,roots(),chunks,frozenTicks)){
                must(lease.proof().equals(proof),"frozen pinned native proof");
                var c=chunks.get(TARGET);must(!level.unloadChunk(TARGET.x(),TARGET.z(),false,false),"frozen lease unload escaped");
                var scheduler=c.getBlockUpdateScheduler();long ver=scheduler.getStorageChangeVersion();
                int x=TARGET.x()*16+8,z=TARGET.z()*16+8;
                var block=org.powernukkitx.block.Block.get(BlockStone.PROPERTIES.getDefaultState(),level,x,195,z,0);
                scheduler.addLoaded(block,x,195,z,scheduler.getLastTick()+100000,0,true);
                must(!scheduler.hasStorageChanges()&&scheduler.getStorageChangeVersion()==ver,"loaded mutation unexpectedly dirty");
                refused(lease::proof,"Cold recovery owner changed");
                refused(()->{try{lease.activatePrivateRuntime();}catch(IOException ex){throw new AssertionError(ex);}},"Cold recovery owner changed");
            }
            inaccessible();getLogger().info("COLD_FROZEN_LEASE_MUTATION_REFUSED loaded-add unchanged storageVersion; hold retained");return;
        }
        inaccessible();
        if(mode.equals("cold-eviction-red")){
            var c=chunks.get(TARGET);
            must(level.unloadChunk(TARGET.x(),TARGET.z(),false,false),"old forced unload did not reproduce");
            must(c.isDiscarded()&&level.getPhysicalChunkIfLoaded(TARGET.x(),TARGET.z())!=c,"old owner identity remained");
            getLogger().info("COLD_RESERVATION_RED observed proof loses exact owner on forced Level unload");return;
        }
        if(mode.equals("cold-reservation-green")){reservationControls(proof);return;}
        if(Set.of("cold-private-resume","cold-private-mid","cold-private-actor-cascade","cold-private-settle","cold-private-precommit","cold-private-postsync","cold-private-postsync-red").contains(mode)){coldRuntime(proof);return;}
        if(mode.equals("cold-normal-scope-red")||mode.equals("cold-normal-scope-green")){
            normalControls(proof,mode.endsWith("red"));return;
        }
        if(mode.equals("cold-generation-queue")){
            chunks.get(TARGET).getGenerationBlockUpdateQueue().add(BlockStone.PROPERTIES.getDefaultState(),TARGET.x()*16,195,TARGET.z()*16,1,0);
            reject("runtime-generation-queue","not exact empty cold-held native owner");
            getLogger().info("COLD_PENDING_GENERATION_QUEUE_REFUSED");return;
        }
        if(mode.equals("cold-live-limbo")){
            var m=LevelDBStorage.class.getDeclaredMethod("deferActorToLimbo",IChunk.class,CompoundTag.class,int.class,int.class);
            m.setAccessible(true);m.invoke(storage,chunks.get(TARGET),limboActor(),TARGET.x(),TARGET.z());
            must(storage.hasPendingLimboActors(level.getDimensionData(),TARGET.x(),TARGET.z()),"runtime limbo not created");
            reject("runtime-limbo","runtime limbo actor");
            getLogger().info("COLD_PENDING_LIVE_LIMBO_REFUSED");return;
        }
        must(mode.equals("cold-pending"),"unknown mode");
        var extra=decode(db.get(key(LevelDBKeyUtil.PNX_EXTRA_DATA)),false);
        var wrongHold=extra.copy().putString(GenerationPublicationHold.EXTRA_DATA_KEY,GenerationPublicationHold.create("7".repeat(64),proof.hold().owners()).encode());
        mutate("raw-hold",key(LevelDBKeyUtil.PNX_EXTRA_DATA),encode(wrongHold,false),"raw/live hold differs");
        var wrongReceipt=extra.copy().putString(KEY,expected.beginNativeEffects().encode());
        mutate("raw-phase-divergence",key(LevelDBKeyUtil.PNX_EXTRA_DATA),encode(wrongReceipt,false),"raw/live receipt differs");
        mutate("chunk-version",key(LevelDBKeyUtil.VERSION),new byte[]{0},"unsupported native chunk version");
        mutate("finalized-state",key(LevelDBKeyUtil.CHUNK_FINALIZED_STATE),ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putInt(99).array(),"raw chunk not exactly DONE");
        byte[] digestKey=LevelDBActorStorage.getDigestKey(TARGET.x(),TARGET.z(),level.getDimensionData());
        mutate("legacy-absent-digest",digestKey,null,"missing/nonempty native actor digest");
        mutate("nonempty-native-digest",digestKey,LevelDBActorStorage.writeDigest(List.of(4294967297L)),"missing/nonempty native actor digest");
        CompoundTag chest=new CompoundTag().putString("id","Chest").putInt("x",TARGET.x()*16+8).putInt("y",195).putInt("z",TARGET.z()*16+8);
        mutate("native-tile",key(LevelDBKeyUtil.BLOCK_ENTITIES),encode(chest,true),"unsupported raw BLOCK_ENTITIES");
        mutate("legacy-actor",key(LevelDBKeyUtil.ENTITIES),encode(limboActor(),true),"unsupported raw ENTITIES");
        var tick=new CompoundTag().putInt("currentTick",1).putList("tickList",new ListTag<CompoundTag>());
        mutate("scheduled-tick-key",key(LevelDBKeyUtil.PENDING_TICKS),encode(tick,true),"unsupported raw PENDING_TICKS");
        mutate("random-tick-key",key(LevelDBKeyUtil.RANDOM_TICKS),encode(tick,true),"unsupported raw RANDOM_TICKS");
        byte[] section=LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(TARGET.x(),TARGET.z(),12);
        must(db.get(section)!=null,"occupied fixture section absent");
        mutate("lost-occupied-native-section",section,null,"raw/live two-layer terrain differs");
        byte[] overworld="Overworld".getBytes(StandardCharsets.UTF_8);
        var root=decode(db.get(overworld),true);
        var actorList=new ListTag<CompoundTag>();actorList.add(limboActor());
        var bucket=new CompoundTag().putInt("ChunkX",TARGET.x()).putInt("ChunkZ",TARGET.z()).putList("EntityTagList",actorList);
        var buckets=new ListTag<CompoundTag>();buckets.add(bucket);
        var data=root.getCompound("data").copy().putList("LimboEntities",buckets);
        mutate("raw-limbo",overworld,encode(root.copy().putCompound("data",data),true),"raw limbo actor");
        var badList=new ListTag<StringTag>();badList.add(new StringTag("bad"));
        mutate("malformed-limbo-list",overworld,encode(root.copy().putCompound("data",root.getCompound("data").copy().putList("LimboEntities",badList)),true),"oversized/malformed raw limbo");
        must(verify().equals(proof),"exact proof changed after restored controls");
        inaccessible();getLogger().info("COLD_PENDING_PREFLIGHT_PASS owners=4 cells=786432 negativeControls=13 noActivation");
    }
}
