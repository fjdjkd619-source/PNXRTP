package org.powernukkitx.terra;

import org.powernukkitx.block.BlockState;
import org.powernukkitx.item.Item;
import org.powernukkitx.terra.delegate.PNXBiomeDelegate;
import org.powernukkitx.terra.delegate.PNXBlockStateDelegate;
import org.powernukkitx.terra.delegate.PNXItemDelegate;

/** Explicit conversion entry points for registry-backed PNX values with Terra delegates. */
public final class PNXAdapter {
    private PNXAdapter() {
    }

    public static PNXBlockStateDelegate adapt(BlockState blockState) {
        return new PNXBlockStateDelegate(blockState);
    }

    public static PNXItemDelegate adapt(Item item) {
        return new PNXItemDelegate(item);
    }

    public static PNXBiomeDelegate adapt(int biomeId) {
        if (biomeId < 0) throw new IllegalArgumentException("PNX biome ID must be non-negative");
        return new PNXBiomeDelegate(biomeId);
    }
}
