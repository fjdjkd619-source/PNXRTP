package org.powernukkitx.terra;

import it.unimi.dsi.fastutil.objects.ObjectArraySet;
import org.powernukkitx.block.BlockID;
import org.powernukkitx.level.DimensionData;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerateContext;
import org.powernukkitx.level.generator.ChunkGenerationDependency;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.generator.ChunkGenerationTask;
import org.powernukkitx.level.generator.GenerateStage;
import org.powernukkitx.level.generator.BiomedGenerator;
import org.powernukkitx.level.generator.PopulatedGenerator;
import org.powernukkitx.level.generator.biome.BiomePicker;
import org.powernukkitx.level.generator.biome.result.BiomeResult;
import org.powernukkitx.level.generator.populator.generic.PopulatorRuinedPortal;
import org.powernukkitx.level.generator.populator.nether.BastionRemnantPopulator;
import org.powernukkitx.level.generator.populator.nether.NetherFortressPopulator;
import org.powernukkitx.level.generator.populator.nether.soulsand_valley.NetherFossilPopulator;
import org.powernukkitx.level.generator.populator.the_end.EndCityPopulator;
import org.powernukkitx.level.generator.stages.GeneratedStage;
import org.powernukkitx.level.generator.stages.LightPopulationStage;
import org.powernukkitx.level.generator.stages.FinishedStage;
import org.powernukkitx.level.generator.stages.PopulatorStage;
import org.powernukkitx.level.generator.stages.normal.NormalPopulatorStage;
import org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;
import org.powernukkitx.terra.crosschunk.finalize.PnxCrossChunkFinalizer;
import org.powernukkitx.terra.delegate.PNXProtoChunk;
import org.powernukkitx.terra.delegate.PNXProtoWorld;
import org.powernukkitx.terra.delegate.PNXServerWorld;
import org.powernukkitx.registry.Registries;
import com.dfsek.terra.api.config.ConfigPack;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import com.dfsek.terra.api.world.chunk.generation.ChunkGenerator;
import com.dfsek.terra.api.world.chunk.generation.util.GeneratorWrapper;
import com.dfsek.terra.api.world.info.WorldProperties;
import lombok.extern.slf4j.Slf4j;
import org.powernukkitx.utils.random.NukkitRandom;

import java.io.IOException;
import java.nio.file.Path;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

@Slf4j
public class TerraGenerator extends PopulatedGenerator implements GeneratorWrapper, BiomedGenerator {
    private final BiomeProvider biomeProvider;
    private final ConfigPack configPack;
    private final WorldProperties worldProperties;
    private final ChunkGenerator chunkGenerator;
    private final String packName;
    private final AtomicBoolean attachmentLogged = new AtomicBoolean();
    private final AtomicBoolean smokeNeighborhoodRequested = new AtomicBoolean();
    private final AtomicBoolean continentalSampleLogged = new AtomicBoolean();
    private final AtomicInteger terrainChunkCount = new AtomicInteger();
    private final AtomicInteger populatedChunkCount = new AtomicInteger();
    private final Set<Long> terrainSurfaceSampledChunks = ConcurrentHashMap.newKeySet();
    private final AtomicLong terrainSurfaceSampleChunkCount = new AtomicLong();
    private final AtomicLong terrainSurfaceLandColumns = new AtomicLong();
    private final AtomicLong terrainSurfaceOceanColumns = new AtomicLong();
    private final AtomicBoolean terrainSurfaceSampleLogged = new AtomicBoolean();
    private volatile PnxGenerationJournalRuntime journalRuntime;

    public TerraGenerator(DimensionData dimensionData, Map<String, Object> options) {
        super(dimensionData, options);
        this.packName = options.getOrDefault("pack", "overworld").toString();
        this.configPack = createConfigPack(this.packName);
        this.chunkGenerator = createGenerator(this.configPack);
        this.biomeProvider = this.configPack.getBiomeProvider();
        log.info("[PNX-Terra] ConfigPack ready: id={} generationStages={}", this.packName, this.configPack.getStages().size());
        this.worldProperties = new WorldProperties() {
            @Override public long getSeed() { return level.getSeed(); }
            @Override public int getMaxHeight() { return dimensionData.getMaxHeight(); }
            @Override public int getMinHeight() { return dimensionData.getMinHeight(); }
            @Override public Object getHandle() { return null; }
        };
    }

