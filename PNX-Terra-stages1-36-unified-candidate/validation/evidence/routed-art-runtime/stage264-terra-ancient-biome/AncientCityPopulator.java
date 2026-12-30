package org.powernukkitx.level.generator.populator.normal;

import org.powernukkitx.level.Level;
import com.github.benmanes.caffeine.cache.Cache;
import com.github.benmanes.caffeine.cache.Caffeine;
import org.powernukkitx.level.generator.object.structures.jigsaw.JigsawStructure.PreparedPlan;
import org.powernukkitx.level.generator.object.structures.jigsaw.Beardifier;
import org.powernukkitx.level.format.ChunkFinalizationState;
import org.powernukkitx.level.biome.BiomeID;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerateContext;
import org.powernukkitx.level.generator.Generator;
import org.powernukkitx.level.generator.object.structures.utils.NativeReservationGeometry;
import org.powernukkitx.level.generator.biome.BiomePicker;
import org.powernukkitx.level.generator.biome.OverworldBiomePicker;
import org.powernukkitx.level.generator.object.structures.StructureHelper;
import org.powernukkitx.level.generator.object.structures.jigsaw.ancientcity.AncientCityStructure;
import org.powernukkitx.level.generator.object.structures.utils.BoundingBox;
import org.powernukkitx.level.generator.object.structures.utils.StructureAabbVolumes;
import org.powernukkitx.level.generator.populator.Populator;
import org.powernukkitx.level.generator.populator.PopulatorStructure;
import org.powernukkitx.level.generator.populator.placement.StructureRandomSpreadPlacement;
import org.powernukkitx.level.generator.populator.placement.StructurePlacement;
import org.powernukkitx.math.BlockVector3;

import org.powernukkitx.utils.random.Xoroshiro128;

import java.util.ArrayList;
import java.util.List;

public class AncientCityPopulator extends Populator implements PopulatorStructure {
    public static final String NAME = "normal_ancient_city";
    private static final String STRUCTURE_TYPE = "minecraft:ancient_city";
    private static final int START_SEARCH_RADIUS = 9;
    private static final int PLACEMENT_BIOME_Y = -27;
    private static final int GENERATION_Y = -51;

    public static final StructureRandomSpreadPlacement PLACEMENT = new StructureRandomSpreadPlacement(
            StructurePlacement.PlacementSettings.builder()
                    .salt(0x01327220L)
                    .minDistance(8)
                    .maxDistance(24)
                    .biomeSampleY(PLACEMENT_BIOME_Y)
                    .isBiomeValid(biome -> biome == BiomeID.DEEP_DARK)
                    .build(), StructureRandomSpreadPlacement.SpreadType.TRIANGULAR) {
        @Override
        protected boolean isValidBiome(BiomePicker<?> biomePicker, int chunkX, int chunkZ) {
            if (biomePicker instanceof OverworldBiomePicker overworldBiomePicker)
                return isDeepDarkPlacementBiome(overworldBiomePicker,chunkX,chunkZ);
            // Terra and other custom generators present their actual vertical
            // provider through BiomePicker, not the vanilla implementation.
            // Preserve the exact native vanilla path; for a custom provider ask
            // the same world location and deep-dark ID, never pretend vanilla terrain.
            return biomePicker!=null&&biomePicker.pick((chunkX<<4)+7,PLACEMENT_BIOME_Y,(chunkZ<<4)+7).getBiomeId()==BiomeID.DEEP_DARK;
        }
    };

    private static boolean isDeepDarkPlacementBiome(OverworldBiomePicker biomePicker, int chunkX, int chunkZ) {
        int x = (chunkX << 4) + 7;
        int z = (chunkZ << 4) + 7;
        int surfaceY = biomePicker.predictSurfaceHeight(x, z);
        return biomePicker.pickRaw(x, PLACEMENT_BIOME_Y, z)
                .correct(PLACEMENT_BIOME_Y - surfaceY)
                .getBiomeId() == BiomeID.DEEP_DARK;
    }

    protected static final AncientCityStructure ANCIENT_CITY = new AncientCityStructure();

    private static final Cache<Generator,Cache<Long,PreparedPlan>> PLANS=Caffeine.newBuilder()
            .weakKeys().maximumSize(8).executor(Runnable::run).build();

    private static PreparedPlan createPlan(Level level,int cx,int cz) {
        var random=PLACEMENT.createPostSpreadRandom(level.getSeed(),cx,cz);
        return ANCIENT_CITY.prepareDetachedPlan(new StructureHelper(level,new BlockVector3(cx<<4,GENERATION_Y,cz<<4)),random);
    }

    public static PreparedPlan preparedPlan(Level level,Generator generator,int cx,int cz) {
        if(level.getGenerator()!=generator) throw new IllegalArgumentException("native ancient plan generator/world mismatch");
        var byOrigin=PLANS.get(generator,unused->Caffeine.newBuilder().maximumWeight(32768)
                .weigher((Long key,PreparedPlan value)->8+2*value.pieceCount()).executor(Runnable::run).build());
        return byOrigin.get(Level.chunkHash(cx,cz),unused->createPlan(level,cx,cz));
    }

