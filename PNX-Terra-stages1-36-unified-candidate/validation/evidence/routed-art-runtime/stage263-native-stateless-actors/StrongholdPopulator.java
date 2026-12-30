package org.powernukkitx.level.generator.populator.normal;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerateContext;
import org.powernukkitx.level.generator.Generator;
import org.powernukkitx.level.generator.object.structures.utils.NativeReservationGeometry;
import org.powernukkitx.level.generator.object.BlockManager;
import org.powernukkitx.level.generator.object.structures.StrongholdPieces;
import org.powernukkitx.level.generator.object.structures.utils.BoundingBox;
import org.powernukkitx.level.generator.object.structures.utils.StructureAabbVolumes;
import org.powernukkitx.level.generator.object.structures.utils.StructurePiece;
import org.powernukkitx.level.generator.object.structures.utils.StructureStart;
import org.powernukkitx.level.generator.populator.Populator;
import org.powernukkitx.level.generator.populator.PopulatorStructure;
import org.powernukkitx.level.generator.populator.placement.StrongholdPlacement;

import org.powernukkitx.utils.random.Xoroshiro128;

import java.util.ArrayList;
import java.util.List;

public class StrongholdPopulator extends Populator implements PopulatorStructure {

    public static final String NAME = "normal_stronghold";

    public static final StrongholdPlacement PLACEMENT = new StrongholdPlacement(VillagePopulator.PLACEMENT);

    private static final int START_SEARCH_RADIUS = 8;

    @Override
    public void apply(ChunkGenerateContext context) {
        if(!shouldGenerateStructures(context)) return;

        IChunk chunk = context.getChunk();
        int chunkX = chunk.getX();
        int chunkZ = chunk.getZ();
        Level level = chunk.getLevel();
        if (!chunk.isOverWorld()) return;

        long seed = level.getSeed();
        BlockManager object = new BlockManager(level);
        BoundingBox chunkBounds = new BoundingBox(chunkX << 4, chunkZ << 4, (chunkX << 4) + 15, (chunkZ << 4) + 15);
        boolean bound=context.getGenerator().usesScopedPlayerViewStages();
        // The registry Populator instance is shared; a target must not advance another target's RNG.
        Xoroshiro128 targetRandom=bound?new Xoroshiro128(seed):random;
        targetRandom.setSeed(seed);
        List<StructureAabbVolumes.DynamicStructure> aabbStructures = new ArrayList<>();

        for (int startChunkX = chunkX - START_SEARCH_RADIUS; startChunkX <= chunkX + START_SEARCH_RADIUS; startChunkX++) {
            for (int startChunkZ = chunkZ - START_SEARCH_RADIUS; startChunkZ <= chunkZ + START_SEARCH_RADIUS; startChunkZ++) {
                if (!PLACEMENT.canGenerate(seed, targetRandom, startChunkX, startChunkZ, level.getBiomePicker())) {
                    continue;
                }

                final int originChunkX = startChunkX;
                final int originChunkZ = startChunkZ;
                var startCache=context.getGenerator().getStructureStartCache();
                StrongholdStart start = bound
                        ? startCache.getOrCreateStateless(StrongholdStart.class,originChunkX,originChunkZ,()->createStart(level,originChunkX,originChunkZ))
                        : startCache.getOrCreate(StrongholdStart.class,originChunkX,originChunkZ,()->createStart(level,originChunkX,originChunkZ));
                if (start.isValid() && start.getBoundingBox().intersects(chunkBounds)) {
                    start.postProcessPieces(object, targetRandom, chunkBounds, chunkX, chunkZ);
                    aabbStructures.add(StructureAabbVolumes.DynamicStructure.fromStart(start));
                }
            }
        }

        StructureAabbVolumes.replaceDynamic(chunk, "minecraft:stronghold", aabbStructures);
        queueObject(chunk, object);
    }

    /** Detached deterministic candidate geometry; no placement, live chunk load or mutable start cache. */
    public static List<BoundingBox> protectedPieceBounds(Level level,Generator generator,int chunkX,int chunkZ) {
        NativeReservationGeometry.requireSafeChunk(chunkX,chunkZ,START_SEARCH_RADIUS);
        long seed=level.getSeed();var random=new Xoroshiro128(seed);
        var result=new ArrayList<BoundingBox>();
        for(int sx=chunkX-START_SEARCH_RADIUS;sx<=chunkX+START_SEARCH_RADIUS;sx++){
            for(int sz=chunkZ-START_SEARCH_RADIUS;sz<=chunkZ+START_SEARCH_RADIUS;sz++){
                if(!(PLACEMENT.canGenerate(seed, random, sx, sz, level.getBiomePicker())))continue;
                final int ox=sx,oz=sz;
                var pieces=generator.getStructureBoundsCache().getOrCreate(StrongholdPopulator.class,ox,oz,()->NativeReservationGeometry.snapshot(createStart(level,ox,oz)));
                NativeReservationGeometry.copyIntersecting(result,pieces,chunkX,chunkZ);
            }
        }
        return List.copyOf(result);
    }

    private static StrongholdStart createStart(Level level, int chunkX, int chunkZ) {
        BlockManager manager = new BlockManager(level);
        StrongholdStart start = new StrongholdStart(manager, chunkX, chunkZ);
        start.generatePieces(manager, chunkX, chunkZ);
        return start;
    }

    public static class StrongholdStart extends StructureStart {

        public StrongholdStart(BlockManager level, int chunkX, int chunkZ) {
            super(level, chunkX, chunkZ);
        }

        @Override
        public void generatePieces(BlockManager level, int chunkX, int chunkZ) {
            synchronized (StrongholdPieces.getLock()) {
                int count = 0;
                long seed = level.getSeed();
                StrongholdPieces.StartPiece start;

                do {
                    this.pieces.clear();
                    this.boundingBox = BoundingBox.getUnknownBox();
                    this.random.setSeed(seed + count++);
                    this.random.setSeed((long) chunkX * this.random.nextInt() ^ (long) chunkZ * this.random.nextInt() ^ level.getSeed());
                    StrongholdPieces.resetPieces();

                    start = new StrongholdPieces.StartPiece(this.random, (chunkX << 4) + 2, (chunkZ << 4) + 2);
                    this.pieces.add(start);
                    start.addChildren(start, this.pieces, this.random);

                    List<StructurePiece> children = start.pendingChildren;
                    while (!children.isEmpty()) {
                        children.remove(this.random.nextInt(children.size()))
                                .addChildren(start, this.pieces, this.random);
                    }

                    this.calculateBoundingBox();
                    this.moveBelowSeaLevel(this.random, 10);
                } while (this.pieces.isEmpty() || start.portalRoomPiece == null);
            }
        }

        @Override //\\ StrongholdStart::getType(void) // 5
        public String getType() {
            return "minecraft:stronghold";
        }
    }

    @Override
    public String name() {
        return NAME;
    }
}