    /**
     * Splits Terra generation at the durable anchor-population boundary. Dependency-only
     * requests can stop after terra_populate (NEEDS_POPULATION), while player/world
     * completion continues through cross-chunk projection, lighting and durable save.
     */
    @Override
    public List<ChunkGenerationTask> getGenerationTasks() {
        GenerateStage terrainEnd = getStartPopulateStage();
        GenerateStage populationStart = terrainEnd == null ? null : terrainEnd.getNextStage();
        if (populationStart == null) {
            throw new IllegalStateException("Terra generator has no post-terrain stage");
        }

        GenerateStage finalizationStart = populationStart;
        while (finalizationStart != null && !finalizationStart.name().equals("terra_cross_chunk_apply")) {
            finalizationStart = finalizationStart.getNextStage();
        }
        if (finalizationStart == null) {
            throw new IllegalStateException("Terra generator is missing terra_cross_chunk_apply stage");
        }

        return List.of(
                new ChunkGenerationTask(
                        "Terra Terrain",
                        ChunkGenerationState.NEEDS_GENERATION,
                        ChunkGenerationState.GENERATING,
                        ChunkGenerationState.NEEDS_STRUCTURE_PP,
                        ChunkGenerationState.NEEDS_GENERATION,
                        start.name(),
                        getLastTerrainStage(),
                        ChunkGenerationDependency.NONE
                ),
                new ChunkGenerationTask(
                        "Terra Anchor Population",
                        ChunkGenerationState.NEEDS_STRUCTURE_PP,
                        ChunkGenerationState.STRUCTURE_PP,
                        ChunkGenerationState.NEEDS_POPULATION,
                        ChunkGenerationState.NEEDS_STRUCTURE_PP,
                        populationStart.name(),
                        "terra_populate",
                        ChunkGenerationDependency.NEIGHBORHOOD_GENERATED
                ),
                new ChunkGenerationTask(
                        "Terra Cross-Chunk Finalization",
                        ChunkGenerationState.NEEDS_POPULATION,
                        ChunkGenerationState.POPULATING,
                        ChunkGenerationState.NEEDS_LIGHTING,
                        ChunkGenerationState.NEEDS_POPULATION,
                        finalizationStart.name(),
                        end.name(),
                        ChunkGenerationDependency.NONE
                )
        );
    }

    @Override
    protected String getEndName(IChunk chunk) {
        // Headless acceptance must exercise the complete population pipeline, not
        // only PNX's terrain-only fast path used for chunks without registered loaders.
        if (Boolean.getBoolean("pnx.terra.smoke.generate-neighbors")) {
            return end.name();
        }
        return super.getEndName(chunk);
    }

    @Override
    public void stages(GenerateStage.Builder builder) {
        builder.start(new TerrainStage());
        builder.next(Registries.GENERATE_STAGE.get(GeneratedStage.NAME));
        if ((boolean) options.getOrDefault("structures", true)) builder.next(new StructureStage());
        builder.next(new PopulateStage());
        builder.next(new CrossChunkApplyStage());
        builder.next(Registries.GENERATE_STAGE.get(LightPopulationStage.NAME));
        builder.next(new CrossChunkPersistStage());
        builder.next(Registries.GENERATE_STAGE.get(FinishedStage.NAME));
    }

    public ConfigPack getConfigPack() { return configPack; }

    private synchronized PnxGenerationJournalRuntime getJournalRuntime(Level currentLevel) {
        String expectedWorldKey = currentLevel.getName() + "|" + currentLevel.getSeed() + "|dimension=" + dimensionData.getDimensionId();
        if (journalRuntime != null) {
            if (!journalRuntime.worldKey().equals(expectedWorldKey))
                throw new IllegalStateException("One TerraGenerator instance cannot serve multiple journal worlds");
            return journalRuntime;
        }
        Path directory = Path.of(options.getOrDefault("cross-chunk-journal-dir", "plugins/PNX-Terra/journal").toString());
        try {
            journalRuntime = PnxGenerationJournalRuntime.open(directory, currentLevel, dimensionData.getDimensionId());
            return journalRuntime;
        } catch (IOException e) {
            throw new IllegalStateException("Cannot open durable Terra cross-chunk journal at " + directory, e);
        }
    }

