package org.powernukkitx.terra;

import it.unimi.dsi.fastutil.objects.ObjectArraySet;
import org.powernukkitx.block.BlockID;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockIce;
import org.powernukkitx.block.BlockCoarseDirt;
import org.powernukkitx.block.BlockGrassBlock;
import org.powernukkitx.block.BlockShortGrass;
import org.powernukkitx.block.BlockSnowLayer;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.block.BlockWater;
import org.powernukkitx.block.property.CommonBlockProperties;
import org.powernukkitx.level.format.Chunk;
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
import java.util.Objects;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

@Slf4j
public class TerraGenerator extends PopulatedGenerator implements GeneratorWrapper, BiomedGenerator, Chunk.RegionalClimate {
    private final BiomeProvider biomeProvider;
    private final ConfigPack configPack;
    private final int dependencyReach;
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
    private final boolean diagnosticRealEnvelopeReadiness;
    private final boolean diagnosticRealEnvelopeResume;
    /** Explicit versioned new-world policy; never silently changes legacy worlds. */
    private final boolean productionImmutableBase;

    public TerraGenerator(DimensionData dimensionData, Map<String, Object> options) {
        super(dimensionData, options);
        String policy=Objects.toString(options.getOrDefault("generation-policy","legacy-mutable-v1"));
        if(!policy.equals("legacy-mutable-v1")&&!policy.equals("immutable-base-v1"))
            throw new IllegalStateException("Unknown Terra generation policy "+policy);
        this.productionImmutableBase=policy.equals("immutable-base-v1");
        this.diagnosticStableTerrain = diagnosticFreshWorldRequested(dimensionData);
        this.diagnosticGroupedPlacement = Boolean.getBoolean("pnxterra.testOnly.groupedAnchorPlacement");
        this.diagnosticBoundImmutable = Boolean.getBoolean("pnxterra.testOnly.boundImmutablePolicy");
        this.diagnosticRealEnvelopeReadiness=Boolean.getBoolean("pnxterra.testOnly.realEnvelopeReadiness");
        this.diagnosticRealEnvelopeResume=Boolean.getBoolean("pnxterra.testOnly.realEnvelopeResume");
        if(diagnosticRealEnvelopeReadiness&&diagnosticRealEnvelopeResume)
            throw new IllegalStateException("Fresh readiness and bound resume policies are distinct");
        if(diagnosticRealEnvelopeResume&&!diagnosticStableTerrain)
            throw new IllegalStateException("Bound stable resume requires its exact immutable terrain mode");
        boolean realMode=diagnosticRealEnvelopeReadiness||diagnosticRealEnvelopeResume;
        boolean realNative=Boolean.getBoolean("pnxterra.testOnly.realEnvelopeNativeDerived");
        boolean realImmutable=Boolean.getBoolean("pnxterra.testOnly.realEnvelopeImmutableNative");
        boolean nativeDerived=Boolean.getBoolean("pnxterra.testOnly.groupedNativeDerivedFixture");
        if(productionImmutableBase&&(diagnosticStableTerrain||diagnosticBoundImmutable||diagnosticGroupedPlacement||realMode||realNative||realImmutable||nativeDerived
                ||Boolean.getBoolean("pnxterra.testOnly.exactR16WriteReach")||Boolean.getBoolean("pnxterra.testOnly.privateHospiceWriteReach")
                ||Boolean.getBoolean("pnxterra.testOnly.levelDbDerivedFixture")||!Boolean.getBoolean("pnx.terra.captureGenerationIdentity")
                ||dimensionData.getDimensionId()!=0||dimensionData.getMinHeight()!=-64||dimensionData.getMaxHeight()!=319
                ||!Boolean.TRUE.equals(options.getOrDefault("structures",true))))
            throw new IllegalStateException("Explicit immutable-base-v1 requires fresh-bound Overworld, exact input capture and ordinary non-fixture backend");
        if ((realNative||realImmutable)&&!realMode)
            throw new IllegalStateException("Real-envelope experimental backend requires readiness diagnostic");
        if(realMode&&((realImmutable
                ? !(diagnosticStableTerrain&&diagnosticBoundImmutable&&diagnosticGroupedPlacement&&realNative&&nativeDerived)
                : diagnosticStableTerrain||diagnosticBoundImmutable||diagnosticGroupedPlacement)
                ||realNative!=nativeDerived||!Boolean.getBoolean("pnx.terra.captureGenerationIdentity")
                ||Boolean.getBoolean("pnxterra.testOnly.exactR16WriteReach")
                ||Boolean.getBoolean("pnxterra.testOnly.privateHospiceWriteReach")||Boolean.getBoolean("pnxterra.testOnly.levelDbDerivedFixture")))
            throw new IllegalStateException("Real-envelope readiness requires explicit isolated full-reach Terra policy and verified loaded inputs");
        if(diagnosticRealEnvelopeResume&&!realImmutable)
            throw new IllegalStateException("Bound stable resume requires exact immutable native generation semantics");
        if(Boolean.getBoolean("pnxterra.testOnly.realEnvelopeResumeFreshSmoke")
                &&(!diagnosticRealEnvelopeResume||Boolean.getBoolean("pnxterra.testOnly.actualTerraStartupRecovery")))
            throw new IllegalStateException("Fresh ordinary bound smoke is distinct from held startup recovery");
        if(diagnosticBoundImmutable && (!diagnosticStableTerrain || (!realImmutable && (diagnosticGroupedPlacement||nativeDerived))
                || !Boolean.getBoolean("pnx.terra.captureGenerationIdentity")
                || Boolean.getBoolean("pnxterra.testOnly.exactR16WriteReach")
                || Boolean.getBoolean("pnxterra.testOnly.privateHospiceWriteReach")
                || Boolean.getBoolean("pnxterra.testOnly.levelDbDerivedFixture")))
            throw new IllegalStateException("Receipt-bound immutable policy requires an isolated full-reach stable diagnostic and actual loaded input capture");
        if(diagnosticGroupedPlacement && (!diagnosticStableTerrain
                || Boolean.getBoolean("pnxterra.testOnly.exactR16WriteReach")
                || Boolean.getBoolean("pnxterra.testOnly.privateHospiceWriteReach")
                || Boolean.getBoolean("pnxterra.testOnly.levelDbDerivedFixture")))
            throw new IllegalStateException("Grouped anchor placement requires a full-reach stable diagnostic");
        this.packName = options.getOrDefault("pack", "overworld").toString();
        if(productionImmutableBase&&!this.packName.equals("overworld"))throw new IllegalStateException("Immutable-base-v1 currently requires exact overworld pack");
        this.configPack = createConfigPack(this.packName);
        this.chunkGenerator = createGenerator(this.configPack);
        this.biomeProvider = this.configPack.getBiomeProvider();
        this.dependencyReach = PNXPlatform.getInstance().dependencyReach(configPack);
        log.info("[PNX-Terra] ConfigPack ready: id={} generationStages={} dependencyReach={}",
                this.packName, this.configPack.getStages().size(), dependencyReach);
        this.worldProperties = new WorldProperties() {
            @Override public long getSeed() { return level.getSeed(); }
            @Override public int getMaxHeight() { return dimensionData.getMaxHeight(); }
            @Override public int getMinHeight() { return dimensionData.getMinHeight(); }
            @Override public Object getHandle() { return null; }
        };
    }

