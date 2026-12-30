package org.powernukkitx.level.generator.populator.normal;

import org.powernukkitx.level.Level;
import com.github.benmanes.caffeine.cache.Cache;
import com.github.benmanes.caffeine.cache.Caffeine;
import org.powernukkitx.level.generator.object.structures.jigsaw.JigsawStructure.PreparedPlan;
import org.powernukkitx.level.format.ChunkFinalizationState;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerateContext;
import org.powernukkitx.level.generator.Generator;
import org.powernukkitx.level.generator.object.structures.StructureHelper;
import org.powernukkitx.level.generator.object.structures.jigsaw.trialchambers.TrialChambersStructure;
import org.powernukkitx.level.generator.object.structures.utils.BoundingBox;
import org.powernukkitx.level.generator.object.structures.utils.NativeReservationGeometry;
import org.powernukkitx.level.generator.object.structures.utils.StructureAabbVolumes;
import org.powernukkitx.level.generator.populator.Populator;
import org.powernukkitx.level.generator.populator.PopulatorStructure;
import org.powernukkitx.level.generator.populator.placement.StructureRandomSpreadPlacement;
import org.powernukkitx.level.generator.populator.placement.StructurePlacement;
import org.powernukkitx.math.BlockVector3;
import org.powernukkitx.utils.random.RandomSourceProvider;
import org.powernukkitx.utils.random.Xoroshiro128;

import java.util.ArrayList;
import java.util.List;

public class TrialChambersPopulator extends Populator implements PopulatorStructure {

    public static final String NAME = "normal_trial_chambers";

    public static final StructurePlacement PLACEMENT = new StructureRandomSpreadPlacement(StructurePlacement.PlacementSettings.builder()
            .salt(94251327L)
            .minDistance(12)
            .maxDistance(34)
            .build(), StructureRandomSpreadPlacement.SpreadType.LINEAR);

    protected static final TrialChambersStructure TRIAL_CHAMBERS = new TrialChambersStructure();

    private static final String STRUCTURE_TYPE = "minecraft:trial_chambers";
    private static final int START_SEARCH_RADIUS = 8;
    private static final int MIN_START_Y = -40;
    private static final int MAX_START_Y = -20;

    private static final Cache<Generator,Cache<Long,PreparedPlan>> PLANS=Caffeine.newBuilder()
            .weakKeys().maximumSize(8).executor(Runnable::run).build();

    private static PreparedPlan createPlan(Level level,int cx,int cz) {
        Xoroshiro128 random=createStructureRandom(level.getSeed(),cx,cz);
        int y=getGenerationY(random);
        return TRIAL_CHAMBERS.prepareDetachedPlan(new StructureHelper(level,new BlockVector3(cx<<4,y,cz<<4)),random);
    }

    public static PreparedPlan preparedPlan(Level level,Generator generator,int cx,int cz) {
        if(level.getGenerator()!=generator) throw new IllegalArgumentException("native trial plan generator/world mismatch");
        var byOrigin=PLANS.get(generator,unused->Caffeine.newBuilder().maximumWeight(32768)
                .weigher((Long key,PreparedPlan value)->8+value.pieceCount()).executor(Runnable::run).build());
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

        for (int startChunkX = chunkX - START_SEARCH_RADIUS; startChunkX <= chunkX + START_SEARCH_RADIUS; startChunkX++) {
            for (int startChunkZ = chunkZ - START_SEARCH_RADIUS; startChunkZ <= chunkZ + START_SEARCH_RADIUS; startChunkZ++) {
                if (!PLACEMENT.canGenerate(seed, random, startChunkX, startChunkZ, 0)) {
                    continue;
                }

                final int originChunkX = startChunkX;
                final int originChunkZ = startChunkZ;
                List<BoundingBox> pieceBounds = context.getGenerator().getStructureBoundsCache().getOrCreate(
                        TrialChambersStructure.class,
                        originChunkX,
                        originChunkZ,
                        () -> createPieceBounds(level, originChunkX, originChunkZ)
                );
                if (pieceBounds.size() > 0) {
                    aabbStructures.add(StructureAabbVolumes.DynamicStructure.fromPieces(pieceBounds));
                }

                if (context.getGenerator().usesScopedPlayerViewStages()) {
                    int minX=chunkX<<4,minZ=chunkZ<<4;
                    if (pieceBounds.stream().anyMatch(b->b.x0<=minX+15 && b.x1>=minX && b.z0<=minZ+15 && b.z1>=minZ)) {
                        if (chunk.getFinalizationState()!=ChunkFinalizationState.NEEDS_POPULATION)
                            throw new IllegalStateException("trial target must have generated terrain before applying");
                        var plan=preparedPlan(level,context.getGenerator(),originChunkX,originChunkZ);
                        TRIAL_CHAMBERS.prepareTrialTarget(level,plan,chunkX,chunkZ).applySubChunkUpdate();
                    }
                } else if (originChunkX == chunkX && originChunkZ == chunkZ) {
                    placeStructure(level, originChunkX, originChunkZ);
                }
            }
        }

        StructureAabbVolumes.replaceDynamic(chunk, STRUCTURE_TYPE, aabbStructures);
    }