    @Override
    public void apply(ChunkGenerateContext context) {
        if(!shouldGenerateStructures(context)) return;

        IChunk chunk = context.getChunk();
        if (!chunk.isOverWorld()) {
            return;
        }

        int chunkX = chunk.getX();
        int chunkZ = chunk.getZ();
        Level level = chunk.getLevel();
        long seed = level.getSeed();
        List<StructureAabbVolumes.DynamicStructure> aabbStructures = new ArrayList<>();
        // The clipped terrain kernel reaches at most one more chunk beyond any
        // origin considered by the native piece search.
        int radius=START_SEARCH_RADIUS+(context.getGenerator().usesScopedPlayerViewStages()?1:0);
        NativeReservationGeometry.requireSafeChunk(chunkX,chunkZ,radius);
        for (int startChunkX = chunkX - radius; startChunkX <= chunkX + radius; startChunkX++) {
            for (int startChunkZ = chunkZ - radius; startChunkZ <= chunkZ + radius; startChunkZ++) {
                if (!PLACEMENT.canGenerate(seed, random, startChunkX, startChunkZ, level.getBiomePicker())) {
                    continue;
                }

                final int originChunkX = startChunkX;
                final int originChunkZ = startChunkZ;
                PreparedPlan plan=context.getGenerator().usesScopedPlayerViewStages()
                        ? preparedPlan(level,context.getGenerator(),originChunkX,originChunkZ):null;
                List<BoundingBox> pieceBounds = plan!=null?plan.bounds():context.getGenerator().getStructureBoundsCache().getOrCreate(
                        AncientCityStructure.class, originChunkX, originChunkZ,
                        () -> createPieceBounds(level, originChunkX, originChunkZ));
                if (pieceBounds.size() > 0) {
                    aabbStructures.add(StructureAabbVolumes.DynamicStructure.fromPieces(pieceBounds));
                }

                if (plan!=null) {
                    if (plan.touchesTarget(chunkX,chunkZ,Beardifier.KERNEL_RADIUS)) {
                        if (chunk.getFinalizationState()!=ChunkFinalizationState.NEEDS_POPULATION)
                            throw new IllegalStateException("ancient city target must have generated terrain");
                        ANCIENT_CITY.prepareAncientTarget(level,plan,chunkX,chunkZ).applySubChunkUpdate();
                    }
                } else if (originChunkX==chunkX && originChunkZ==chunkZ) {
                    placeStructure(level,originChunkX,originChunkZ);
                }
            }
        }

        StructureAabbVolumes.replaceDynamic(chunk, STRUCTURE_TYPE, aabbStructures);
    }

    /** Detached deterministic candidate geometry; no placement, live chunk load or mutable start cache. */
    public static List<BoundingBox> protectedPieceBounds(Level level,Generator generator,int chunkX,int chunkZ) {
        int radius=START_SEARCH_RADIUS+(generator.usesScopedPlayerViewStages()?1:0);
        NativeReservationGeometry.requireSafeChunk(chunkX,chunkZ,radius);
        long seed=level.getSeed();var random=new Xoroshiro128(seed);
        var result=new ArrayList<BoundingBox>();
        for(int sx=chunkX-radius;sx<=chunkX+radius;sx++){
            for(int sz=chunkZ-radius;sz<=chunkZ+radius;sz++){
                if(!(PLACEMENT.canGenerate(seed, random, sx, sz, level.getBiomePicker())))continue;
                final int ox=sx,oz=sz;
                var pieces=generator.usesScopedPlayerViewStages()?preparedPlan(level,generator,ox,oz).bounds():generator.getStructureBoundsCache().getOrCreate(AncientCityStructure.class,ox,oz,()->createPieceBounds(level,ox,oz));
                NativeReservationGeometry.copyIntersecting(result,pieces,chunkX,chunkZ);
            }
        }
        return List.copyOf(result);
    }

    private static List<BoundingBox> createPieceBounds(Level level, int chunkX, int chunkZ) {
        var random = PLACEMENT.createPostSpreadRandom(level.getSeed(), chunkX, chunkZ);
        StructureHelper helper = new StructureHelper(level, new BlockVector3(chunkX << 4, GENERATION_Y, chunkZ << 4));
        return ANCIENT_CITY.collectPieceBounds(helper, random);
    }

    private static void placeStructure(Level level, int chunkX, int chunkZ) {
        var random = PLACEMENT.createPostSpreadRandom(level.getSeed(), chunkX, chunkZ);
        StructureHelper helper = new StructureHelper(level, new BlockVector3(chunkX << 4, GENERATION_Y, chunkZ << 4));
        ANCIENT_CITY.place(helper, random);
    }

    @Override
    public String name() {
        return NAME;
    }
}
