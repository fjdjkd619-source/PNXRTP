package org.powernukkitx.terra.validation;

import org.powernukkitx.block.*;
import org.powernukkitx.entity.item.EntityFallingBlock;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.OwnedNormalUpdateBatch;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Isolated native red/green: ordinary level ticks/normal updates must not
 * run on private publication owners; explicitly owned direct updates may.
 * No general fluid/actor settlement or production authorization claims. */
public final class NativeHeldOrdinaryUpdatesProbe extends PluginBase{
    static final List<GenerationPublicationHold.Owner> OWNERS=List.of(new GenerationPublicationHold.Owner(18,18),new GenerationPublicationHold.Owner(18,19),new GenerationPublicationHold.Owner(19,18),new GenerationPublicationHold.Owner(19,19));
    static final GenerationPublicationHold HOLD=GenerationPublicationHold.create("c".repeat(64),OWNERS);
    static final BlockState STONE=BlockStone.PROPERTIES.getDefaultState(),AIR=BlockAir.STATE,GRAVEL=BlockGravel.PROPERTIES.getDefaultState();
    static final int X=302,Z=302,Y=195,OX=304,OZ=304;
    private Level level;private Level.ChunkPrewarmView retain;
    private List<Chunk> chunks;private Level.QueuedUpdate ordinary;
    private OwnedNormalUpdateBatch batch;private boolean red,release;
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    @Override public void onDisable(){if(batch!=null)batch.close();if(retain!=null)retain.close();}
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
        try{
            must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked private fixture only");
            must(getServer().getOnlinePlayers().isEmpty(),"no real players");
            String mode=System.getProperty("pnxterra.privategroup.mode","");red=mode.equals("ordinary-red");release=mode.equals("ordinary-release");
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
    private boolean falling(){return chunks.stream().flatMap(c->c.getEntities().values().stream()).anyMatch(e->e instanceof EntityFallingBlock&&!e.isClosed());}
    private LevelDBProvider provider(){return (LevelDBProvider)chunks.getFirst().getProvider();}
    private void start()throws Exception{
        retain=level.beginChunkPrewarm();
        for(Chunk c:chunks){
            must(retain.retainLoadedChunk(c.getX(),c.getZ())&&c.isInitiated()&&c.isGenerationComplete(),"native retained owners");
            must(c.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION)&&c.beginGenerationPublication(),"test-only private reentry");
            c.armGenerationPublicationHold(HOLD);c.getExtraData().putString("pnx:test-private-update-phase","PENDING");
        }
        for(int x=299;x<=308;x++)for(int z=299;z<=308;z++)for(int y=190;y<=200;y++)state(x,y,z,y==190?STONE:AIR);
        state(X,Y,Z,GRAVEL);state(OX,Y,OZ,GRAVEL);
        provider().getStorage().writePrivateGenerationGroupDurable(chunks);
        var c=owner(X,Z);var scheduler=c.getBlockUpdateScheduler();long before=scheduler.getLastTick();
        must(before!=level.getCurrentTick(),"fixture needs distinct scheduler tick");
        var tick=Level.class.getDeclaredMethod("tickChunk",IChunk.class,int.class);tick.setAccessible(true);tick.invoke(level,c,0);
        must((scheduler.getLastTick()==before)!=red,"ordinary direct chunk tick fence expected red="+red);
        ordinary=new Level.QueuedUpdate(level.getBlock(X,Y,Z,0,false),null);
        must(level.getNormalUpdateQueue().add(ordinary),"ordinary enqueue");
        getServer().getScheduler().scheduleDelayedTask(this,()->observe(0),2);
    }
    private void observeReleased(int round){
        try{
            if(state(X,Y,Z).equals(GRAVEL)){must(round<15,"deferred ordinary update did not resume");getServer().getScheduler().scheduleDelayedTask(this,()->observeReleased(round+1),1);return;}
            must(state(X,Y,Z).equals(AIR)&&falling()&&!level.getNormalUpdateQueue().contains(ordinary),"deferred ordinary update not executed exactly after release");
            must(state(OX,Y,OZ).equals(GRAVEL),"unrequested second source moved");
            getLogger().info("HELD_ORDINARY_RELEASE deferred ordinary native gravity resumed after durable release");
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    }
    private void observe(int round){
        try{
            if(red){
                if(state(X,Y,Z).equals(GRAVEL)){must(round<15,"old ordinary update did not run");getServer().getScheduler().scheduleDelayedTask(this,()->observe(round+1),1);return;}
                must(state(X,Y,Z).equals(AIR)&&falling()&&!level.getNormalUpdateQueue().contains(ordinary),"old native leak not evidenced");
                getLogger().info("HELD_ORDINARY_RED ordinary gravel moved before RUNNING, normal queue drained, chunk tick advanced");
                return;
            }
            must(state(X,Y,Z).equals(GRAVEL)&&!falling()&&level.getNormalUpdateQueue().contains(ordinary),"held ordinary update leaked or lost");
            if(round<3){getServer().getScheduler().scheduleDelayedTask(this,()->observe(round+1),1);return;}
            if(release){
                for(var c:chunks){c.getExtraData().putString("pnx:test-private-update-phase","SETTLED");c.setChanged();}
                provider().getStorage().writePrivateGenerationGroupDurableAndReleaseHold(chunks,HOLD);
                for(var c:chunks){must(c.confirmGenerationPublication(),"publication release");c.setAvailable(true);}
                getServer().getScheduler().scheduleDelayedTask(this,()->observeReleased(0),2);
                return;
            }
            var owned=new HashMap<Long,IChunk>();for(var c:chunks)owned.put(Level.chunkHash(c.getX(),c.getZ()),c);
            batch=level.enqueueOwnedNormalUpdates(List.of(new OwnedNormalUpdateBatch.Root(OX,Y-1,OZ)),owned,()->{
                must(state(X,Y,Z).equals(GRAVEL)&&state(OX,Y,OZ).equals(GRAVEL),"before owned effects");
                for(var c:chunks){c.getExtraData().putString("pnx:test-private-update-phase","RUNNING");c.setChanged();}
                provider().getStorage().writePrivateGenerationGroupDurable(chunks);
            });
            batch.drained().whenComplete((n,failure)->getServer().getScheduler().scheduleTask(this,()->{
                try{
                    if(failure!=null)throw new IllegalStateException("owned effect",failure);
                    must(n==batch.total()&&batch.hasStarted()&&state(OX,Y,OZ).equals(AIR)&&falling(),"actual owned gravity not executed");
                    must(state(X,Y,Z).equals(GRAVEL)&&level.getNormalUpdateQueue().contains(ordinary),"ordinary queue not deferred");
                    getLogger().info("HELD_ORDINARY_GREEN ordinary deferred and scheduler unchanged; owned native gravity executed after durable RUNNING");
                }catch(Throwable e){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",e);}
            }));
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    }
}
