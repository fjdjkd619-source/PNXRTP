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
import org.powernukkitx.terra.crosschunk.physics.NativeFrozenTickCheckpoint.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

public final class NativeFrozenTickCheckpointProbe extends PluginBase{
    static final List<ChunkPos> OWNERS=List.of(new ChunkPos(18,18),new ChunkPos(18,19),new ChunkPos(19,18),new ChunkPos(19,19));
    static final GenerationPublicationHold HOLD=GenerationPublicationHold.create("e".repeat(64),
            OWNERS.stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
    Level level;Level.ChunkPrewarmView retain;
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
            c.armGenerationPublicationHold(HOLD);
            naturalScheduled+=c.getBlockUpdateScheduler().forEachPending((x,y,z,s,t)->{});
            naturalRandom+=c.getRandomBlockUpdateScheduler().forEachPending((x,y,z,s,t)->{});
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
        StringBuilder independent=new StringBuilder();int total=0;
        for(var owner:chunks){
            var p=NativeFrozenTickCheckpoint.captureWarm(level,owner);
            independent.append(owner.getX()).append('\t').append(owner.getZ()).append('\t').append(text(p.scheduled())).append('\t').append(text(p.random())).append('\n');
            total+=p.scheduled().count()+p.random().count();
        }
        Files.writeString(Path.of("independent-ticks.tsv"),independent,StandardOpenOption.CREATE_NEW);
        provider().getStorage().writePrivateGenerationGroupDurable(chunks);
        getLogger().info("FROZEN_TICK_SEED actual held normal owners=4 nativeNaturalScheduled="+naturalScheduled+" nativeNaturalRandom="+naturalRandom+" total="+total);
    }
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
        must(NativeFrozenTickCheckpoint.verifyCold(level,physical,exp).equals(exp),"exact cold proof");
        int total=exp.values().stream().mapToInt(p->p.scheduled().count()+p.random().count()).sum();
        getLogger().info("FROZEN_TICK_COLD native raw/live independently bound records="+total+" owners=4");
        var first=OWNERS.getFirst();var chunk=physical.get(first);
        var db=provider().getStorage().getDb();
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
        must(NativeFrozenTickCheckpoint.verifyCold(level,physical,exp).equals(exp),"restored raw proof");
        var incomplete=new TreeMap<>(physical);incomplete.remove(first);
        reject(()->NativeFrozenTickCheckpoint.verifyCold(level,incomplete,exp),"missing-owner");
        var wrong=new TreeMap<>(exp);wrong.put(first,exp.get(OWNERS.getLast()));
        reject(()->NativeFrozenTickCheckpoint.verifyCold(level,physical,wrong),"wrong-independent-receipt");
        int x=chunk.getX()*16+9,z=chunk.getZ()*16+9;
        var pos=new Vector3(x,195,z);
        var block=Block.get(BlockStone.PROPERTIES.getDefaultState(),level,x,195,z,0);
        chunk.getBlockUpdateScheduler().add(block,pos,level.getCurrentTick()+10000,0,true);
        reject(()->NativeFrozenTickCheckpoint.verifyCold(level,physical,exp),"live-extra-tick");
        for(var c:physical.values())must(!c.isInitiated()&&!c.isAvailable()&&c.hasPersistentGenerationPublicationHold(),"no publication");
        getLogger().info("FROZEN_TICK_COLD_PASS actual raw/timing/metadata proof; 4 negatives; no effects");
    }
}
