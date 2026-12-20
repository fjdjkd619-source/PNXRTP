package org.powernukkitx.level.format;

import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockSnowLayer;
import org.powernukkitx.block.property.CommonBlockProperties;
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
        chunk.setBlockState(2, 64, 0, org.powernukkitx.block.BlockGrassBlock.PROPERTIES.getDefaultState(), 0);
        var leaves = org.powernukkitx.block.BlockOakLeaves.PROPERTIES.getDefaultState();
        chunk.setBlockState(4, 69, 0, leaves, 0);
        if (chunk.getBlockState(4, 69, 0) != leaves || leaves.getPropertyValue(CommonBlockProperties.PERSISTENT_BIT))
            throw new AssertionError("natural oak crown");
        if (!chunk.compareAndSetGenerationState(chunk.getGenerationState(), ChunkGenerationState.COMPLETE))
            throw new AssertionError("generation state");
        int frozen = (127 << 3) | 5;
        if (!chunk.changeSurface(0, 63, 0, water, ice, 0, frozen)
                || chunk.changeSurface(0, 63, 0, ice, water, 0, 0))
            throw new AssertionError("freeze or stale owner");
        chunk.setBlockState(3, 64, 5, ice, 0);
        if (chunk.changeSurface(3, 64, 5, ice, water, -1, 0))
            throw new AssertionError("player ice overwritten");
        var snow = BlockSnowLayer.PROPERTIES.getDefaultState();
        var two = snow.setPropertyValue(BlockSnowLayer.PROPERTIES, CommonBlockProperties.HEIGHT, 1);
        int mark = (128 << 3) | 2;
        if (!chunk.changeSurface(1, 64, 0, BlockAir.STATE, two, 0, mark))
            throw new AssertionError("storm snow");
        var turf = org.powernukkitx.block.BlockGrassBlock.PROPERTIES.getDefaultState();
        var dry = org.powernukkitx.block.BlockCoarseDirt.PROPERTIES.getDefaultState();
        var shoot = org.powernukkitx.block.BlockShortGrass.PROPERTIES.getDefaultState();
        int soilMark = (128 << 3) | 6;
        if (!chunk.changeSurface(2, 64, 0, turf, dry, 0, soilMark)
                || !chunk.changeSurface(3, 64, 0, BlockAir.STATE, shoot, 0, soilMark + 1))
            throw new AssertionError("meadow ownership");
        var litter = org.powernukkitx.block.BlockLeafLitter.PROPERTIES.getDefaultState();
        int autumn = 0x10000 | (128 << 3);
        if (!chunk.changeSurface(4, 64, 0, BlockAir.STATE, litter, 0, autumn))
            throw new AssertionError("leaf litter");
        int[] expected = columns.clone();
        expected[4] = autumn;
        expected[2] = soilMark;
        expected[3] = soilMark + 1;
        expected[1] = mark;
        expected[0] = (127 << 3) | 5;
        expected[83] = -1;
        byte[] bytes = LevelDBChunkSerializer.INSTANCE.writeBigEndian(chunk.getExtraData());
        try (var reader = NbtUtils.createReader(new ByteArrayInputStream(bytes))) {
            var restored = CompoundTag.fromNetwork((NbtMap) reader.readTag());
            chunk.setExtraData(restored);
            if (!Arrays.equals(expected, restored.getIntArray(Chunk.SURFACE_KEY)) || restored.getInt("other") != 19)
                throw new AssertionError("seasonal chunk metadata");
            if (!chunk.changeSurface(4, 64, 0, litter, BlockAir.STATE, autumn, 0))
                throw new AssertionError("leaf litter after reload");
            if (!chunk.changeSurface(2, 64, 0, dry, turf, soilMark, 0)
                    || !chunk.changeSurface(3, 64, 0, shoot, BlockAir.STATE, soilMark + 1, 0))
                throw new AssertionError("meadow restore");
            if (!chunk.changeSurface(1, 64, 0, two, snow, mark, mark - 1))
                throw new AssertionError("snow melt after reload");
            chunk.setBlockState(1, 64, 0, BlockAir.STATE, 0);
            chunk.setBlockState(1, 64, 0, snow, 0);
            if (chunk.changeSurface(1, 64, 0, snow, BlockAir.STATE, mark - 1, 0)
                    || restored.getIntArray(Chunk.SURFACE_KEY)[1] != -1)
                throw new AssertionError("replaced snow still owned");
            if (!chunk.changeSurface(0, 63, 0, ice, water, frozen, 0)
                    || chunk.getBlockState(0, 63, 0) != water || restored.getIntArray(Chunk.SURFACE_KEY)[0] != 0)
                throw new AssertionError("thaw after metadata reload");
        }
    }
}
