package org.powernukkitx.terra;

import org.powernukkitx.block.BlockState;
import org.powernukkitx.terra.delegate.PNXBlockStateDelegate;

/**
 * Explicit conversion entry points for PNX values with implemented Terra delegates.
 *
 * Item and biome conversion are intentionally not exposed here until their delegates
 * have real registry-backed implementations; returning placeholder wrappers would
 * silently misrepresent unsupported conversions.
 */
public final class PNXAdapter {
    private PNXAdapter() {
    }

    public static PNXBlockStateDelegate adapt(BlockState blockState) {
        return new PNXBlockStateDelegate(blockState);
    }
}
