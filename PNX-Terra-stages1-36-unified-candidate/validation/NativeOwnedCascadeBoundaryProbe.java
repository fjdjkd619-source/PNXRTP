package org.powernukkitx.terra.validation;

import org.powernukkitx.block.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.OwnedNormalUpdateBatch;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** A direct subject fits exact owners; its native gravity cascade would
 * cross the east boundary. Reject descendant admission, never mark settled. */
public final class NativeOwnedCascadeBoundaryProbe extends PluginBase {
    static final List<GenerationPublicationHold.Owner> OWNERS=List.of(new GenerationPublicationHold.Owner(18,18),new GenerationPublicationHold.Owner(18,19));
    static final GenerationPublicationHold HOLD=GenerationPublicationHold.create("e".repeat(64),OWNERS);
    private Level level;private Level.ChunkPrewarmView retain;private OwnedNormalUpdateBatch batch;
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    @Override public void onDisable(){if(batch!=null)batch.close();if(retain!=null)retain.close();}
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
        try{
            must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n")&&getServer().getOnlinePlayers().isEmpty(),"isolated marker");
            level=getServer().getDefaultLevel();
            var futures=OWNERS.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
            CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                try{if(error!=null)throw new IllegalStateException("normal fixture generation",error);start(futures.stream().map(i->(Chunk)i.join()).toList());}
                catch(Throwable fail){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",fail);}
            }));
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    },20);}
    private void start(List<Chunk> chunks)throws Exception{
        retain=level.beginChunkPrewarm();
        Map<Long,IChunk> owned=new HashMap<>();
        for(Chunk c:chunks){
            must(retain.retainLoadedChunk(c.getX(),c.getZ())&&c.isInitiated()&&c.isGenerationComplete(),"native retained owners");
            must(c.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION)&&c.beginGenerationPublication(),"test-only private owner");
            c.armGenerationPublicationHold(HOLD);c.getExtraData().putString("pnx:test-private-cascade-phase","PENDING");
            owned.put(Level.chunkHash(c.getX(),c.getZ()),c);
        }
        Chunk source=chunks.getFirst();
        source.setBlockState(15,194,14,BlockAir.STATE,0);source.setBlockState(15,195,14,BlockGravel.PROPERTIES.getDefaultState(),0);
        var storage=((LevelDBProvider)source.getProvider()).getStorage();storage.writePrivateGenerationGroupDurable(chunks);
        IChunk foreignBefore=level.getPhysicalChunkIfLoaded(19,18);
        batch=level.enqueueOwnedNormalUpdates(List.of(new OwnedNormalUpdateBatch.Root(302,195,302)),owned,()->{
            for(var c:chunks){c.getExtraData().putString("pnx:test-private-cascade-phase","RUNNING");c.setChanged();}
            storage.writePrivateGenerationGroupDurable(chunks);
        });
        batch.synchronousCascadesDrained().whenComplete((n,error)->getServer().getScheduler().scheduleTask(this,()->{
            try{
                must(error!=null&&error.toString().contains("escaped exact retained owners"),"expected causal boundary failure "+error);
                must(batch.hasStarted()&&batch.drained().isCompletedExceptionally(),"native scope error not retained");
                for(var c:chunks)must(c.hasPersistentGenerationPublicationHold()&&c.isGenerationPublicationPending()&&!c.isAvailable(),"failed batch published");
                must(level.getPhysicalChunkIfLoaded(19,18)==foreignBefore,"causal admission forced a foreign chunk load");
                getLogger().info("OWNED_CAUSAL_BOUNDARY_REFUSED no foreign owner admitted, durable RUNNING remains, no publication");
            }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
        }));
    }
}