    @Override public boolean usesBoundedGenerationDemand() { return true; }
    @Override public boolean usesScopedPlayerViewStages() { return productionImmutableBase; }

    @Override public CompletableFuture<Void> afterInitialLighting(IChunk chunk) {
        return PnxCrossChunkFinalizer.afterLighting(getJournalRuntime(chunk.getLevel()), chunk.getLevel(), chunk);
    }

    @Override public boolean requiresDurableChunkPublication() { return true; }

    @Override public CompletableFuture<Void> afterChunkStorageComplete(IChunk chunk) {
        return PnxCrossChunkFinalizer.publishAfterStorageComplete(getJournalRuntime(chunk.getLevel()), chunk.getLevel(), chunk);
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
                ),
                // Core restores complete LevelDB chunks at NEEDS_CFRD. Never regenerate their terrain.
                new ChunkGenerationTask(
                        "Terra Resume From Storage",
                        ChunkGenerationState.NEEDS_CFRD,
                        ChunkGenerationState.CFRD,
                        ChunkGenerationState.NEEDS_LIGHTING,
                        ChunkGenerationState.NEEDS_CFRD,
                        null, null, ChunkGenerationDependency.NONE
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
        builder.next(Registries.GENERATE_STAGE.get(FinishedStage.NAME));
    }

