package org.powernukkitx.terra.delegate;

import com.dfsek.terra.api.world.biome.PlatformBiome;

/** A Terra platform biome whose handle is a verified PNX biome registry ID. */
public record PNXBiomeDelegate(int innerBiome) implements PlatformBiome {
    @Override
    public Integer getHandle() {
        return innerBiome;
    }
}
