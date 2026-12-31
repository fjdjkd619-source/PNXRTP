package org.powernukkitx.terra.crosschunk.finalize;

import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.terra.TerraGenerator;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PlacementProjection;
import org.powernukkitx.terra.crosschunk.journal.EntitySpawnIntent;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;
import org.powernukkitx.terra.crosschunk.physics.PhysicsIntentBatch;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxEntitySpawnIntentApplier;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityIntentApplier;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletionException;
import java.util.NavigableMap;

/** PNX 3.0.6 chunk adapter. It only ever mutates the already-loaded target chunk instance. */
public final class PnxChunkHandle implements ChunkFinalizationCoordinator.ChunkHandle {
    private final IChunk chunk;
    private PnxBlockEntityIntentApplier.Batch pendingBlockEntityRollback = PnxBlockEntityIntentApplier.Batch.empty();
    private PnxEntitySpawnIntentApplier.Batch pendingEntitySpawnBatch = new PnxEntitySpawnIntentApplier.Batch(List.of(), List.of());

    private final java.util.BitSet projectedBaseCells = new java.util.BitSet();
    private PnxDurableProjectionReadback.Proof diagnosticDurableProjection;
    private static final java.util.concurrent.atomic.AtomicLong READBACK_TIMES=new java.util.concurrent.atomic.AtomicLong();
    private int index(int x, int y, int z) {
        return Math.addExact(Math.multiplyExact(Math.subtractExact(y,chunk.getDimensionData().getMinHeight()),256),((x & 15) << 4) | (z & 15));
    }
    @Override public void rememberProjectedBaseWrites(List<org.powernukkitx.terra.crosschunk.journal.PlacementRecord> records) {
        projectedBaseCells.clear();
        diagnosticDurableProjection = null;
        // The bound immutable-base-v1 generator already provides exact Overworld
        // height and scoped stage admission. Verify its raw winners before every
        // first durable ACK in ordinary production, not just in diagnostics.
        Level level = chunk.getLevel();
        boolean boundImmutable = level != null && level.getGenerator() instanceof TerraGenerator terra
                && terra.usesScopedPlayerViewStages();
        if (requiresDurableProjectionReadback(boundImmutable, Boolean.getBoolean("pnxterra.testOnly.verifyDurableProjection"),
                Boolean.getBoolean("pnxterra.journal.heap.testOnlyAllowHeapOnly"))) {
            diagnosticDurableProjection = PnxDurableProjectionReadback.capture(position(),
                    chunk.getDimensionData().getMinHeight(),chunk.getDimensionData().getMaxHeight(),
                    PlacementProjection.resolve(records,position()));
            PnxDurableProjectionReadback.inspectMemory(diagnosticDurableProjection,chunk,"remember");
        }
        for (var record : records) for (var w : record.writes()) {
            if (w.layer()!=0 || (w.x()>>4)!=chunk.getX() || (w.z()>>4)!=chunk.getZ()) continue;
            if (w.y()<chunk.getDimensionData().getMinHeight() || w.y()>chunk.getDimensionData().getMaxHeight())
                throw new IllegalArgumentException("Projection write outside declared height");
            projectedBaseCells.set(index(w.x(),w.y(),w.z()));
        }
    }
    static boolean requiresDurableProjectionReadback(boolean boundImmutable, boolean diagnostic, boolean isolated) {
        if (diagnostic && !isolated)
            throw new IllegalStateException("Durable projection diagnostic requires explicit isolated test admission");
        return boundImmutable || diagnostic;
    }