    private static ConfigPack createConfigPack(final String packName) {
        Optional<ConfigPack> byID = PNXPlatform.getInstance().getConfigRegistry().getByID(packName);
        return byID.orElseGet(() -> PNXPlatform.getInstance().getConfigRegistry()
                .getByID(packName.toUpperCase(Locale.ENGLISH))
                .orElseThrow(() -> new IllegalArgumentException("Can't find terra config pack " + packName)));
    }

    private static ChunkGenerator createGenerator(ConfigPack config) {
        return config.getGeneratorProvider().newInstance(config);
    }


    /**
     * Samples the configured biome provider over a broad deterministic grid.
     * This is intentionally a biome-provider measurement, not a claim about
     * generated block columns; runtime terrain sampling remains a separate check.
     */
    private static boolean isAirIdentifier(String identifier) {
        return BlockID.AIR.equals(identifier)
                || "minecraft:cave_air".equals(identifier)
                || "minecraft:void_air".equals(identifier);
    }

    private static boolean isWaterIdentifier(String identifier) {
        return BlockID.WATER.equals(identifier) || BlockID.FLOWING_WATER.equals(identifier);
    }

    private static boolean isIceIdentifier(String identifier) {
        return "minecraft:ice".equals(identifier)
                || "minecraft:packed_ice".equals(identifier)
                || "minecraft:blue_ice".equals(identifier)
                || "minecraft:frosted_ice".equals(identifier);
    }

    private static boolean isSurfaceCoverIdentifier(String identifier) {
        return "minecraft:snow_layer".equals(identifier)
                || "minecraft:waterlily".equals(identifier)
                || "minecraft:kelp".equals(identifier)
                || "minecraft:seagrass".equals(identifier)
                || "minecraft:tall_seagrass".equals(identifier);
    }

    private static int smokeTargetCoordinate(String property, int fallback) {
        String value = System.getProperty(property);
        return value == null ? fallback : Integer.parseInt(value);
    }

    /**
     * Samples actual generated block columns in smoke mode. This is deliberately
     * separate from the broad biome-provider sample: the smoke chunks are near
     * spawn and must not be interpreted as a world-scale land/ocean percentage.
     */
    private void sampleGeneratedTerrainColumns(IChunk chunk) {
        if (!Boolean.getBoolean("pnx.terra.smoke.generate-neighbors")) return;
        long chunkKey = ((long) chunk.getX() << 32) ^ (chunk.getZ() & 0xffffffffL);
        if (!terrainSurfaceSampledChunks.add(chunkKey)) return;

        int minY = chunk.getDimensionData().getMinHeight();
        int maxY = chunk.getDimensionData().getMaxHeight();
        long chunkLand = 0;
        long chunkOcean = 0;
        for (int x = 0; x < 16; x++) {
            for (int z = 0; z < 16; z++) {
                for (int y = maxY; y >= minY; y--) {
                    String baseId = chunk.getBlockState(x, y, z).getIdentifier();
                    String layerOneId = chunk.getBlockState(x, y, z, 1).getIdentifier();
                    if (isAirIdentifier(baseId) && isAirIdentifier(layerOneId)) continue;
                    if (isSurfaceCoverIdentifier(baseId) && isAirIdentifier(layerOneId)) continue;
                    if (isWaterIdentifier(baseId) || isWaterIdentifier(layerOneId)
                            || isIceIdentifier(baseId)) {
                        chunkOcean++;
                    } else {
                        chunkLand++;
                    }
                    break;
                }
            }
        }

        long land = terrainSurfaceLandColumns.addAndGet(chunkLand);
        long ocean = terrainSurfaceOceanColumns.addAndGet(chunkOcean);
        long sampledChunks = terrainSurfaceSampleChunkCount.incrementAndGet();
        if (sampledChunks >= 5 && terrainSurfaceSampleLogged.compareAndSet(false, true)) {
            long columns = land + ocean;
            double landPercent = columns == 0 ? 0.0 : 100.0 * land / columns;
            log.info("[PNX-Terra] Generated terrain column sample chunks={} columns={} land={} ocean={} landPercent={} minY={} maxY={} method=topmost-non-air-block",
                    sampledChunks, columns, land, ocean,
                    String.format(Locale.ROOT, "%.2f", landPercent), minY, maxY);
        }
    }

