package org.powernukkitx.terra.validation;

import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.*;
import org.powernukkitx.block.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.math.Vector3;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.physics.NativeFrozenTickCheckpoint;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsGroupReceipt;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsOwnerClosure;
import org.powernukkitx.terra.crosschunk.physics.ColdPendingNativePreflight;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;
import org.powernukkitx.terra.crosschunk.physics.NativeFrozenTickCheckpoint.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

public class NativeFrozenTickCheckpointProbe extends PluginBase{
    static final List<ChunkPos> OWNERS=List.of(new ChunkPos(18,18),new ChunkPos(18,19),new ChunkPos(19,18),new ChunkPos(19,19));

    Level level;Level.ChunkPrewarmView retain;
    private boolean gravitySeed;
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    interface Checked{void run()throws Exception;}
    static void reject(Checked check,String label)throws Exception{
        try{check.run();}catch(IllegalStateException|IllegalArgumentException ex){System.out.println("FROZEN_TICK_REFUSED "+label+" "+ex.getMessage());return;}
        throw new AssertionError(label+" accepted");
    }
    LevelDBProvider provider(){return (LevelDBProvider)level.getProvider();}
    @Override public void onDisable(){if(retain!=null)retain.close();}
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{
                must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n")&&getServer().getOnlinePlayers().isEmpty(),"marked isolated fixture");
                level=getServer().getDefaultLevel();
                gravitySeed=System.getProperty("pnxterra.privategroup.mode","").equals("frozen-group-seed");
                if(System.getProperty("pnxterra.privategroup.mode","").equals("frozen-cold")){
                    var reopening=OWNERS.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
                    CompletableFuture.allOf(reopening.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                        try{
                            must(error!=null&&reopening.stream().allMatch(CompletableFuture::isCompletedExceptionally),"cold held public request must fail");
                            cold();
                        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
                    }));
                    return;
                }
                var fs=OWNERS.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
                CompletableFuture.allOf(fs.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                    try{if(error!=null)throw new IllegalStateException(error);seed(fs.stream().map(f->(Chunk)f.join()).toList());}
                    catch(Throwable e){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",e);}
                }));
            }catch(Throwable e){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",e);}
        },20);
    }
    private static String text(QueueProof q){return q.count()+"\t"+q.clock()+"\t"+q.nativeIdentity()+"\t"+q.delayIdentity();}
    private static QueueProof queue(String[] fields,int offset){return new QueueProof(Integer.parseInt(fields[offset]),Long.parseLong(fields[offset+1]),fields[offset+2],fields[offset+3]);}
    void seed(List<Chunk> chunks)throws Exception{
        retain=level.beginChunkPrewarm();int naturalScheduled=0,naturalRandom=0;
        for(var c:chunks){
            must(retain.retainLoadedChunk(c.getX(),c.getZ())&&c.isInitiated()&&c.isAvailable(),"warm native owner");
            must(c.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION)&&c.beginGenerationPublication(),"fixture reentry");
            naturalScheduled+=c.getBlockUpdateScheduler().forEachPending((x,y,z,s,t)->{});
            naturalRandom+=c.getRandomBlockUpdateScheduler().forEachPending((x,y,z,s,t)->{});
        }
        if(gravitySeed){
            // Same independent four-owner dry gravity fixture used for v1.
            for(int x=NativeFencedInitialPhysicsGroupProbe.LOW_X;x<=NativeFencedInitialPhysicsGroupProbe.HIGH_X;x++)
                for(int z=NativeFencedInitialPhysicsGroupProbe.LOW_Z;z<=NativeFencedInitialPhysicsGroupProbe.HIGH_Z;z++)
                    for(int y=NativeFencedInitialPhysicsGroupProbe.FLOOR;y<=NativeFencedInitialPhysicsGroupProbe.TOP;y++){
                        final int cx=x>>4,cz=z>>4;
                        var c=chunks.stream().filter(k->k.getX()==cx&&k.getZ()==cz).findFirst().orElseThrow();
                        c.setBlockState(x&15,y,z&15,NativeFencedInitialPhysicsGroupProbe.expected(x,y,z,0,false),0);
                        c.setBlockState(x&15,y,z&15,BlockAir.STATE,1);
                    }
        }
        // Actual native normal terrain queues are kept; add a small distinct
        // future panel to make layer/order/flag mutation sensitivity guaranteed.
        Chunk c=chunks.getFirst();int x=c.getX()*16+8,z=c.getZ()*16+8;
        var pos=new Vector3(x,195,z);long tick=level.getCurrentTick()+10000;
        for(int i=0;i<4;i++){
            int layer=i%2;var block=Block.get(BlockWater.PROPERTIES.getDefaultState(),level,x,195,z,layer);
            c.getBlockUpdateScheduler().add(block,pos,tick+i,i-2,i%2==0);
            c.getRandomBlockUpdateScheduler().add(block,pos,tick+i,i-2,i%2==0);
        }
        prepareFixtureJournal(chunks);
        StringBuilder independent=new StringBuilder();int total=0;
        Map<ChunkPos,Proof> proofs=new TreeMap<>();
        Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> projections=new TreeMap<>();
        for(var owner:chunks){
            var p=NativeFrozenTickCheckpoint.captureBeforeHold(level,owner);
            var target=new ChunkPos(owner.getX(),owner.getZ());proofs.put(target,p);
            // Explicit diagnostic root; this receipt is not a production WAL projection.
            var roots=gravitySeed?NativeFencedInitialPhysicsGroupProbe.ROOTS.stream().filter(r->r.chunk().equals(target)).toList()
                    :target.equals(OWNERS.getFirst())?List.of(new PhysicsIntent(owner.getX()*16+8,200,owner.getZ()*16+8,true)):List.<PhysicsIntent>of();
            projections.put(target,new InitialPhysicsOwnerClosure.Projection(target,ColdPendingNativePreflight.capturePrivateTerrain(level,owner),roots));
            independent.append(owner.getX()).append('\t').append(owner.getZ()).append('\t').append(text(p.scheduled())).append('\t').append(text(p.random())).append('\n');
            total+=p.scheduled().count()+p.random().count();
        }
        var pending=InitialPhysicsGroupReceipt.prepare(level.getName()+"|"+level.getSeed()+"|dimension="+level.getDimension(),gravitySeed?NativeFencedInitialPhysicsGroupProbe.REQUESTED:OWNERS,projections);
        var bound=bindFixtureJournal(NativeFrozenTickCheckpoint.bind(pending,proofs));var hold=NativeFrozenTickCheckpoint.requireBoundHold(bound,proofs);
        Files.writeString(Path.of("independent-group.txt"),bound.encode(),StandardOpenOption.CREATE_NEW);
        Files.writeString(Path.of("independent-ticks.tsv"),independent,StandardOpenOption.CREATE_NEW);
        persistFixtureCheckpoint(chunks,bound,proofs,hold);
        // Supplement the pre-write semantic certificate with exact committed raw
        // tick bytes, independently hashed before any cold repair or settlement.
        StringBuilder committed=new StringBuilder();
        var db=provider().getStorage().getDb();var opt=new ReadOptions().verifyChecksums(true);
        for(var owner:chunks){
            committed.append(owner.getX()).append('\t').append(owner.getZ());
            for(var key:List.of(LevelDBKeyUtil.PENDING_TICKS,LevelDBKeyUtil.RANDOM_TICKS)){
                byte[] raw=db.get(key.getKey(owner.getX(),owner.getZ(),owner.getDimensionData()),opt);
                committed.append('\t').append(raw==null?"-":HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(raw)));
            }
            committed.append('\n');
        }
        Files.writeString(Path.of("independent-raw-ticks.tsv"),committed,StandardOpenOption.CREATE_NEW);
        getLogger().info("FROZEN_TICK_SEED actual held normal owners=4 nativeNaturalScheduled="+naturalScheduled+" nativeNaturalRandom="+naturalRandom+" total="+total+" gravity="+gravitySeed);
    }
    protected void persistFixtureCheckpoint(List<Chunk> chunks,InitialPhysicsGroupReceipt bound,Map<ChunkPos,Proof> proofs,
            org.powernukkitx.level.format.GenerationPublicationHold hold)throws Exception{
        for(var owner:chunks){
            owner.armGenerationPublicationHold(hold);
            owner.getExtraData().putString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY,bound.encode());owner.setChanged();
            must(NativeFrozenTickCheckpoint.captureWarm(level,owner).equals(proofs.get(new ChunkPos(owner.getX(),owner.getZ()))),"changed during hold binding");
        }
        provider().getStorage().writePrivateGenerationGroupDurable(chunks);
    }
    /** Optional journal-aware subclass for the v3 test; v2 stays identical. */
    protected void prepareFixtureJournal(List<Chunk> chunks)throws Exception{}
    protected InitialPhysicsGroupReceipt bindFixtureJournal(InitialPhysicsGroupReceipt pending)throws Exception{return pending;}
    void cold()throws Exception{
        Map<ChunkPos,Proof> exp=new TreeMap<>();Map<ChunkPos,Chunk> physical=new TreeMap<>();
        for(String l:Files.readAllLines(Path.of("independent-ticks.tsv"))){
            var f=l.split("\t");must(f.length==10,"receipt fields");
            exp.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),new Proof(queue(f,2),queue(f,6)));
        }
        must(exp.keySet().equals(Set.copyOf(OWNERS)),"exact independently stored owner set");
        for(var p:OWNERS){
            Chunk c=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());
            must(c!=null&&c.isStorageResolved()&&c.isGenerationComplete()&&c.hasPersistentGenerationPublicationHold(),"actual generation-manager placeholder hydrate");
            physical.put(p,c);
        }
        var bound=InitialPhysicsGroupReceipt.decode(Files.readString(Path.of("independent-group.txt")));
        must(NativeFrozenTickCheckpoint.verifyColdBound(level,physical,bound,exp).equals(exp),"exact cold bound proof");
        must(NativeFrozenTickCheckpoint.verifyCold(level,physical,exp).equals(exp),"exact cold unbound observation");
        var legacy=new InitialPhysicsGroupReceipt(bound.worldSha256(),bound.members(),bound.activeRootCount(),bound.rootsSha256(),bound.phase(),bound.effectsSha256());
        reject(()->NativeFrozenTickCheckpoint.verifyColdBound(level,physical,legacy,exp),"legacy-receipt");
        reject(()->NativeFrozenTickCheckpoint.verifyColdBound(level,physical,legacy.bindFrozenTicks("a".repeat(64)),exp),"foreign-tick-binding");
        reject(()->NativeFrozenTickCheckpoint.verifyColdBound(level,physical,bound.beginNativeEffects(),exp),"running-receipt");
        int total=exp.values().stream().mapToInt(p->p.scheduled().count()+p.random().count()).sum();
        getLogger().info("FROZEN_TICK_COLD native raw/live independently bound records="+total+" owners=4");
        var first=OWNERS.getFirst();var chunk=physical.get(first);
        var db=provider().getStorage().getDb();
        byte[] metaKey=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(first.x(),first.z());byte[] meta=db.get(metaKey,new ReadOptions().verifyChecksums(true));
        NbtMap metadata;try(var in=NbtUtils.createReader(new ByteArrayInputStream(meta))){metadata=(NbtMap)in.readTag();}
        var metaOut=new ByteArrayOutputStream();try(var writer=NbtUtils.createWriter(metaOut)){writer.writeTag(metadata.toBuilder().putString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY,legacy.encode()).build());}
        try{
            db.put(metaKey,metaOut.toByteArray(),new WriteOptions().sync(true));
            reject(()->NativeFrozenTickCheckpoint.verifyColdBound(level,physical,bound,exp),"raw-group-receipt-tamper");
        }finally{db.put(metaKey,meta,new WriteOptions().sync(true));}
        must(Arrays.equals(meta,db.get(metaKey,new ReadOptions().verifyChecksums(true))),"exact metadata restoration");
        byte[] key=LevelDBKeyUtil.PENDING_TICKS.getKey(first.x(),first.z(),chunk.getDimensionData());
        byte[] before=db.get(key,new ReadOptions().verifyChecksums(true));must(before!=null,"fixture tick raw");
        NbtMap n;try(var in=NbtUtils.createReaderLE(new ByteArrayInputStream(before))){n=(NbtMap)in.readTag();}
        var rows=new ArrayList<>(n.getList("tickList",NbtType.COMPOUND));var item=rows.getFirst();
        rows.set(0,item.toBuilder().putInt("pnxOrder",item.getInt("pnxOrder")+1).build());
        var changed=n.toBuilder().putList("tickList",NbtType.COMPOUND,rows).build();
        var out=new ByteArrayOutputStream();try(var writer=NbtUtils.createWriterLE(out)){writer.writeTag(changed);}
        try{
            db.put(key,out.toByteArray(),new WriteOptions().sync(true));
            reject(()->NativeFrozenTickCheckpoint.verifyCold(level,physical,exp),"raw-order-tamper");
        }finally{db.put(key,before,new WriteOptions().sync(true));}
        must(Arrays.equals(before,db.get(key,new ReadOptions().verifyChecksums(true))),"exact raw restoration");
        must(NativeFrozenTickCheckpoint.verifyColdBound(level,physical,bound,exp).equals(exp),"restored raw bound proof");
        var incomplete=new TreeMap<>(physical);incomplete.remove(first);
        reject(()->NativeFrozenTickCheckpoint.verifyCold(level,incomplete,exp),"missing-owner");
        var wrong=new TreeMap<>(exp);wrong.put(first,exp.get(OWNERS.getLast()));
        reject(()->NativeFrozenTickCheckpoint.verifyColdBound(level,physical,bound,wrong),"wrong-independent-receipt");
        int x=chunk.getX()*16+9,z=chunk.getZ()*16+9;
        var pos=new Vector3(x,195,z);
        var block=Block.get(BlockStone.PROPERTIES.getDefaultState(),level,x,195,z,0);
        chunk.getBlockUpdateScheduler().add(block,pos,level.getCurrentTick()+10000,0,true);
        reject(()->NativeFrozenTickCheckpoint.verifyCold(level,physical,exp),"live-extra-tick");
        for(var c:physical.values())must(!c.isInitiated()&&!c.isAvailable()&&c.hasPersistentGenerationPublicationHold(),"no publication");
        getLogger().info("FROZEN_TICK_COLD_PASS actual raw/timing/metadata proof; 8 negatives; durable group binding; no effects");
    }
}
