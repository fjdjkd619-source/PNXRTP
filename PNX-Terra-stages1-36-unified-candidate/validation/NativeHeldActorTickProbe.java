package org.powernukkitx.terra.validation;

import org.powernukkitx.block.*;
import org.powernukkitx.blockentity.*;
import org.powernukkitx.entity.Entity;
import org.powernukkitx.entity.item.EntityFallingBlock;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.OwnedNormalUpdateBatch;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.math.Vector3;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.plugin.PluginBase;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Actual warm held native actors; no production group caller. */
public final class NativeHeldActorTickProbe extends PluginBase {
    static final List<GenerationPublicationHold.Owner> OWNERS=List.of(new GenerationPublicationHold.Owner(18,18),new GenerationPublicationHold.Owner(18,19),new GenerationPublicationHold.Owner(19,18),new GenerationPublicationHold.Owner(19,19));
    static final GenerationPublicationHold HOLD=GenerationPublicationHold.create("a".repeat(64),OWNERS);
    static final int X=302,Y=195,Z=302;
    private Level level; private Level.ChunkPrewarmView retain;private List<Chunk> chunks;
    private Entity actor;private BlockEntityFurnace furnace;private int tick0,burn0;private double y0;private boolean red,invalid;private OwnedNormalUpdateBatch batch;
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    @Override public void onDisable(){if(batch!=null)batch.close();if(retain!=null)retain.close();}
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
        try{
            must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked private fixture only");
            must(getServer().getOnlinePlayers().isEmpty(),"no real players");
            String mode=System.getProperty("pnxterra.privategroup.mode","");
            red=mode.equals("actor-red");invalid=mode.equals("actor-invalid");
            level=getServer().getDefaultLevel();
            var futures=OWNERS.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
            CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                try{if(error!=null)throw new IllegalStateException(error);chunks=futures.stream().map(f->(Chunk)f.join()).toList();start();}
                catch(Throwable fail){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",fail);}
            }));
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    },20);}
    private Chunk owner(int x,int z){return chunks.stream().filter(c->c.getX()==x>>4&&c.getZ()==z>>4).findFirst().orElseThrow();}
    private void state(int x,int y,int z,BlockState value){owner(x,z).setBlockState(x&15,y,z&15,value,0);}
    private void start()throws Exception{
        retain=level.beginChunkPrewarm();for(Chunk c:chunks)must(retain.retainLoadedChunk(c.getX(),c.getZ())&&c.isInitiated()&&c.isGenerationComplete(),"native retained owners");
        for(int x=299;x<=308;x++)for(int z=299;z<=308;z++)for(int y=190;y<=200;y++)state(x,y,z,y==190?BlockStone.PROPERTIES.getDefaultState():BlockAir.STATE);
        if(invalid)state(304,Y,304,BlockGravel.PROPERTIES.getDefaultState());
        var c=owner(X,Z);
        actor=Entity.createEntity(Entity.FALLING_BLOCK,c,Entity.getDefaultNBT(new Vector3(X+.5,Y,Z+.5)).putCompound("Block",CompoundTag.fromNetwork(BlockGravel.PROPERTIES.getDefaultState().getBlockStateTag()).copy()));
        must(actor instanceof EntityFallingBlock&&actor.chunk==c,"preexisting native falling actor");
        state(X-1,191,Z-1,BlockFurnace.PROPERTIES.getDefaultState());
        furnace=(BlockEntityFurnace)BlockEntity.createBlockEntity(BlockEntity.FURNACE,c,new CompoundTag().putString("id",BlockEntity.FURNACE).putInt("x",X-1).putInt("y",191).putInt("z",Z-1).putShort("BurnTime",(short)100));
        must(furnace!=null&&furnace.getBurnTime()==100,"native burning furnace");
        furnace.scheduleUpdate(); actor.scheduleUpdate();
        for(Chunk own:chunks){
            must(own.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION)&&own.beginGenerationPublication(),"test-only private reentry");
            own.armGenerationPublicationHold(HOLD);own.getExtraData().putString("pnx:test-private-actor-phase","PENDING");
        }
        ((LevelDBProvider)c.getProvider()).getStorage().writePrivateGenerationGroupDurable(chunks);
        tick0=actor.lastUpdate;y0=actor.y;burn0=furnace.getBurnTime();
        getServer().getScheduler().scheduleDelayedTask(this,()->observe(0),3);
    }
    private void startInvalidActor(){
        var exact=new HashMap<Long,IChunk>();for(Chunk c:chunks)exact.put(Level.chunkHash(c.getX(),c.getZ()),c);
        batch=level.enqueueOwnedNormalUpdates(List.of(new OwnedNormalUpdateBatch.Root(304,Y-1,304)),exact,()->{
            for(Chunk c:chunks){c.getExtraData().putString("pnx:test-private-actor-phase","RUNNING");c.setChanged();}
            ((LevelDBProvider)chunks.getFirst().getProvider()).getStorage().writePrivateGenerationGroupDurable(chunks);
        });
        batch.synchronousCascadesDrained().whenComplete((n,error)->getServer().getScheduler().scheduleTask(this,()->{
            try{
                must(error==null&&batch.hasStarted()&&!batch.hasFailed(),"owned scope before perturbation");
                Entity created=owner(304,304).getEntities().values().stream().filter(e->e instanceof EntityFallingBlock&&!e.isClosed()&&e!=actor).findFirst().orElseThrow();
                must(created.x==304.5&&created.z==304.5,"exact scoped actor");
                created.setMotion(new Vector3(.1,created.getMotion().y,0));
                int last=created.lastUpdate;double x=created.x,y=created.y,z=created.z;
                getServer().getScheduler().scheduleDelayedTask(this,()->{
                    try{
                        must(batch.hasFailed()&&created.lastUpdate==last&&created.x==x&&created.y==y&&created.z==z,"invalid actor must not tick; owner must fail");
                        must(chunks.stream().allMatch(Chunk::hasPersistentGenerationPublicationHold),"native held group released unexpectedly");
                        getLogger().info("HELD_ACTOR_INVALID horizontal-motion perturbation refused, owner failed, durable RUNNING remains");
                    }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
                },3);
            }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
        }));
    }
    private void observe(int n){
        try{
            if(red){
                must(actor.lastUpdate>tick0&&actor.y<y0&&furnace.getBurnTime()<burn0,"old global native actor ticks did not leak");
                getLogger().info("HELD_ACTOR_RED ordinary native falling actor moved and furnace burned before RUNNING");return;
            }
            must(actor.lastUpdate==tick0&&actor.y==y0&&furnace.getBurnTime()==burn0,"ordinary native actor tick leaked");
            must(level.updateEntities.get(actor.runtimeId())==actor&&level.getPendingBlockEntityUpdateCount()>0,"ordinary pending actor lost");
            if(n<3){getServer().getScheduler().scheduleDelayedTask(this,()->observe(n+1),1);return;}
            if(invalid){startInvalidActor();return;}
            for(Chunk c:chunks){c.getExtraData().putString("pnx:test-private-actor-phase","SETTLED");c.setChanged();}
            ((LevelDBProvider)chunks.getFirst().getProvider()).getStorage().writePrivateGenerationGroupDurableAndReleaseHold(chunks,HOLD);
            for(Chunk c:chunks){must(c.confirmGenerationPublication(),"release");c.setAvailable(true);}
            getServer().getScheduler().scheduleDelayedTask(this,()->{
                try{
                    must(actor.lastUpdate>tick0&&actor.y<y0&&furnace.getBurnTime()<burn0,"deferred ordinary native actors did not resume");
                    getLogger().info("HELD_ACTOR_GREEN ordinary native falling actor and furnace deferred, resumed after durable release");
                }catch(Throwable e){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",e);}
            },3);
        }catch(Throwable e){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",e);}
    }
}