    /** Detached, deterministic piece reservation for an actual native trial-chamber
     * target chunk. Same candidate radius, spread, seed, piece planner and existing
     * generator cache as the ordinary native populator. Never place a structure or
     * request a live chunk. Return copies, not mutable cached BoundingBoxes. */
    public static List<BoundingBox> protectedPieceBounds(Level level, Generator generator, int chunkX, int chunkZ) {
        NativeReservationGeometry.requireSafeChunk(chunkX,chunkZ,START_SEARCH_RADIUS);
        long seed=level.getSeed();
        var result=new ArrayList<BoundingBox>();
        var random=new Xoroshiro128(seed);
        int minX=chunkX<<4,minZ=chunkZ<<4;
        for(int startX=chunkX-START_SEARCH_RADIUS;startX<=chunkX+START_SEARCH_RADIUS;startX++){
            for(int startZ=chunkZ-START_SEARCH_RADIUS;startZ<=chunkZ+START_SEARCH_RADIUS;startZ++){
                if(!PLACEMENT.canGenerate(seed,random,startX,startZ,0))continue;
                final int ox=startX,oz=startZ;
                var pieces=generator.getStructureBoundsCache().getOrCreate(TrialChambersStructure.class,ox,oz,()->createPieceBounds(level,ox,oz));
                for(var box:pieces)if(box.x0<=minX+15&&box.x1>=minX&&box.z0<=minZ+15&&box.z1>=minZ)result.add(new BoundingBox(box));
            }
        }
        return List.copyOf(result);
    }

    private static List<BoundingBox> createPieceBounds(Level level, int chunkX, int chunkZ) {
        Xoroshiro128 random = createStructureRandom(level.getSeed(), chunkX, chunkZ);
        int originY = getGenerationY(random);
        StructureHelper helper = new StructureHelper(level, new BlockVector3(chunkX << 4, originY, chunkZ << 4));
        return TRIAL_CHAMBERS.collectPieceBounds(helper, random);
    }

    private static void placeStructure(Level level, int chunkX, int chunkZ) {
        Xoroshiro128 random = createStructureRandom(level.getSeed(), chunkX, chunkZ);
        int originY = getGenerationY(random);
        StructureHelper helper = new StructureHelper(level, new BlockVector3(chunkX << 4, originY, chunkZ << 4));
        TRIAL_CHAMBERS.place(helper, random);
    }

    private static Xoroshiro128 createStructureRandom(long seed, int chunkX, int chunkZ) {
        Xoroshiro128 random = new Xoroshiro128(seed);
        long xMultiplier = random.nextLong() | 1L;
        long zMultiplier = random.nextLong() | 1L;
        return random.setSeed(((long) chunkX * xMultiplier + (long) chunkZ * zMultiplier) ^ seed);
    }

    private static int getGenerationY(RandomSourceProvider random) {
        return MIN_START_Y + random.nextBoundedInt(MAX_START_Y - MIN_START_Y);
    }

    @Override
    public String name() {
        return NAME;
    }
}
