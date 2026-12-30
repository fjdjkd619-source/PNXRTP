package org.powernukkitx.terra.validation;

import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;
import java.util.concurrent.CompletableFuture;

/** Isolated durable-publication regression, checking actual availability rather than raw COMPLETE. */
public final class SmokePublicationProbe extends PluginBase {
    @Override public void onEnable() {
        getServer().getScheduler().scheduleDelayedTask(this, () -> {
            var level=getServer().getDefaultLevel();
            CompletableFuture<?>[] reads=new CompletableFuture<?>[5];
            for(int i=0;i<5;i++){
                int x=i==1?-1:i==2?1:0,z=i==3?-1:i==4?1:0;
                reads[i]=level.requestChunkGenerationToState(x,z,ChunkGenerationState.COMPLETE).thenAccept(chunk->{
                    if(!(chunk instanceof Chunk actual)||chunk!=level.getChunkIfLoaded(x,z)
                            ||!chunk.isInitiated()||!actual.isAvailable()||actual.isGenerationPublicationPending()
                            ||chunk.getGenerationState()!=ChunkGenerationState.COMPLETE)
                        throw new IllegalStateException("Public readiness not established "+x+","+z);
                    String digest=chunk.getExtraData().getString("pnxterra:projection-v1");
                    if(!digest.matches("[0-9a-f]{64}"))throw new IllegalStateException("Missing projection receipt");
                    getLogger().info("PUBLICATION_READY "+x+","+z+" "+digest);
                });
            }
            CompletableFuture.allOf(reads).whenComplete((ok,failure)->{
                if(failure!=null)getLogger().error("PUBLICATION FAILED",failure);
                else getLogger().info("PUBLICATION COMPLETE 5/5");
            });
        },1);
    }
}
