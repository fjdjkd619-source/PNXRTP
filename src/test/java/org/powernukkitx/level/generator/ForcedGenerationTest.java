package org.powernukkitx.level.generator;

import org.apache.commons.io.FileUtils;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.powernukkitx.ServerMockFixture;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.LevelConfig;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;

import java.io.File;
import java.util.HashMap;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ForcedGenerationTest {
    private static final int CHUNK_X = 1000;
    private static final int CHUNK_Z = -1000;
    private static final int SEARCH_RADIUS = 8;

    private Level level;
    private File dir;

    @BeforeAll
    static void boot() {
        ServerMockFixture.boot();
    }

    @AfterEach
    void tearDown() {
        if (this.level != null) {
            try {
                this.level.close();
            } catch (Throwable ignored) {
            }
        }
        if (this.dir != null) {
            FileUtils.deleteQuietly(this.dir);
        }
    }

    @Test
    void forcedRequestDrivesOnlyTheChunksItDependsOn() throws Exception {
        final String name = "forced_generation_" + ProcessHandle.current().pid() + "_" + System.nanoTime();
        this.dir = new File("src/test/resources/" + name);
        FileUtils.copyDirectory(new File("src/test/resources/level"), this.dir);
        this.level = new Level(ServerMockFixture.server, name, this.dir.getPath(), 0, LevelDBProvider.class,
                new LevelConfig.GeneratorConfig("flat", 12345L, false, LevelConfig.AntiXrayMode.LOW, true,
                        DimensionEnum.OVERWORLD.getDimensionData(), new HashMap<>()));
        this.level.initLevel();

        final Level level = this.level;
        CompletableFuture.runAsync(() -> level.syncGenerateChunkFully(CHUNK_X, CHUNK_Z), task -> new Thread(task).start())
                .get(60, TimeUnit.SECONDS);

        final IChunk generated = level.getPhysicalChunkIfLoaded(CHUNK_X, CHUNK_Z);
        assertEquals(ChunkGenerationState.COMPLETE, generated.getGenerationState());

        final long hash = Level.chunkHash(CHUNK_X, CHUNK_Z);
        final int missingX = CHUNK_X + 1000;
        final int missingZ = CHUNK_Z + 1000;
        final long missingHash = Level.chunkHash(missingX, missingZ);

        assertFalse(level.isChunkViewRetained(hash));
        assertNull(level.getPhysicalChunkIfLoaded(missingX, missingZ));

        try (Level.ChunkPrewarmView first = level.beginChunkPrewarm()) {
            assertFalse(first.retainLoadedChunk(missingX, missingZ));
            assertNull(level.getPhysicalChunkIfLoaded(missingX, missingZ));
            assertFalse(level.isChunkViewRetained(missingHash));

            assertTrue(first.retainLoadedChunk(CHUNK_X, CHUNK_Z));
            assertTrue(first.isReady(CHUNK_X, CHUNK_Z));
            assertTrue(first.retainLoadedChunk(CHUNK_X, CHUNK_Z));
            assertFalse(level.unloadChunk(CHUNK_X, CHUNK_Z, true, false));

            try (Level.ChunkPrewarmView second = level.beginChunkPrewarm()) {
                assertTrue(second.retainLoadedChunk(CHUNK_X, CHUNK_Z));
                first.close();

                assertTrue(level.isChunkViewRetained(hash));
                assertTrue(second.isReady(CHUNK_X, CHUNK_Z));
                assertFalse(level.unloadChunk(CHUNK_X, CHUNK_Z, true, false));
            }

            assertFalse(level.isChunkViewRetained(hash));
        }

        final long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(30);
        while (heldAround(level) != 0 && System.nanoTime() < deadline) {
            Thread.sleep(10);
        }
        assertEquals(0, heldAround(level), "chunks around the request are still held");

        int loaded = 0;
        for (int dx = -SEARCH_RADIUS; dx <= SEARCH_RADIUS; dx++) {
            for (int dz = -SEARCH_RADIUS; dz <= SEARCH_RADIUS; dz++) {
                if (level.getPhysicalChunkIfLoaded(CHUNK_X + dx, CHUNK_Z + dz) != null) {
                    loaded++;
                }
            }
        }
        assertTrue(loaded >= 9 && loaded < 13 * 13, "loaded " + loaded + " chunks for one request");
    }

    @Test
    void intermediateRequestDrivesOnlyDependenciesNeededToReachItsState() throws Exception {
        final String name = "intermediate_generation_" + ProcessHandle.current().pid() + "_" + System.nanoTime();
        this.dir = new File("src/test/resources/" + name);
        FileUtils.copyDirectory(new File("src/test/resources/level"), this.dir);
        this.level = new Level(ServerMockFixture.server, name, this.dir.getPath(), 0, LevelDBProvider.class,
                new LevelConfig.GeneratorConfig("flat", 12345L, false, LevelConfig.AntiXrayMode.LOW, true,
                        DimensionEnum.OVERWORLD.getDimensionData(), new HashMap<>()));
        this.level.initLevel();

        final Level level = this.level;
        CompletableFuture<CompletableFuture<IChunk>> workerRequest = CompletableFuture.supplyAsync(
                        () -> level.requestChunkGenerationToState(CHUNK_X, CHUNK_Z, ChunkGenerationState.NEEDS_POPULATION),
                        ServerMockFixture.server.getComputeThreadPool());
        CompletableFuture<IChunk> population = workerRequest.get(60, TimeUnit.SECONDS);
        assertTrue(level.getChunkGenerationDiagnostic(CHUNK_X, CHUNK_Z).driveScheduled(),
                "generation worker did not hand its demand to the Level scheduler");
        final long populationDeadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(60);
        int tick = level.getTick();
        while (!population.isDone() && System.nanoTime() < populationDeadline) {
            level.getScheduler().mainThreadHeartbeat(tick++);
            Thread.sleep(50);
        }
        assertTrue(population.isDone(), "intermediate worker demand did not complete: "
                + level.getChunkGenerationDiagnostic(CHUNK_X, CHUNK_Z));
        IChunk populated = population.join();

        assertEquals(ChunkGenerationState.NEEDS_POPULATION, populated.getGenerationState());
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                IChunk dependency = level.getPhysicalChunkIfLoaded(CHUNK_X + dx, CHUNK_Z + dz);
                assertTrue(dependency != null, "missing dependency chunk at " + dx + "," + dz);
                assertTrue(dependency.getGenerationState().getNativeId()
                                >= ChunkGenerationState.NEEDS_STRUCTURE_PP.getNativeId(),
                        "dependency was not generated at " + dx + "," + dz);
            }
        }

        final long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(30);
        while (heldAround(level) != 0 && System.nanoTime() < deadline) {
            Thread.sleep(10);
        }
        assertEquals(0, heldAround(level), "intermediate demand retained chunks after reaching its target");
    }

    @Test
    void fullDemandUpgradeIsVisibleWhileIntermediatePopulationContinues() throws Exception {
        final String name = "upgraded_generation_" + ProcessHandle.current().pid() + "_" + System.nanoTime();
        this.dir = new File("src/test/resources/" + name);
        FileUtils.copyDirectory(new File("src/test/resources/level"), this.dir);
        this.level = new Level(ServerMockFixture.server, name, this.dir.getPath(), 0, LevelDBProvider.class,
                new LevelConfig.GeneratorConfig("flat", 12345L, false, LevelConfig.AntiXrayMode.LOW, true,
                        DimensionEnum.OVERWORLD.getDimensionData(), new HashMap<>()));
        this.level.initLevel();

        final Level level = this.level;
        CompletableFuture<CompletableFuture<IChunk>> workerRequest = CompletableFuture.supplyAsync(() -> {
                    CompletableFuture<IChunk> intermediate = level.requestChunkGenerationToState(
                            CHUNK_X, CHUNK_Z, ChunkGenerationState.NEEDS_POPULATION);
                    assertFalse(level.hasCompleteChunkGenerationDemand(CHUNK_X, CHUNK_Z));
                    assertEquals(ChunkGenerationState.NEEDS_POPULATION,
                            level.getChunkGenerationDiagnostic(CHUNK_X, CHUNK_Z).demandTarget());
                    level.generateChunk(CHUNK_X, CHUNK_Z, true);
                    assertTrue(level.hasCompleteChunkGenerationDemand(CHUNK_X, CHUNK_Z));
                    assertEquals(ChunkGenerationState.COMPLETE,
                            level.getChunkGenerationDiagnostic(CHUNK_X, CHUNK_Z).demandTarget());
                    return intermediate;
                }, ServerMockFixture.server.getComputeThreadPool());
        CompletableFuture<IChunk> population = workerRequest.get(60, TimeUnit.SECONDS);

        CompletableFuture<Void> complete = CompletableFuture.runAsync(
                () -> level.syncGenerateChunkFully(CHUNK_X, CHUNK_Z), task -> new Thread(task).start());
        final long populationDeadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(60);
        int tick = level.getTick();
        while ((!population.isDone() || !complete.isDone()) && System.nanoTime() < populationDeadline) {
            level.getScheduler().mainThreadHeartbeat(tick++);
            Thread.sleep(50);
        }
        assertTrue(population.isDone(), "upgraded intermediate worker demand did not complete");
        IChunk populated = population.join();
        complete.get(1, TimeUnit.SECONDS);
        assertTrue(populated.getGenerationState().getNativeId()
                >= ChunkGenerationState.NEEDS_POPULATION.getNativeId());
        assertEquals(ChunkGenerationState.COMPLETE,
                level.getPhysicalChunkIfLoaded(CHUNK_X, CHUNK_Z).getGenerationState());
    }

    private static int heldAround(Level level) {
        int held = 0;
        for (int dx = -SEARCH_RADIUS; dx <= SEARCH_RADIUS; dx++) {
            for (int dz = -SEARCH_RADIUS; dz <= SEARCH_RADIUS; dz++) {
                if (level.isChunkInUse(Level.chunkHash(CHUNK_X + dx, CHUNK_Z + dz))) {
                    held++;
                }
            }
        }
        return held;
    }
}