    private void logContinentalSample(long seed) {
        final int gridSize = 16;
        final int spacing = 2048;
        final int origin = -(gridSize / 2) * spacing;
        int ocean = 0;
        int land = 0;
        int fantasy = 0;
        for (int gx = 0; gx < gridSize; gx++) {
            for (int gz = 0; gz < gridSize; gz++) {
                String biomeId = biomeProvider.getBiome(
                        origin + gx * spacing, 64, origin + gz * spacing, seed)
                        .getID().toLowerCase(Locale.ROOT);
                if (biomeId.contains("ocean")) {
                    ocean++;
                } else {
                    land++;
                }
                if (biomeId.contains("fantasy") || biomeId.contains("crystal")
                        || biomeId.contains("enchanted") || biomeId.contains("ancient")
                        || biomeId.contains("whispering")) {
                    fantasy++;
                }
            }
        }
        double landPercent = 100.0 * land / (ocean + land);
        log.info("[PNX-Terra] Continental biome sample points={} land={} ocean={} landPercent={} fantasyBiomes={} spacing={} y=64",
                ocean + land, land, ocean, String.format(Locale.ROOT, "%.2f", landPercent),
                fantasy, spacing);
    }

    class TerrainStage extends GenerateStage {
        @Override public void apply(ChunkGenerateContext context) {
            final IChunk chunk=context.getChunk();final int chunkX=chunk.getX(),chunkZ=chunk.getZ();
            if (attachmentLogged.compareAndSet(false, true)) {
                log.info("[PNX-Terra] TerraGenerator successfully attached to world! world={} dimension={} seed={} pack={} firstChunk=({}, {})",
                        level.getName(), dimensionData.getDimensionId(), level.getSeed(), packName, chunkX, chunkZ);
            }
            // Recover existing cross-chunk state before Terra generation retains many chunks in memory.
            if ((boolean) options.getOrDefault("structures", true)) {
                getJournalRuntime(context.getLevel());
            }
            if (continentalSampleLogged.compareAndSet(false, true)) {
                long seed = level.getSeed();
                CompletableFuture.runAsync(() -> logContinentalSample(seed))
                        .whenComplete((ignored, failure) -> {
                            if (failure != null) log.warn("[PNX-Terra] Continental biome sample failed", failure);
                        });
            }
            int generated = terrainChunkCount.incrementAndGet();
            if (generated <= 10) {
                log.info("[PNX-Terra] Terra terrain chunk count={} pos=({}, {})", generated, chunkX, chunkZ);
            }
            if (Boolean.getBoolean("pnx.terra.smoke.generate-neighbors")
                    && smokeNeighborhoodRequested.compareAndSet(false, true)) {
                int targetX = smokeTargetCoordinate("pnx.terra.smoke.target-chunk-x", chunkX);
                int targetZ = smokeTargetCoordinate("pnx.terra.smoke.target-chunk-z", chunkZ);
                CompletableFuture.runAsync(() -> {
                    log.info("[PNX-Terra] Runtime smoke requesting target neighborhood center=({}, {})",
                            targetX, targetZ);
                    level.generateChunk(targetX, targetZ, true);
                    level.generateChunk(targetX - 1, targetZ, true);
                    level.generateChunk(targetX + 1, targetZ, true);
                    level.generateChunk(targetX, targetZ - 1, true);
                    level.generateChunk(targetX, targetZ + 1, true);
                }).whenComplete((ignored, failure) -> {
                    if (failure != null) log.error("[PNX-Terra] Runtime smoke neighbor generation failed", failure);
                });
            }
            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,chunkX,chunkZ);
            sampleGeneratedTerrainColumns(chunk);
            final int minHeight=level.getMinHeight(),maxHeight=level.getMaxHeight();
            for(int x=0;x<16;x++)for(int z=0;z<16;z++) {
                final int localX=x, localZ=z;
                biomeProvider.getColumn(chunkX*16+x,chunkZ*16+z,level.getSeed(),minHeight,maxHeight+1)
                        .forRanges(1,(fromY,toY,biome) -> {
                            int biomeId=(Integer)biome.getPlatformBiome().getHandle();
                            for(int y=fromY;y<toY;y++)chunk.setBiomeId(localX,y,localZ,biomeId);
                        });
            }
        }
        @Override public String name(){return "terra_terrain";}
    }

    class StructureStage extends PopulatorStage {
        private final ObjectArraySet<String> populators=new ObjectArraySet<>();
        public StructureStage(){populators.addAll(switch(dimensionData.getDimensionId()){
            case 1->List.of(BastionRemnantPopulator.NAME,NetherFortressPopulator.NAME,PopulatorRuinedPortal.NAME,NetherFossilPopulator.NAME);
            case 2->List.of(EndCityPopulator.NAME);
            default->NormalPopulatorStage.POPULATORS.clone();
        });}
        @Override public ObjectArraySet<String> populators(){return populators;}
        @Override public String name(){return "terra_structure";}
    }

    /** Async barrier + WAL projection. Runs before lighting so cross-chunk blocks are lit correctly. */
    class CrossChunkApplyStage extends GenerateStage {
        @Override public void apply(ChunkGenerateContext context) {
            throw new IllegalStateException("Cross-chunk finalization requires the async PNX generation pipeline");
        }
        @Override public java.util.concurrent.CompletableFuture<Void> applyAsync(ChunkGenerateContext context) {
            ChunkPos target = new ChunkPos(context.getChunk().getX(), context.getChunk().getZ());
            log.info("[PNX-Terra] Cross-chunk apply waiting chunk={}", target);
            PnxGenerationJournalRuntime runtime = getJournalRuntime(context.getLevel());
            return runtime.registerTarget(target, OrigenBoundsCatalog.maxHorizontalReach(), true)
                    .thenCompose(ignored -> PnxCrossChunkFinalizer.applyTarget(runtime, context.getLevel(), context.getChunk()))
                    .whenComplete((ignored, failure) -> {
                        if (failure == null) log.info("[PNX-Terra] Cross-chunk apply ready chunk={}", target);
                        else log.error("[PNX-Terra] Cross-chunk apply failed chunk={}", target, failure);
                    });
        }
        @Override public String name() { return "terra_cross_chunk_apply"; }
    }

    /** Waits for PNX completion before durably saving the target and acknowledging its WAL digest. */
    class CrossChunkPersistStage extends GenerateStage {
        @Override public void apply(ChunkGenerateContext context) {
            log.info("[PNX-Terra] Cross-chunk persist waiting for COMPLETE chunk=({}, {})",
                    context.getChunk().getX(), context.getChunk().getZ());
            PnxCrossChunkFinalizer.persistTargetAfterGeneration(
                    getJournalRuntime(context.getLevel()), context.getLevel(), context.getChunk());
        }
        @Override public String name() { return "terra_cross_chunk_persist"; }
    }

    class PopulateStage extends GenerateStage {
        @Override public void apply(ChunkGenerateContext context) {
            final IChunk chunk=context.getChunk();
            final int chunkX=chunk.getX(),chunkZ=chunk.getZ();
            PnxGenerationJournalRuntime runtime=getJournalRuntime(context.getLevel());
            ChunkPos anchor=new ChunkPos(chunkX,chunkZ);
            // Source-anchor-only chunks do not recursively prefetch their own neighbours.
            boolean dependencyPrefetch = runtime.consumeDependencyPrefetch(anchor)
                    && !context.getLevel().hasCompleteChunkGenerationDemand(chunkX, chunkZ);
            // A prior attempt may have durably completed population and then crashed before target
            // projection/save acknowledgement. Reuse its WAL; do not execute the feature graph twice.
            if (runtime.journal().isAnchorCompleted(runtime.worldKey(), anchor)) {
                if (!dependencyPrefetch) {
                    runtime.registerTarget(anchor, OrigenBoundsCatalog.maxHorizontalReach(), true);
                }
                return;
            }
            // Open the session before registering dependencies. The target anchor is part of its own
            // overlap envelope; the scheduler must see it as in-flight and wait for this session,
            // not enqueue/reset the chunk whose PopulateStage is currently executing.
            var anchorSession=runtime.openAnchor(anchor);
            try {
                var serverWorld=new PNXServerWorld(TerraGenerator.this,context.getLevel(),anchorSession,runtime.worldKey(),
                        diagnostic -> log.warn("[PNX-Terra] Generation diagnostic severity={} stage={} feature={} structure={} anchor={} position=({}, {}, {}) message={} cause={}",
                                diagnostic.severity(), diagnostic.stage(), diagnostic.featureId(), diagnostic.structureId(),
                                diagnostic.anchor(), diagnostic.x(), diagnostic.y(), diagnostic.z(),
                                diagnostic.message(), diagnostic.causeType()));
                var protoWorld=new PNXProtoWorld(serverWorld,chunkX,chunkZ);
                if (!dependencyPrefetch) {
                    runtime.registerTarget(anchor, OrigenBoundsCatalog.maxHorizontalReach(), true);
                }
                int completedFeatureStages = 0;
                for (var generationStage : configPack.getStages()) {
                    generationStage.populate(protoWorld);
                    completedFeatureStages++;
                }
                log.info("[PNX-Terra] Terra feature stages completed count={} chunk=({}, {}) pack={}",
                        completedFeatureStages, chunkX, chunkZ, packName);
                // This BlockManager contains only this anchor's writes; cross-chunk writes are in the WAL.
                log.info("[PNX-Terra] Anchor writes applying chunk=({}, {}) stagedBlocks={}", chunkX, chunkZ, serverWorld.stagedBlockCount());
                serverWorld.apply(chunk);
                log.info("[PNX-Terra] Anchor writes applied chunk=({}, {})", chunkX, chunkZ);
                // Completion marker is durable only after every root ticket has committed and anchor writes applied.
                anchorSession.finishPopulation();
                log.info("[PNX-Terra] Anchor population durably completed chunk=({}, {})", chunkX, chunkZ);
                int populated = populatedChunkCount.incrementAndGet();
                if (populated <= 10) {
                    log.info("[PNX-Terra] Terra features populated chunk count={} pos=({}, {}) stages={}",
                            populated, chunkX, chunkZ, configPack.getStages().size());
                }
            } catch(Throwable failure) {
                try {
                    anchorSession.close();
                } catch (Throwable cleanupFailure) {
                    if (cleanupFailure != failure) failure.addSuppressed(cleanupFailure);
                }
                log.error("[PNX-Terra] Terra population failed for chunk ({}, {}) anchor={}", chunkX, chunkZ, anchor, failure);
                if (failure instanceof Error error) throw error;
                if (failure instanceof RuntimeException runtimeFailure) {
                    throw new IllegalStateException("Terra population failed for chunk ("+chunkX+", "+chunkZ+") anchor "+anchor,
                            runtimeFailure);
                }
                throw new IllegalStateException("Terra population failed for chunk ("+chunkX+", "+chunkZ+") anchor "+anchor,
                        failure);
            }
        }
        @Override public String name(){return "terra_populate";}
    }

    public String getName(){return "terra";}
    @Override public ChunkGenerator getHandle(){return chunkGenerator;}
    public BiomeProvider getBiomeProvider(){return biomeProvider;}
    @Override public BiomePicker<? extends BiomeResult> createBiomePicker(Level currentLevel) {
        return new BiomePicker<>(new NukkitRandom(currentLevel.getSeed())) {
            @Override public BiomeResult pick(int x, int y, int z) {
                int biomeId = (Integer) biomeProvider.getBiome(x, y, z, currentLevel.getSeed())
                        .getPlatformBiome().getHandle();
                return new TerraBiomeResult(biomeId);
            }
        };
    }
    public DimensionData getDimensionData(){return dimensionData;}
    public Level getLevel(){return level;}

    private static final class TerraBiomeResult extends BiomeResult {
        private TerraBiomeResult(int biomeId) { super(biomeId); }
    }
}
