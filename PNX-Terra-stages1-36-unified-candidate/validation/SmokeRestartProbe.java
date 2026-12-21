package org.powernukkitx.terra.validation;

import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;

import java.util.concurrent.CompletableFuture;

/** Test plugin for an isolated copy of an already verified smoke world. No production registration. */
public final class SmokeRestartProbe extends PluginBase {
    @Override
    public void onEnable() {
        getServer().getScheduler().scheduleDelayedTask(this, () -> {
            var level = getServer().getDefaultLevel();
            int x = Integer.getInteger("pnx.terra.smoke.target-chunk-x", 0);
            int z = Integer.getInteger("pnx.terra.smoke.target-chunk-z", 0);
            CompletableFuture<?>[] reads = new CompletableFuture<?>[5];
            for (int i = 0; i < reads.length; i++) {
                int cx = x + (i == 1 ? -1 : i == 2 ? 1 : 0);
                int cz = z + (i == 3 ? -1 : i == 4 ? 1 : 0);
                reads[i] = level.requestChunkGenerationToState(cx, cz, ChunkGenerationState.COMPLETE).thenAccept(chunk -> {
                    if (chunk != level.getChunkIfLoaded(cx, cz) || !chunk.isInitiated()
                            || chunk.getGenerationState() != ChunkGenerationState.COMPLETE) {
                        throw new IllegalStateException("Invalid or replaced resumed target " + cx + "," + cz);
                    }
                    String digest = chunk.getExtraData().getString("pnxterra:projection-v1");
                    if (!digest.matches("[0-9a-f]{64}")) throw new IllegalStateException("Missing projection receipt");
                    getLogger().info("RESUMED " + cx + "," + cz + " " + digest);
                });
            }
            CompletableFuture.allOf(reads).whenComplete((ignored, failure) -> {
                if (failure != null) getLogger().error("RESTART FAILED", failure);
                else getLogger().info("RESTART COMPLETE 5/5");
            });
        }, 1);
    }
}
