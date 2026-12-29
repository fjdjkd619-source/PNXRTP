package org.powernukkitx.terra.validation;

import org.powernukkitx.block.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Real native water scheduled update across boundary into warm-held neighbor.
 * A native random scheduler entry is independently counted (no random-effect claim).
 * Test-only direct tick invocation on exact loaded native chunks, no player. */
public final class NativeHeldNeighborTickProbe extends PluginBase{
    static final List<GenerationPublicationHold.Owner> OWNERS=List.of(new GenerationPublicationHold.Owner(18,18),new GenerationPublicationHold.Owner(18,19),new GenerationPublicationHold.Owner(19,18),new GenerationPublicationHold.Owner(19,19));
    static final GenerationPublicationHold HOLD=GenerationPublicationHold.create("d".repeat(64),OWNERS.subList(2,4));
    static final BlockState STONE=BlockStone.PROPERTIES.getDefaultState(),AIR=BlockAir.STATE,WATER=BlockWater.PROPERTIES.getDefaultState();
    static final int X=303,Z=302,Y=195;
    private Level level;private Level.ChunkPrewarmView retain;private List<Chunk> chunks;
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    @Override public void onDisable(){if(retain!=null)retain.close();}
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
        try{
            must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n")&&getServer().getOnlinePlayers().isEmpty(),"marked isolated fixture");
            level=getServer().getDefaultLevel();
            List<CompletableFuture<IChunk>> f=OWNERS.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
            CompletableFuture.allOf(f.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                try{if(error!=null)throw new IllegalStateException("normal fixture generation",error);chunks=f.stream().map(i->(Chunk)i.join()).toList();start();}
                catch(Throwable fail){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",fail);}
            }));
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    },20);}
    private Chunk owner(int x,int z){return chunks.stream().filter(c->c.getX()==x>>4&&c.getZ()==z>>4).findFirst().orElseThrow();}
    private void state(int x,int y,int z,BlockState value){owner(x,z).setBlockState(x&15,y,z&15,value,0);}
    private BlockState state(int x,int y,int z){return owner(x,z).getBlockState(x&15,y,z&15,0);}
    private boolean water(BlockState b){return b.getIdentifier().equals("minecraft:water")||b.getIdentifier().equals("minecraft:flowing_water");}
    private void start()throws Exception{
        retain=level.beginChunkPrewarm();
        for(Chunk c:chunks)must(retain.retainLoadedChunk(c.getX(),c.getZ())&&c.isInitiated()&&c.isGenerationComplete(),"native retained owners");
        for(int x=301;x<=306;x++)for(int z=300;z<=304;z++)for(int y=194;y<=197;y++)
            state(x,y,z,y==194||z==301||z==303||x==302||x==305?STONE:AIR);
        state(X,Y,Z,WATER);must(state(X+1,Y,Z).equals(AIR),"target air");
        List<Chunk> held=chunks.subList(2,4);
        for(Chunk c:held){
            must(c.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION)&&c.beginGenerationPublication(),"test-only private neighbor");
            c.armGenerationPublicationHold(HOLD);c.getExtraData().putString("pnx:test-private-neighbor-phase","PENDING");
        }
        var storage=((LevelDBProvider)held.getFirst().getProvider()).getStorage();
        storage.writePrivateGenerationGroupDurable(held);
        Chunk source=owner(X,Z);var scheduler=source.getBlockUpdateScheduler();var random=source.getRandomBlockUpdateScheduler();
        Block b=level.getBlock(X,Y,Z,0,false);must(b instanceof BlockLiquid,"actual native liquid");
        long due=Math.max(Math.max(scheduler.getLastTick(),random.getLastTick())+1,level.getCurrentTick()+1);
        scheduler.add(b,b,due,0,true);random.add(b,b,due,0,true);
        int scheduledBefore=scheduler.forEachPending((x,y,z,block,t)->{}),randomBefore=random.forEachPending((x,y,z,block,t)->{});
        must(scheduledBefore>=1&&randomBefore>=1,"queue setup");
        scheduler.tick(due);random.tick(due);
        boolean red=System.getProperty("pnxterra.privategroup.mode","").equals("neighbor-red");
        if(red){
            must(water(state(X+1,Y,Z))&&random.forEachPending((x,y,z,block,t)->{})==randomBefore-1,"old native neighbor leakage not reproduced");
            getLogger().info("HELD_NEIGHBOR_RED native scheduled water crossed into PENDING held neighbor; random queue drained");return;
        }
        must(state(X+1,Y,Z).equals(AIR)&&scheduler.forEachPending((x,y,z,block,t)->{})==scheduledBefore
                &&random.forEachPending((x,y,z,block,t)->{})==randomBefore,"held neighbor schedule not deferred");
        for(Chunk c:held){c.getExtraData().putString("pnx:test-private-neighbor-phase","SETTLED");c.setChanged();}
        storage.writePrivateGenerationGroupDurableAndReleaseHold(held,HOLD);
        for(Chunk c:held){must(c.confirmGenerationPublication(),"confirmed hold release");c.setAvailable(true);}
        scheduler.tick(due+1);random.tick(due+1);
        must(water(state(X+1,Y,Z))&&random.forEachPending((x,y,z,block,t)->{})==randomBefore-1,"native deferred updates did not resume");
        getLogger().info("HELD_NEIGHBOR_GREEN native scheduled water and random queue deferred; real water crossed only after release");
    }
}
