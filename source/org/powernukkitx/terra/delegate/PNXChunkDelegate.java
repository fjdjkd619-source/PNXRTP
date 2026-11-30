package org.powernukkitx.terra.delegate;

import org.powernukkitx.level.format.IChunk;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.world.ServerWorld;
import com.dfsek.terra.api.world.chunk.Chunk;
import org.jetbrains.annotations.NotNull;

public record PNXChunkDelegate(ServerWorld world, IChunk chunk) implements Chunk {
    @Override
    public void setBlock(int x, int y, int z, BlockState blockState, boolean physics) {
        // Never mutate IChunk directly: doing so bypasses the placement guard, WAL,
        // cross-chunk projection and durable finalization path.
        world.setBlockState(x, y, z, blockState, physics);
    }

    @Override
    public void setBlock(int x, int y, int z, @NotNull BlockState blockState) {
        world.setBlockState(x, y, z, blockState, false);
    }

    @Override
    public @NotNull BlockState getBlock(int x, int y, int z) {
        // Read through the world adapter so placement-local staged writes are visible and
        // the runtime guard accounts for the read instead of consulting stale chunk storage.
        return world.getBlockState(x, y, z);
    }

    @Override public int getX() { return chunk.getX(); }
    @Override public int getZ() { return chunk.getZ(); }
    @Override public ServerWorld getWorld() { return world; }
    @Override public Object getHandle() { return chunk; }
}