    @Override public boolean recoverPersistentlyHeldBeforeAdmission(IChunk held){
        if(!diagnosticRealEnvelopeResume||!Boolean.getBoolean("pnxterra.testOnly.actualTerraStartupRecovery")
                ||!(held instanceof org.powernukkitx.level.format.Chunk c))return false;
        try{
            var current=c.getLevel();
            org.powernukkitx.terra.crosschunk.physics.NativeEnvelopeDurableStartupRecovery.requireFixture(current,dependencyReach);
            var evidence=PNXPlatform.getInstance().verifiedGenerationInputs(configPack)
                    .orElseThrow(()->new IOException("Bound startup recovery actual loaded inputs unavailable"));
            var runtime=getJournalRuntime(current);
            org.powernukkitx.terra.crosschunk.physics.NativeEnvelopeDurableStartupRecovery.recover(current,c,runtime,evidence);
            return true;
        }catch(Exception failure){throw new IllegalStateException("Exact held native startup recovery refused",failure);}
    }

    public ConfigPack getConfigPack() { return configPack; }
    public int dependencyReach() { return dependencyReach; }

    private synchronized PnxGenerationJournalRuntime getJournalRuntime(Level currentLevel) {
        String expectedWorldKey = currentLevel.getName() + "|" + currentLevel.getSeed() + "|dimension=" + dimensionData.getDimensionId();
        if (journalRuntime != null) {
            if (!journalRuntime.worldKey().equals(expectedWorldKey))
                throw new IllegalStateException("One TerraGenerator instance cannot serve multiple journal worlds");
            return journalRuntime;
        }
        Path directory = Path.of(options.getOrDefault("cross-chunk-journal-dir", "plugins/PNX-Terra/journal").toString());
        try {
            if(productionImmutableBase){
                Path exactDirectory=Path.of(".").toRealPath().resolve("plugins/PNX-Terra/journal");
                if(!directory.toRealPath().equals(exactDirectory))throw new IOException("Immutable-base-v1 requires its independently prebound canonical journal directory");
                var evidence=PNXPlatform.getInstance().verifiedGenerationInputs(configPack)
                        .orElseThrow(()->new IOException("Immutable-base-v1 actual loaded pack/addons/config/engine identity could not be revalidated"));
                journalRuntime=PnxGenerationJournalRuntime.openNewWorldImmutableBound(directory,currentLevel,dimensionData.getDimensionId(),evidence);
                log.info("[PNX-Terra] IMMUTABLE_BASE_V1_RUNTIME_OPEN world={} pack={} engine={}",expectedWorldKey,evidence.packSha256(),evidence.engineSemanticsSha256());
            }else if(diagnosticBoundImmutable||diagnosticRealEnvelopeReadiness){
                if(diagnosticRealEnvelopeReadiness)org.powernukkitx.terra.crosschunk.finalize.RealTerraEnvelopeReadinessDiagnostic.requireMarked(currentLevel,dependencyReach);
                if(diagnosticRealEnvelopeResume)org.powernukkitx.terra.crosschunk.physics.NativeEnvelopeDurableStartupRecovery.requireFixture(currentLevel,dependencyReach);
                Path exactDirectory=Path.of(".").toRealPath().resolve("plugins/PNX-Terra/journal");
                if(!directory.toRealPath().equals(exactDirectory))throw new IOException("Receipt-bound diagnostic needs the exact prebound fixture journal directory");
                var evidence=PNXPlatform.getInstance().verifiedGenerationInputs(configPack)
                        .orElseThrow(()->new IOException("Actual loaded pack/addons/config/engine identity could not be revalidated"));
                journalRuntime=PnxGenerationJournalRuntime.openPolicyBound(directory,currentLevel,dimensionData.getDimensionId(),evidence);
                if(diagnosticRealEnvelopeReadiness){
                    org.powernukkitx.terra.crosschunk.finalize.RealTerraEnvelopeReadinessDiagnostic.install(currentLevel,journalRuntime,dependencyReach,evidence);
                    log.info("[PNX-Terra] REAL_ENVELOPE_READINESS_RUNTIME_OPEN world={} pack={} engine={}",expectedWorldKey,evidence.packSha256(),evidence.engineSemanticsSha256());
                }else if(diagnosticRealEnvelopeResume)log.info("[PNX-Terra] BOUND_IMMUTABLE_RESUME_RUNTIME_OPEN world={} pack={} engine={}",expectedWorldKey,evidence.packSha256(),evidence.engineSemanticsSha256());
                else log.info("[PNX-Terra] BOUND_IMMUTABLE_RUNTIME_OPEN world={} pack={} engine={}",expectedWorldKey,evidence.packSha256(),evidence.engineSemanticsSha256());
            }else journalRuntime = PnxGenerationJournalRuntime.open(directory, currentLevel, dimensionData.getDimensionId());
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
        if (!Boolean.getBoolean("pnx.terra.smoke.generate-neighbors") || terrainSurfaceSampleLogged.get()) return;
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
        // Opt-in diagnostics on the existing one-shot worker. No Level/chunk lookups.
        if (Boolean.getBoolean("pnx.terra.r16Grid") && dimensionData.getDimensionId() == Level.DIMENSION_OVERWORLD) {
            for (int height : new int[]{-32, 16, 64}) {
                for (int row = 0; row < 64; row++) {
                    if (Thread.currentThread().isInterrupted()) return;
                    var ids = new java.util.StringJoiner(",");
                    for (int col = 0; col < 64; col++) {
                        ids.add(biomeProvider.getBiome((row - 32) * 509, height, (col - 32) * 509, seed).getID());
                    }
                    log.info("[PNX-Terra] R16GRID1 seed={} y={} gx={} ids={}", seed, height, row, ids);
                }
            }
        }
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

    @Override
    public void tickSurface(Level world, Chunk chunk) {
        if (!chunk.getExtraData().containsIntArray(Chunk.SURFACE_KEY)) return;
        int[] columns = chunk.getExtraData().getIntArray(Chunk.SURFACE_KEY);
        int index = SeasonalClimateModel.surfaceColumn(world.getCurrentTick(), chunk.getX(), chunk.getZ());
        if (columns.length != 256 || columns[index] < 0) return;
        int previous = columns[index];
        // Bit 16 distinguishes litter from the original three-bit cover codes.
        boolean litter = (previous & 0x10000) != 0;
        if (litter && (previous & 7) != 0) return;
        int cover = litter ? 8 : previous & 7;
        if (previous != 0 && cover == 0) return;
        int x = index & 15, z = index >>> 4;
        int min = dimensionData.getMinHeight();
        int top = Math.max(chunk.getRainHeight(x, z), chunk.getHeightMap(x, z));
        if (top <= min + 1 || top >= dimensionData.getMaxHeight()) return;
        BlockState source = BlockWater.PROPERTIES.getDefaultState();
        boolean water = chunk.getBlockState(x, top - 1, z) == source;
        int y = previous == 0 ? (water ? top - 1 : top) : min + ((previous & ~0x10000) >>> 3);
        if (y <= min || y < top - 1 || y > top || chunk.getBlockState(x, y + 1, z) != BlockAir.STATE
                || chunk.getBlockState(x, y + 1, z, 1) != BlockAir.STATE) return;
        BlockState expected = cover == 0 && water ? source : surfaceBlock(cover);
        if (chunk.getBlockState(x, y, z) != expected || chunk.getBlockState(x, y, z, 1) != BlockAir.STATE) return;
        BlockState below = chunk.getBlockState(x, y - 1, z);
        if (water || cover == 5) {
            if (below != source || chunk.getBlockState(x, y - 1, z, 1) != BlockAir.STATE) return;
        } else if (!switch (below.getIdentifier()) {
            case "minecraft:grass_block", "minecraft:dirt", "minecraft:podzol", "minecraft:stone",
                    "minecraft:gravel", "minecraft:moss_block" -> true;
            default -> false;
        }) return;
        var mapped = Registries.BIOME.get(chunk.getBiomeId(x, y, z));
        if (mapped == null) return;
        int wx = (chunk.getX() << 4) + x, wz = (chunk.getZ() << 4) + z;
        var climate = SeasonalClimateModel.resolve("surface", mapped.second().getTemperature(),
                mapped.second().getDownfall(), world.getSeed(), Math.max(0L, world.getTime()), wx >> 8, wz >> 8);
        // 6 owns a dried grass block, 7 owns only the new shoot above it.
        BlockState grass = BlockGrassBlock.PROPERTIES.getDefaultState();
        if (litter || (cover == 0 && !water && below == grass
                && SeasonalClimateModel.litterSeason(climate) && belowCanopy(chunk, x, y, z))) {
            boolean retain = SeasonalClimateModel.litterSeason(climate);
            if (retain != litter) {
                world.changeRegionalSurface(chunk, wx, y, wz, expected, retain ? surfaceBlock(8) : BlockAir.STATE,
                        previous, retain ? (0x10000 | ((y - min) << 3)) : 0);
            }
            return;
        }
        if (cover == 6 || cover == 7 || (cover == 0 && !water && below == grass)) {
            double humidity = mapped.second().getDownfall();
            boolean dry = cover != 6 && climate.season() == SeasonalClimateModel.Season.SUMMER
                    && humidity <= 0.35 && SeasonalClimateModel.drySite(world.getSeed(), wx, wz)
                    && SeasonalClimateModel.drought(climate, mapped.second().getTemperature(),
                    humidity, world.getSeed(), Math.max(0L, world.getTime()), wx >> 8, wz >> 8);
            int target = SeasonalClimateModel.meadow(climate, cover, humidity, world.getSeed(), wx, wz, dry);
            if (cover != 0 || target != 0) {
                if (target == cover) return;
                int at = target == 6 ? y - 1 : y;
                if (target == 6 && (at <= min || chunk.getBlockState(x, at, z, 1) != BlockAir.STATE
                        || !chunk.getBlockState(x, at - 1, z).getIdentifier().equals("minecraft:dirt"))) return;
                world.changeRegionalSurface(chunk, wx, at, wz, target == 6 ? grass : expected,
                        cover == 6 ? grass : surfaceBlock(target), previous,
                        target == 0 ? 0 : ((at - min) << 3) | target);
                return;
            }
        }
        int next = SeasonalClimateModel.nextCover(climate, cover, water, chunk.getBlockLight(x, y, z));
        if (next == cover) return;
        BlockState replacement = cover == 5 ? source : surfaceBlock(next);
        world.changeRegionalSurface(chunk, wx, y, wz, expected, replacement, previous,
                next == 0 ? 0 : ((y - min) << 3) | next);
    }

    private static boolean belowCanopy(Chunk chunk, int x, int y, int z) {
        // Foliage may be absent from both height maps. Stop at roofs and intervening blocks.
        int limit = Math.min(y + 9, chunk.getDimensionData().getMaxHeight());
        for (int crown = y + 2; crown <= limit; crown++) {
            BlockState leaves = chunk.getBlockState(x, crown, z);
            if (leaves == BlockAir.STATE) continue;
            switch (leaves.getIdentifier()) {
                case "minecraft:oak_leaves", "minecraft:dark_oak_leaves", "minecraft:birch_leaves",
                        "minecraft:cherry_leaves" -> {
                    return !leaves.getPropertyValue(CommonBlockProperties.PERSISTENT_BIT);
                }
                default -> {
                    return false;
                }
            }
        }
        return false;
    }

    private static BlockState surfaceBlock(int cover) {
        if (cover == 0) return BlockAir.STATE;
        if (cover == 6) return BlockCoarseDirt.PROPERTIES.getDefaultState();
        if (cover == 8) return org.powernukkitx.block.BlockLeafLitter.PROPERTIES.getDefaultState();
        if (cover == 7) return BlockShortGrass.PROPERTIES.getDefaultState();
        if (cover == 5) return BlockIce.PROPERTIES.getDefaultState();
        return BlockSnowLayer.PROPERTIES.getDefaultState()
                .setPropertyValue(BlockSnowLayer.PROPERTIES, CommonBlockProperties.HEIGHT, cover - 1);
    }

    private void traceSmokeTargets(int x, int z, int samplesLeft) {
        if (samplesLeft <= 0 || level.isClosing() || !level.getServer().isRunning()) return;
        level.getScheduler().scheduleDelayedTask(() -> {
            if (level.isClosing() || !level.getServer().isRunning()) return;
            boolean waiting = false;
            for (int i = 0; i < 5; i++) {
                int cx = x + (i == 1 ? -1 : i == 2 ? 1 : 0);
                int cz = z + (i == 3 ? -1 : i == 4 ? 1 : 0);
                var sample = level.getChunkGenerationDiagnostic(cx, cz);
                if (sample.chunkState() == ChunkGenerationState.COMPLETE) continue;
                waiting = true;
                log.info("[PNX-Terra] Smoke target ({},{}) {}", cx, cz, sample);
            }
            if (waiting) traceSmokeTargets(x, z, samplesLeft - 1);
        }, 400);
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
                    && !diagnosticRealEnvelopeReadiness
                    && (!diagnosticRealEnvelopeResume || Boolean.getBoolean("pnxterra.testOnly.realEnvelopeResumeFreshSmoke"))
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
                    if (Boolean.getBoolean("pnx.terra.smoke.generate-neighbors")) traceSmokeTargets(targetX, targetZ, 22);
                }).whenComplete((ignored, failure) -> {
                    if (failure != null) log.error("[PNX-Terra] Runtime smoke neighbor generation failed", failure);
                });
            }
            chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,chunkX,chunkZ);
            if (usesImmutableBaseTerrain() && (diagnosticStableTerrain || Boolean.getBoolean("pnxterra.testOnly.verifyImmutableBaseNative")) && ((chunkX==0 && (chunkZ==0 || chunkZ==-1)) || (chunkX==-1 && chunkZ==0))) {
                // Compare native output on *both* layers before biome/structure/population writes,
                // using a small bounded set of columns/chunks incl negative positions and deep caves.
                BaseTerrain detached=immutableBaseTerrainForPlacement(chunkX,chunkZ);int inspected=0,wet=0,undergroundAir=0;
                for(int x=0;x<16;x++)for(int z=0;z<16;z++)
                    for(int y=dimensionData.getMinHeight();y<=dimensionData.getMaxHeight();y++)for(int layer=0;layer<=1;layer++){
                        BlockState actual=chunk.getBlockState(x,y,z,layer), recorded=detached.get(x,y,z,layer);
                        if (!actual.equals(recorded)) throw new IllegalStateException("Detached terrain differs: "+chunkX+","+chunkZ+" local="+x+","+y+","+z+" layer="+layer);
                        inspected++;
                        if(layer==0){if(isWaterIdentifier(actual.getIdentifier()))wet++; if(y<40 && isAirIdentifier(actual.getIdentifier()))undergroundAir++;}
                    }
                log.info("[PNX-Terra] Fresh detached base matches native chunk=({}, {}) cellsAndLayers={} water={} undergroundAir={}",chunkX,chunkZ,inspected,wet,undergroundAir);
            }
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
            if (dimensionData.getDimensionId() == Level.DIMENSION_OVERWORLD && !chunk.getExtraData().contains(Chunk.SURFACE_KEY)) {
                chunk.getExtraData().putIntArray(Chunk.SURFACE_KEY, new int[256]);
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
            return runtime.registerTarget(target, dependencyReach, true)
                    .thenCompose(ignored -> PnxCrossChunkFinalizer.projectTarget(runtime, context.getLevel(), context.getChunk()))
                    .whenComplete((ignored, failure) -> {
                        if (failure == null) log.info("[PNX-Terra] Cross-chunk apply ready chunk={}", target);
                        else if(org.powernukkitx.level.generator.ControlledGenerationShutdownException.isExpected(failure,
                                context.getLevel().isClosing()||!context.getLevel().getServer().isRunning()))
                            log.debug("[PNX-Terra] Controlled shutdown withdrew unfinished cross-chunk barrier chunk={}",target,failure);
                        else log.error("[PNX-Terra] Cross-chunk apply failed chunk={}", target, failure);
                    });
        }
        @Override public String name() { return "terra_cross_chunk_apply"; }
    }

    class PopulateStage extends GenerateStage {
        @Override public void apply(ChunkGenerateContext context) {
            final IChunk chunk=context.getChunk();
            final int chunkX=chunk.getX(),chunkZ=chunk.getZ();
            PnxGenerationJournalRuntime runtime=getJournalRuntime(context.getLevel());
            ChunkPos anchor=new ChunkPos(chunkX,chunkZ);
            // Only CrossChunkApplyStage owns a target barrier. A dependency stopping at
            // NEEDS_POPULATION must not prefetch a new ring, even if it first entered as terrain.
            if (runtime.journal().isAnchorCompleted(runtime.worldKey(), anchor)) return;
            var anchorSession=runtime.openAnchor(anchor);
            try {
                if(productionImmutableBase) anchorSession.enableBoundImmutableGrouping();
                else if(diagnosticGroupedPlacement) anchorSession.enableDiagnosticGrouping();
                var serverWorld=new PNXServerWorld(TerraGenerator.this,context.getLevel(),anchorSession,runtime.worldKey(),
                        diagnostic -> log.warn("[PNX-Terra] Generation diagnostic severity={} stage={} feature={} structure={} anchor={} position=({}, {}, {}) message={} cause={}",
                                diagnostic.severity(), diagnostic.stage(), diagnostic.featureId(), diagnostic.structureId(),
                                diagnostic.anchor(), diagnostic.x(), diagnostic.y(), diagnostic.z(),
                                diagnostic.message(), diagnostic.causeType()));
                var protoWorld=new PNXProtoWorld(serverWorld,chunkX,chunkZ);
                int completedFeatureStages = 0;
                for (var generationStage : configPack.getStages()) {
                    generationStage.populate(protoWorld);
                    completedFeatureStages++;
                }
                log.info("[PNX-Terra] Terra feature stages completed count={} chunk=({}, {}) pack={}",
                        completedFeatureStages, chunkX, chunkZ, packName);
                // A selected immutable grouping policy may have staged roots; drain before any chunk mutation.
                anchorSession.drainDiagnosticGrouping();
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
    private final boolean diagnosticGroupedPlacement;
    public boolean diagnosticGroupedPlacement() {return diagnosticGroupedPlacement;}
    public boolean usesAnchorGrouping(){return productionImmutableBase||diagnosticGroupedPlacement;}
    private final boolean diagnosticBoundImmutable;
    private final boolean diagnosticStableTerrain;
    public boolean diagnosticStableTerrain() { return diagnosticStableTerrain; }
    public boolean usesImmutableBaseTerrain(){return productionImmutableBase||diagnosticStableTerrain;}
    private static boolean diagnosticFreshWorldRequested(DimensionData dimension) {
        if (!Boolean.getBoolean("pnxterra.testOnly.stableAnchorTerrain")) return false;
        if (!Boolean.getBoolean("pnx.terra.smoke.generate-neighbors") || dimension.getDimensionId()!=0
                || dimension.getMinHeight()!=-64 || dimension.getMaxHeight()!=319)
            throw new IllegalStateException("Stable terrain reads are restricted to exact disposable Overworld smoke fixtures");
        try {
            var root=java.nio.file.Path.of(".").toRealPath();
            boolean resume=Boolean.getBoolean("pnxterra.testOnly.realEnvelopeResume");
            var marker=root.resolve(resume?".pnxterra-bound-resume-diagnostic":".pnxterra-fresh-world-diagnostic");
            String markerVersion=resume?"pnxterra-bound-resume-v1":"pnxterra-fresh-test-v1";
            if(Boolean.getBoolean("pnxterra.testOnly.realEnvelopeResumeFreshSmoke")){
                var fresh=root.resolve(".pnxterra-fresh-world-diagnostic");
                if(!resume||!java.nio.file.Files.isRegularFile(fresh,java.nio.file.LinkOption.NOFOLLOW_LINKS)
                        ||java.nio.file.Files.size(fresh)>8192
                        ||!java.nio.file.Files.readString(fresh).equals("pnxterra-fresh-test-v1\n"+root+"\n"))
                    throw new IllegalStateException("Fresh ordinary bound smoke requires both exact isolated markers");
            }
            if (!java.nio.file.Files.isRegularFile(marker,java.nio.file.LinkOption.NOFOLLOW_LINKS)
                    || java.nio.file.Files.size(marker)>8192
                    || !java.nio.file.Files.readString(marker).equals(markerVersion+"\n"+root+"\n"))
                throw new IllegalStateException("Refusing stable-terrain diagnostics outside the disposable fixture which created this marker");
        } catch(java.io.IOException e) {throw new java.io.UncheckedIOException("Cannot verify fresh-world fixture",e);}
        return true;
    }

    /** Diagnostic only: a full Terra terrain-only generation, never a world ticket, scheduled
     * request, stored world read, or LevelDB mutation. The actual ProtoChunk preserves both layers
     * and the carver, whereas ChunkGenerator.getBlock() alone is not equivalent to generateChunkData.
     * Each generator owns its cache, so seed, pack, and dimension are not shared across instances. */
    @FunctionalInterface public interface BaseTerrain { BlockState get(int lx,int y,int lz,int layer); }
    private final java.util.LinkedHashMap<Long,BaseTerrain> testBaseTerrainCache=
            new java.util.LinkedHashMap<>(16,0.75f,true);
    public BaseTerrain testOnlyBaseTerrain(int cx, int cz) {
        if (!diagnosticStableTerrain)throw new IllegalStateException("Detached terrain diagnostic not enabled");
        return immutableBaseTerrainForPlacement(cx,cz);
    }
    /** Only explicit receipt-bound new-world policy or isolated diagnostic. It
     * reconstructs the immutable native terrain, never reads a mutable Level. */
    public BaseTerrain immutableBaseTerrainForPlacement(int cx,int cz){
        if(!usesImmutableBaseTerrain())throw new IllegalStateException("Immutable terrain policy not enabled");
        if(productionImmutableBase&&journalRuntime==null)throw new IllegalStateException("Immutable terrain read before verified WAL policy open");
        long key=((long)cx<<32)^(cz&0xffffffffL);
        synchronized(testBaseTerrainCache) {
            BaseTerrain hit=testBaseTerrainCache.get(key); if(hit!=null) return hit;
        }
        // Build outside the cache lock. Duplicate races do bounded work rather than waiting
        // inside the scheduler. No reference is published before all terrain writes finish.
        var chunk=Chunk.builder().levelProvider(level.getProvider()).emptyChunk(cx,cz);
        chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,cx,cz);
        BaseTerrain built=chunk::getBlockState;
        synchronized(testBaseTerrainCache) {
            BaseTerrain hit=testBaseTerrainCache.get(key); if(hit!=null) return hit;
            testBaseTerrainCache.put(key,built);
            if(testBaseTerrainCache.size()>16)testBaseTerrainCache.remove(testBaseTerrainCache.keySet().iterator().next());
            return built;
        }
    }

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
