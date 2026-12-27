package org.powernukkitx.terra.delegate;

import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.terra.PNXAdapter;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.world.ServerWorld;
import com.dfsek.terra.api.world.chunk.Chunk;
import org.jetbrains.annotations.NotNull;

public record PNXChunkDelegate(ServerWorld world, IChunk chunk) implements Chunk {
    // Terra ChunkAccess takes local horizontal coordinates, but PNXServerWorld's
    // transaction interface takes absolute block coordinates. Do not mask invalid inputs.
    private static long absolute(int c, int local) { return ((long) c << 4) + local; }
    private boolean inside(int x, int y, int z, long wx, long wz) {
        // The PNX dimension provider exposes the last physical Y (319 in Overworld).
        return x >= 0 && x < 16 && z >= 0 && z < 16
                && wx >= Integer.MIN_VALUE && wx <= Integer.MAX_VALUE
                && wz >= Integer.MIN_VALUE && wz <= Integer.MAX_VALUE
                && y >= world.getMinHeight() && y <= world.getMaxHeight();
    }

    @Override
    public void setBlock(int x, int y, int z, BlockState blockState, boolean physics) {
        // Never mutate IChunk directly: doing so bypasses the placement guard, WAL,
        // cross-chunk projection and durable finalization path.
        long wx = absolute(getX(), x), wz = absolute(getZ(), z);
        if (inside(x, y, z, wx, wz)) world.setBlockState((int) wx, y, (int) wz, blockState, physics);
    }

    @Override
    public void setBlock(int x, int y, int z, @NotNull BlockState blockState) {
        setBlock(x, y, z, blockState, false);
    }

    @Override
    public @NotNull BlockState getBlock(int x, int y, int z) {
        // Read through the world adapter so placement-local staged writes are visible and
        // the runtime guard accounts for the read instead of consulting stale chunk storage.
        long wx = absolute(getX(), x), wz = absolute(getZ(), z);
        return inside(x, y, z, wx, wz)
                ? world.getBlockState((int) wx, y, (int) wz) : PNXAdapter.adapt(BlockAir.STATE);
    }

    @Override public int getX() { return chunk.getX(); }
    @Override public int getZ() { return chunk.getZ(); }
    @Override public ServerWorld getWorld() { return world; }
    @Override public Object getHandle() { return chunk; }
}
