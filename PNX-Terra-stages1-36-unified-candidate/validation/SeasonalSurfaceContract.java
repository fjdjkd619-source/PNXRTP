package org.powernukkitx.level.format;

import java.io.ByteArrayInputStream;
import java.lang.reflect.Proxy;
import java.util.Arrays;
import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.leveldb.LevelDBChunkSerializer;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.nbt.tag.CompoundTag;

/** Run with the patched Core classes ahead of the pinned server jar. */
public final class SeasonalSurfaceContract {
    public static void main(String[] args) throws Exception {
        LevelProvider provider = (LevelProvider) Proxy.newProxyInstance(LevelProvider.class.getClassLoader(),
                new Class<?>[]{LevelProvider.class}, (proxy, method, params) -> switch (method.getName()) {
                    case "getDimensionData" -> DimensionEnum.OVERWORLD.getDimensionData();
                    case "getLevel" -> null;
                    case "getCurrentTick" -> 0L;
                    default -> throw new UnsupportedOperationException(method.getName());
                });
        Chunk chunk = Chunk.builder().levelProvider(provider).build();
        int[] columns = new int[256];
        columns[255] = (143 << 3) | 3;
        chunk.getExtraData().putIntArray(Chunk.SURFACE_KEY, columns).putInt("other", 19);
        var water = org.powernukkitx.block.BlockWater.PROPERTIES.getDefaultState();
        var ice = org.powernukkitx.block.BlockIce.PROPERTIES.getDefaultState();
        chunk.setBlockState(0, 63, 0, water, 0);
        if (!chunk.compareAndSetGenerationState(chunk.getGenerationState(), ChunkGenerationState.COMPLETE))
            throw new AssertionError("generation state");
        int frozen = (127 << 3) | 5;
        if (!chunk.changeSurface(0, 63, 0, water, ice, 0, frozen)
                || chunk.changeSurface(0, 63, 0, ice, water, 0, 0))
            throw new AssertionError("freeze or stale owner");
        chunk.setBlockState(3, 64, 5, ice, 0);
        if (chunk.changeSurface(3, 64, 5, ice, water, -1, 0))
            throw new AssertionError("player ice overwritten");
        int[] expected = columns.clone();
        expected[0] = (127 << 3) | 5;
        expected[83] = -1;
        byte[] bytes = LevelDBChunkSerializer.INSTANCE.writeBigEndian(chunk.getExtraData());
        try (var reader = NbtUtils.createReader(new ByteArrayInputStream(bytes))) {
            var restored = CompoundTag.fromNetwork((NbtMap) reader.readTag());
            chunk.setExtraData(restored);
            if (!Arrays.equals(expected, restored.getIntArray(Chunk.SURFACE_KEY)) || restored.getInt("other") != 19)
                throw new AssertionError("seasonal chunk metadata");
            if (!chunk.changeSurface(0, 63, 0, ice, water, frozen, 0)
                    || chunk.getBlockState(0, 63, 0) != water || restored.getIntArray(Chunk.SURFACE_KEY)[0] != 0)
                throw new AssertionError("thaw after metadata reload");
        }
    }
}
