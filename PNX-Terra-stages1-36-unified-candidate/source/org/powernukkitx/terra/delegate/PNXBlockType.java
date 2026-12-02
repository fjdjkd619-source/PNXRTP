package org.powernukkitx.terra.delegate;

import org.powernukkitx.block.BlockID;
import org.powernukkitx.terra.PNXAdapter;
import com.dfsek.terra.api.block.BlockType;
import com.dfsek.terra.api.block.state.BlockState;

import java.util.Objects;

/** Terra block-type view backed by a registered PNX default block state. */
public record PNXBlockType(org.powernukkitx.block.BlockState innerBlockState) implements BlockType {
    public PNXBlockType {
        Objects.requireNonNull(innerBlockState, "innerBlockState");
    }

    @Override
    public BlockState getDefaultState() {
        return PNXAdapter.adapt(innerBlockState);
    }

    @Override
    public boolean isSolid() {
        return innerBlockState.toBlock().isSolid();
    }

    @Override
    public boolean isWater() {
        String id = innerBlockState.toBlock().getId();
        return BlockID.WATER.equals(id) || BlockID.FLOWING_WATER.equals(id);
    }

    @Override
    public org.powernukkitx.block.BlockState getHandle() {
        return innerBlockState;
    }
}