    private static void requireCompatibleTile(org.powernukkitx.blockentity.BlockEntity tile, BlockState state) throws IOException {
        var block = state.toBlock();
        if (!(block instanceof org.powernukkitx.block.BlockEntityHolder<?> holder) || holder.getBlockEntityClass()==null
                || !holder.getBlockEntityClass().isInstance(tile))
            throw new IOException("Existing tile incompatible with winning base at "
                    + tile.getFloorX()+","+tile.getFloorY()+","+tile.getFloorZ()+"; refusing mutation/ack"
                    + " existingTileClass=" + tile.getClass().getName()
                    + " existingTileType=" + tile.getNbt().getString("id")
                    + " existingIntentHash=" + tile.getNbt().getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG)
                    + " winningBase=" + state.getIdentifier());
    }
    private void checkCurrentTouchedTiles() throws IOException {
        for (var tile : chunk.getBlockEntities().values()) {
            int x=tile.getFloorX(), y=tile.getFloorY(), z=tile.getFloorZ();
            if ((x>>4)!=chunk.getX() || (z>>4)!=chunk.getZ() || y<chunk.getDimensionData().getMinHeight() || y>chunk.getDimensionData().getMaxHeight()) continue;
            if (projectedBaseCells.get(index(x,y,z))) requireCompatibleTile(tile,chunk.getBlockState(x&15,y,z&15,0));
        }
    }

    public PnxChunkHandle(IChunk chunk) {
        this.chunk = java.util.Objects.requireNonNull(chunk, "chunk");
    }

    public IChunk chunk() { return chunk; }
    @Override public ChunkPos position() { return new ChunkPos(chunk.getX(), chunk.getZ()); }
    @Override public boolean isGenerationComplete() { return chunk.getGenerationState() == ChunkGenerationState.COMPLETE; }
    @Override public boolean isLoaded() { return chunk.isLoaded(); }
    @Override public boolean isGenerated() { return chunk.isGenerated(); }
    @Override public boolean isInitiated() { return chunk.isInitiated(); }

    @Override
    public void applyProjection(NavigableMap<PlacementProjection.Position, PlacementProjection.Winner> projection) throws IOException {
        List<DecodedWrite> decoded = new ArrayList<>(projection.size());
        for (var entry : projection.entrySet()) {
            PlacementProjection.Position pos = entry.getKey();
            if (!position().equals(ChunkPos.fromBlock(pos.x(), pos.z())))
                throw new IOException("Projection contains a write outside target chunk: " + pos);
            if (pos.y() < chunk.getDimensionData().getMinHeight() || pos.y() > chunk.getDimensionData().getMaxHeight())
                throw new IOException("Projection write is outside world height: " + pos);
            BlockState state = PnxBlockStateCodec.decode(entry.getValue().write().canonicalState());
            decoded.add(new DecodedWrite(pos.x() & 15, pos.y(), pos.z() & 15, pos.layer(), state));
        }
        // UnsafeChunk.setBlockState does not perform native stale-tile removal. Never delete
        // or recolor pre-existing actors: reject before any winning state is installed.
        for (var tile : chunk.getBlockEntities().values()) {
            var pos = new PlacementProjection.Position(tile.getFloorX(),tile.getFloorY(),tile.getFloorZ(),0);
            var expected = projection.get(pos);
            if (expected != null) {
                try {
                    requireCompatibleTile(tile,PnxBlockStateCodec.decode(expected.write().canonicalState()));
                } catch (IOException incompatible) {
                    throw new IOException(incompatible.getMessage()
                            + " currentBase=" + chunk.getBlockState(pos.x() & 15, pos.y(), pos.z() & 15, 0).getIdentifier()
                            + " winningPlacementId=" + expected.placementId(), incompatible);
                }
            }
        }
        // Decode and validate the entire projection before taking the chunk write lock.
        chunk.batchProcess(unsafe -> {
            for (DecodedWrite write : decoded) {
                unsafe.setBlockState(write.localX, write.y, write.localZ, write.state, write.layer);
            }
        });
        // PNX 3.0.6 batchProcess logs and swallows callback exceptions. Verify every write so a
        // partial batch can never receive a durable journal acknowledgement.
        for (DecodedWrite write : decoded) {
            if (!chunk.getBlockState(write.localX, write.y, write.localZ, write.layer).equals(write.state)) {
                throw new IOException("PNX chunk batch did not apply expected block state at "
                        + (chunk.getX() * 16 + write.localX) + "," + write.y + "," + (chunk.getZ() * 16 + write.localZ));
            }
        }
        if(org.powernukkitx.level.format.ProjectionMutationProbe.ENABLED&&chunk.getX()==17&&chunk.getZ()==4){
            var expected=new java.util.HashMap<Integer,BlockState>();int low=chunk.getDimensionData().getMinHeight();
            if(decoded.size()<=8192)for(var write:decoded)expected.put(org.powernukkitx.level.format.ProjectionMutationProbe.key(low,write.localX,write.y,write.localZ,write.layer),write.state);
            org.powernukkitx.level.format.ProjectionMutationProbe.register(chunk,expected);
        }
        chunk.recalculateHeightMap();
        chunk.setLightPopulated(false);
        chunk.setChanged();
        chunk.reObfuscateChunk();
    }

    @Override
    public void applyBlockEntityIntents(NavigableMap<PlacementProjection.Position, PlacementProjection.EntityWinner> intents)
            throws IOException {
        checkCurrentTouchedTiles();
        pendingBlockEntityRollback = PnxBlockEntityIntentApplier.apply(chunk, intents);
    }

    @Override
    public void rollbackBlockEntityIntents() {
        PnxBlockEntityIntentApplier.Batch rollback = pendingBlockEntityRollback;
        pendingBlockEntityRollback = PnxBlockEntityIntentApplier.Batch.empty();
        PnxBlockEntityIntentApplier.rollback(rollback);
    }

    @Override
    public void confirmBlockEntityIntents() {
        pendingBlockEntityRollback = PnxBlockEntityIntentApplier.Batch.empty();
    }

    /**
     * Queues PNX's native neighbour/block updates on the owning Level scheduler.
     * updateAround() reads the six adjacent positions through Level.getBlock(..., load=true),
     * so every cross-chunk neighbour is checked as already loaded before that API is called.
     * PnxCrossChunkFinalizer invokes this method through PnxLevelExecutor, serializing it with
     * the Level's chunk unload/generation lifecycle.
     */
    @Override
    public void applyPhysicsIntents(List<PhysicsIntent> intents) throws IOException {
        if (intents.isEmpty()) return;
        Level level = chunk.getLevel();
        if (level == null) throw new IOException("Target chunk has no owning Level");
        if (level.getChunkIfLoaded(chunk.getX(), chunk.getZ()) != chunk || !chunk.isLoaded()) {
            throw new IOException("Target chunk was unloaded before physics dispatch: " + position());
        }
        try {
            PhysicsIntentBatch.dispatch(intents, Runnable::run, position(), (x, y, z) -> {
                requireLoadedPhysicsNeighbours(level, x, y, z);
                // PNX queues both layers of the six neighbouring positions for its normal
                // Level tick loop. It does not synchronously mutate another chunk here.
                level.updateAround(x, y, z);
            }).join();
        } catch (CompletionException failure) {
            Throwable cause = failure.getCause();
            if (cause instanceof PhysicsIntentBatch.PhysicsDispatchException dispatch
                    && dispatch.getCause() instanceof IOException io) {
                throw io;
            }
            if (cause instanceof IOException io) throw io;
            throw new IOException("PNX physics dispatch failed for target " + position(), cause);
        } catch (IllegalArgumentException invalid) {
            throw new IOException("Invalid physics intent batch for target " + position(), invalid);
        }
    }

    private void requireLoadedPhysicsNeighbours(Level level, int x, int y, int z) throws IOException {
        int minHeight = chunk.getDimensionData().getMinHeight();
        int maxHeight = chunk.getDimensionData().getMaxHeight();
        int[][] offsets = {{1, 0, 0}, {-1, 0, 0}, {0, 0, 1}, {0, 0, -1}, {0, 1, 0}, {0, -1, 0}};
        for (int[] offset : offsets) {
            int neighbourY = y + offset[1];
            if (neighbourY < minHeight || neighbourY > maxHeight) continue;
            int neighbourX = x + offset[0];
            int neighbourZ = z + offset[2];
            ChunkPos neighbour = ChunkPos.fromBlock(neighbourX, neighbourZ);
            if (neighbour.equals(position())) continue;
            IChunk loaded = level.getChunkIfLoaded(neighbour.x(), neighbour.z());
            if (loaded == null || !loaded.isLoaded()) {
                throw new IOException("Physics intent at " + x + "," + y + "," + z
                        + " requires unloaded neighbour chunk " + neighbour
                        + "; refusing to force-load it");
            }
        }
    }

    @Override
    public void applyEntitySpawnIntents(List<EntitySpawnIntent> intents) throws IOException {
        pendingEntitySpawnBatch = PnxEntitySpawnIntentApplier.apply(chunk, intents);
        if (!pendingEntitySpawnBatch.created().isEmpty()) chunk.setChanged();
    }

    @Override
    public void rollbackEntitySpawnIntents() {
        PnxEntitySpawnIntentApplier.Batch rollback = pendingEntitySpawnBatch;
        pendingEntitySpawnBatch = new PnxEntitySpawnIntentApplier.Batch(List.of(), List.of());
        PnxEntitySpawnIntentApplier.rollback(rollback);
        if (!rollback.created().isEmpty()) chunk.setChanged();
    }

    @Override
    public void prepareEntitySpawnIntentsForSave() {
        PnxEntitySpawnIntentApplier.prepareForDurableSave(pendingEntitySpawnBatch);
        if (!pendingEntitySpawnBatch.created().isEmpty()) chunk.setChanged();
    }

    @Override
    public void confirmEntitySpawnIntents() {
        PnxEntitySpawnIntentApplier.Batch committed = pendingEntitySpawnBatch;
        PnxEntitySpawnIntentApplier.confirm(committed);
        pendingEntitySpawnBatch = new PnxEntitySpawnIntentApplier.Batch(List.of(), List.of());
    }

    @Override
    public void saveDurably() throws IOException {
        if (chunk.getGenerationState() != ChunkGenerationState.COMPLETE) {
            throw new IOException("Target chunk has not completed PNX generation: " + position()
                    + " state=" + chunk.getGenerationState());
        }
        checkCurrentTouchedTiles();
        if (chunk.getProvider() == null) throw new IOException("Target chunk has no storage provider");
        if (!(chunk.getProvider() instanceof LevelDBProvider provider)) {
            throw new IOException("Durable Terra finalization requires the pinned LevelDBProvider; refusing a non-durable fallback");
        }
        // Match PNX's save-race discipline: clear before serialization so a concurrent
        // mutation can re-mark the chunk dirty instead of being erased after the write.
        chunk.setChanged(false);
        try {
            // Bypass LevelDBProvider.saveChunk(): it deliberately uses sync(false) for autosaves.
            // The WAL acknowledgement must never precede a synchronous LevelDB write.
            PnxDurableProjectionReadback.inspectMemory(diagnosticDurableProjection,chunk,"before-save");
            long durableStart=System.nanoTime();provider.getStorage().writeChunkDurable(chunk);long durableDone=System.nanoTime();
            PnxDurableProjectionReadback.inspectMemory(diagnosticDurableProjection,chunk,"after-save");
            if(diagnosticDurableProjection != null){
                var reads=new org.iq80.leveldb.ReadOptions().verifyChecksums(true);
                PnxDurableProjectionReadback.verify(diagnosticDurableProjection,y -> provider.getStorage().getDb().get(
                        org.powernukkitx.level.util.LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(chunk.getX(),chunk.getZ(),y,chunk.getDimensionData()),reads));
                java.util.logging.Logger.getLogger(PnxChunkHandle.class.getName()).info(
                        "DURABLE_PREPHYSICS_PROJECTION_PASS "+position()+" cells="+diagnosticDurableProjection.cells()+" sha256="+diagnosticDurableProjection.sha256());
            }
            org.powernukkitx.level.format.ProjectionMutationProbe.release(chunk);
            long end=System.nanoTime();long sample=READBACK_TIMES.incrementAndGet();if(sample<=8||(sample&31L)==0)System.out.printf(java.util.Locale.ROOT,"P121_DURABLE_SAVE_TIMING n=%d x=%d z=%d storageMs=%.3f readbackMs=%.3f%n",sample,chunk.getX(),chunk.getZ(),(durableDone-durableStart)/1e6,(end-durableDone)/1e6);
        } catch (IOException failure) {
            PnxDurableProjectionReadback.inspectMemory(diagnosticDurableProjection,chunk,"after-failure");
            org.powernukkitx.level.format.ProjectionMutationProbe.release(chunk);
            chunk.setChanged(true);
            throw failure;
        }
    }

    private record DecodedWrite(int localX, int y, int localZ, int layer, BlockState state) {}
}
