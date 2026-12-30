package org.powernukkitx.terra;

import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.scheduler.TaskHandler;
import org.powernukkitx.terra.crosschunk.runtime.TerraCrossChunkRuntime;

import java.io.IOException;
import java.io.UncheckedIOException;

/** STARTUP plugin entry point; registers Terra before PNX loads configured worlds. */
public final class TerraPlugin extends PluginBase {
    private static volatile TerraPlugin instance;
    private TaskHandler seasonalClimateTask;

    public static TerraPlugin getInstance() {
        return instance;
    }

    @Override
    public void onLoad() {
        instance = this;
    }

    @Override
    public void onEnable() {
        PNXPlatform.getInstance();
        seasonalClimateTask = getServer().getScheduler().scheduleRepeatingTask(
                this, new SeasonalClimateController(), 100);
        getLogger().info("[PNX-Terra] Terra platform initialized; generator key 'terra' is registered");
    }

    @Override
    public void onDisable() {
        try {
            // Run closeAll even if seasonal cleanup fails; try-with-resources preserves
            // both causes if cleanup and drain/close fail. Never log success prematurely.
            try (java.io.Closeable drain = TerraCrossChunkRuntime::closeAll) {
                if (seasonalClimateTask != null) {
                    seasonalClimateTask.cancel();
                    seasonalClimateTask = null;
                }
                SeasonalClimateController.resetOnlinePlayers();
            }
            getLogger().info("[PNX-Terra] Structure placement total count="
                    + org.powernukkitx.terra.delegate.PNXServerWorld.committedPlacementCount());
        } catch (IOException failure) {
            throw new UncheckedIOException("Failed to close Terra cross-chunk journals", failure);
        } finally {
            instance = null;
        }
    }
}
