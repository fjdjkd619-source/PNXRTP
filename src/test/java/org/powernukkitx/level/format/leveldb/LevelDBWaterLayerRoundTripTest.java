package org.powernukkitx.level.format.leveldb;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.api.extension.ExtendWith;
import org.powernukkitx.GameMockExtension;
import org.powernukkitx.Server;
import org.powernukkitx.block.BlockOakLeaves;
import org.powernukkitx.block.BlockWater;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.LevelConfig;
import org.powernukkitx.level.generator.ChunkGenerationState;

import java.nio.file.Path;
import java.util.HashMap;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@ExtendWith(GameMockExtension.class)
class LevelDBWaterLayerRoundTripTest {
    @TempDir
    Path directory;

    @Test
    void waterInSecondBlockLayerSurvivesDurableSaveAndProviderReopen(Server server) throws Exception {
        LevelConfig.GeneratorConfig generator = new LevelConfig.GeneratorConfig("flat", 870000094L, false,
                LevelConfig.AntiXrayMode.LOW, true, DimensionEnum.OVERWORLD.getDimensionData(), new HashMap<>());
        LevelDBProvider.generate(directory.toString(), "water-layer-round-trip", generator);

        Level level = openLevel(server, generator);
        try {
            CompletableFuture.runAsync(() -> level.syncGenerateChunkFully(0, 0), task -> new Thread(task).start())
                    .get(60, TimeUnit.SECONDS);
            IChunk chunk = level.getChunk(0, 0, true);
            assertNotNull(chunk);
            assertEquals(ChunkGenerationState.COMPLETE, chunk.getGenerationState());

            int x = 2;
            int y = 100;
            int z = 3;
            var leaves = BlockOakLeaves.PROPERTIES.getDefaultState();
            var water = BlockWater.PROPERTIES.getDefaultState();
            chunk.setBlockState(x, y, z, leaves, 0);
            chunk.setBlockState(x, y, z, water, 1);
            ((LevelDBProvider) level.getProvider()).storage.writeChunkDurable(chunk);
        } finally {
            level.close();
        }

        Level reopened = openLevel(server, generator);
        try {
            IChunk chunk = reopened.getProvider().getChunk(0, 0);
            assertNotNull(chunk);
            assertEquals(BlockOakLeaves.PROPERTIES.getDefaultState(), chunk.getBlockState(2, 100, 3, 0));
            assertEquals(BlockWater.PROPERTIES.getDefaultState(), chunk.getBlockState(2, 100, 3, 1));
        } finally {
            reopened.close();
        }
    }

    private Level openLevel(Server server, LevelConfig.GeneratorConfig generator) throws Exception {
        Level level = new Level(server, "water-layer-round-trip", directory.toString(), 0,
                LevelDBProvider.class, generator);
        level.initLevel();
        return level;
    }
}
