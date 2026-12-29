package org.powernukkitx.terra.validation;

import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.ReadOptions;
import org.powernukkitx.block.*;
import org.powernukkitx.block.property.CommonBlockProperties;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.math.Vector3;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.utils.BlockUpdateEntry;
import java.io.ByteArrayInputStream;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Isolated actual native scheduled+random tick storage, no native effect dispatch. */
public final class NativeTickPersistenceProbe extends PluginBase {
    private static final int X=18,Z=18,BX=X*16+8,BZ=Z*16+8,Y=195;
    private static final long BASE=(long)Integer.MAX_VALUE+1000L;
    private static final int REPEATS=2001;
    private static final GenerationPublicationHold HOLD=GenerationPublicationHold.create("d".repeat(64),
            List.of(new GenerationPublicationHold.Owner(X,Z),new GenerationPublicationHold.Owner(X+1,Z)));
    private Level level;
    private Level.ChunkPrewarmView retain;
    private String mode;
    private static void must(boolean condition,String message){if(!condition)throw new AssertionError(message);}
    private LevelDBProvider provider(){return (LevelDBProvider)level.getProvider();}
    private static BlockState water(int depth){return BlockWater.PROPERTIES.getDefaultState().setPropertyValue(
            BlockWater.PROPERTIES,CommonBlockProperties.LIQUID_DEPTH.createValue(depth));}
    private record Row(BlockState state,int x,int layer,int order,boolean check,long target){}
    private static List<Row> rows(){return List.of(
            new Row(water(0),BX,0,0,true,BASE+10000),
            new Row(water(3),BX,0,0,true,BASE+10000),
            new Row(water(0),BX,1,7,false,BASE+10000),
            new Row(water(0),BX,1,-3,true,BASE+10000),
            new Row(BlockStone.PROPERTIES.getDefaultState(),BX+1,0,0,true,BASE+10001));}
    private void add(Chunk c,Row r){
        var block=Block.get(r.state(),level,r.x(),Y,BZ,r.layer());
        must(block.layer==r.layer(),"fixture block layer");
        var pos=new Vector3(r.x(),Y,BZ);
        c.getBlockUpdateScheduler().add(block,pos,r.target(),r.order(),r.check());
        c.getRandomBlockUpdateScheduler().add(block,pos,r.target(),r.order(),r.check());
    }
    private NbtMap raw(LevelDBKeyUtil type)throws Exception{
        byte[] bytes=provider().getStorage().getDb().get(type.getKey(X,Z),new ReadOptions().verifyChecksums(true));
        must(bytes!=null,"missing native tick data "+type);
        try(var in=NbtUtils.createReaderLE(new ByteArrayInputStream(bytes))){return (NbtMap)in.readTag();}
    }
    private void verifyRaw(boolean green)throws Exception{
        for(var type:List.of(LevelDBKeyUtil.PENDING_TICKS,LevelDBKeyUtil.RANDOM_TICKS)){
            var n=raw(type);var list=n.getList("tickList",NbtType.COMPOUND);
            must(list.size()==REPEATS+4,"raw row count "+list.size());
            must(n.getInt("currentTick")==((int)BASE),"legacy tick field");
            if(green){
                must(n.getLong("pnxCurrentTick64")==BASE&&n.getInt("pnxTickFormat")==1,"native full clock missing");
                for(Row r:rows()){
                    long count=list.stream().filter(t->t.getInt("x")==r.x()&&t.getInt("y")==Y&&t.getInt("z")==BZ
                            &&t.getLong("time")==r.target()&&t.getInt("pnxLayer")==r.layer()
                            &&t.getInt("pnxOrder")==r.order()&&t.getBoolean("pnxCheck")==r.check()
                            &&t.getCompound("blockState").equals(r.state().getBlockStateTag())).count();
                    must(count==(r.x()==BX+1?REPEATS:1),"raw exact full row "+r+" count="+count);
                }
            }else{
                must(!n.containsKey("pnxCurrentTick64")&&!n.containsKey("pnxTickFormat")
                        &&list.stream().noneMatch(r->r.containsKey("pnxLayer")||r.containsKey("pnxOrder")||r.containsKey("pnxCheck")),"old serializer unexpectedly exact");
            }
            getLogger().info("NATIVE_TICK_RAW type="+type+" count="+list.size()+" full="+green+" base="+n.getInt("currentTick"));
        }
    }
    private void verifyLive(Map<BlockUpdateEntry,Long> actual,boolean green,boolean legacy,boolean random,long now){
        int expected=green?REPEATS+4:legacy?3:2;
        must(actual.size()==expected,"cold queue count "+actual.size()+" expected "+expected);
        if(green){
            for(Row r:rows()){
                long target=random?r.target():now+r.target()-BASE;
                long count=actual.entrySet().stream().filter(e->{
                    var k=e.getKey();return k.pos.getFloorX()==r.x()&&k.pos.getFloorY()==Y&&k.pos.getFloorZ()==BZ
                        &&k.block.getBlockState().getBlockStateTag().equals(r.state().getBlockStateTag())
                        &&k.block.layer==r.layer()&&k.priority==r.order()&&k.checkBlockWhenUpdate==r.check()&&e.getValue()==target;
                }).count();
                must(count==(r.x()==BX+1?REPEATS:1),"cold exact full row "+r+" count="+count+" target="+target);
            }
        }else{
            long waterCount=actual.keySet().stream().filter(k->k.pos.getFloorX()==BX).count();
            must(waterCount==(legacy?2:1),"legacy identifier-only dedup");
            for(var e:actual.entrySet()){
                var k=e.getKey();
                must(k.block.layer==0&&k.priority==0&&k.checkBlockWhenUpdate,"legacy defaults");
                long target=BASE+10000+(k.pos.getFloorX()==BX+1?1:0);
                if(!random)target=now+target-(int)BASE;
                must(e.getValue()==target,"legacy clock mismatch");
            }
        }
        getLogger().info("NATIVE_TICK_LIVE random="+random+" count="+actual.size()+" exact="+green+" legacy="+legacy);
    }
    @Override public void onDisable(){if(retain!=null)retain.close();}
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{
                must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked diagnostic only");
                must(getServer().getOnlinePlayers().isEmpty(),"no real players");
                level=getServer().getDefaultLevel();mode=System.getProperty("pnxterra.privategroup.mode","");
                if(mode.startsWith("tick-cold-")){cold();return;}
                if(mode.startsWith("tick-hydrate-")){hydrate();return;}
                var first=level.requestChunkGenerationToState(X,Z,ChunkGenerationState.COMPLETE);
                var second=level.requestChunkGenerationToState(X+1,Z,ChunkGenerationState.COMPLETE);
                CompletableFuture.allOf(first,second).whenComplete((raw,error)->getServer().getScheduler().scheduleTask(this,()->{
                    try{if(error!=null)throw new IllegalStateException(error);seed((Chunk)first.join(),(Chunk)second.join());}
                    catch(Throwable e){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",e);}
                }));
            }catch(Throwable e){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",e);}
        },20);
    }
    private void seed(Chunk c,Chunk neighbor)throws Exception{
        retain=level.beginChunkPrewarm();
        var owners=List.of(c,neighbor);
        for(Chunk owner:owners){
            must(retain.retainLoadedChunk(owner.getX(),owner.getZ())&&owner.isInitiated()&&owner.isAvailable(),"warm native owner");
            must(owner.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION)&&owner.beginGenerationPublication(),"fixture reentry");
            owner.armGenerationPublicationHold(HOLD);
        }
        must(c.getBlockUpdateScheduler().forEachPending((x,y,z,s,t)->{})==0&&c.getRandomBlockUpdateScheduler().forEachPending((x,y,z,s,t)->{})==0,"true flat empty scheduler");
        c.getBlockUpdateScheduler().tick(BASE);c.getRandomBlockUpdateScheduler().setLastTick(BASE);
        for(Row r:rows())for(int i=0;i<(r.x()==BX+1?REPEATS:1);i++)add(c,r);
        must(c.getBlockUpdateScheduler().forEachPending((x,y,z,s,t)->{})==REPEATS+4&&c.getRandomBlockUpdateScheduler().forEachPending((x,y,z,s,t)->{})==REPEATS+4,"source pending records");
        provider().getStorage().writePrivateGenerationGroupDurable(owners);
        boolean green=mode.equals("tick-seed-green");verifyRaw(green);
        getLogger().info("NATIVE_TICK_SEED_"+(green?"GREEN":"RED")+" actual sync native hold");
    }
    private void hydrate()throws Exception{
        boolean green=mode.equals("tick-hydrate-green"),legacy=mode.equals("tick-hydrate-legacy");
        long now=level.getCurrentTick();
        Chunk c=(Chunk)provider().acquireChunk(X,Z);
        must(!c.isStorageResolved()&&!c.isInitiated(),"actual unhydrated placeholder");
        must(provider().loadPersistentChunk(c)&&c.isStorageResolved()&&c.hasPersistentGenerationPublicationHold(),"actual native placeholder hydration");
        must(!c.isInitiated()&&!c.isAvailable()&&level.getChunkIfLoaded(X,Z)==null,"no public access/dispatch");
        if(green||legacy){
            verifyRaw(green);
            verifyLive(c.getBlockUpdateScheduler().getPendingBlockUpdatesWithTime(),green,legacy,false,now);
            verifyLive(c.getRandomBlockUpdateScheduler().getPendingBlockUpdatesWithTime(),green,legacy,true,now);
            must(c.getBlockUpdateScheduler().getLastTick()==now,"scheduled load basis not copied");
            must(c.getBlockUpdateScheduler().hasStorageChanges()==legacy&&c.getRandomBlockUpdateScheduler().hasStorageChanges()==legacy,"legacy queue normalization dirty state not copied");
        }else{
            verifyRaw(true);
            for(var queue:List.of(c.getBlockUpdateScheduler().getPendingBlockUpdatesWithTime(),c.getRandomBlockUpdateScheduler().getPendingBlockUpdatesWithTime())){
                must(queue.size()==REPEATS+4&&queue.keySet().stream().allMatch(k->k.block.layer==0&&k.priority==0&&k.checkBlockWhenUpdate),"old placeholder metadata loss not reproduced");
            }
            getLogger().info("NATIVE_TICK_HYDRATE_RED native v1 raw records but 4 layer/order/check variants collapsed to defaults");
        }
        getLogger().info("NATIVE_TICK_HYDRATE_"+(green?"GREEN":legacy?"LEGACY":"RED")+"_PASS exact held placeholder");
    }
    private void cold()throws Exception{
        boolean green=mode.equals("tick-cold-green"),legacy=mode.equals("tick-cold-legacy");
        long now=level.getCurrentTick();Chunk c=(Chunk)provider().getChunk(X,Z,false);
        must(c!=null&&c.hasPersistentGenerationPublicationHold()&&!c.isInitiated()&&!c.isAvailable(),"cold raw quarantine");
        verifyRaw(green);
        verifyLive(c.getBlockUpdateScheduler().getPendingBlockUpdatesWithTime(),green,legacy,false,now);
        verifyLive(c.getRandomBlockUpdateScheduler().getPendingBlockUpdatesWithTime(),green,legacy,true,now);
        must(c.getRandomBlockUpdateScheduler().getLastTick()==(green?BASE:(int)BASE),"random full persisted tick");
        must(level.getChunkIfLoaded(X,Z)==null&&!c.isAvailable(),"no public access/dispatch");
        getLogger().info("NATIVE_TICK_COLD_"+(green?"GREEN":legacy?"LEGACY":"RED")+" raw hold preserved");
    }
}
