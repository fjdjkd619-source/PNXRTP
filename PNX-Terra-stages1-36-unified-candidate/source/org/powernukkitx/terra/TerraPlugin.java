package org.powernukkitx.terra;

import org.powernukkitx.plugin.PluginBase;

/** STARTUP plugin entry point; registers Terra before PNX loads configured worlds. */
public final class TerraPlugin extends PluginBase {
    private static volatile TerraPlugin instance;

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
        getLogger().info("[PNX-Terra] Terra platform initialized; generator key 'terra' is registered");
    }
}
