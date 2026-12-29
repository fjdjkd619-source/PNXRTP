package org.powernukkitx.terra.crosschunk.finalize;

import org.powernukkitx.Server;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator.Prepared;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;
import org.powernukkitx.terra.crosschunk.runtime.PnxLevelExecutor;

import java.io.IOException;
import static org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler.journalOperation;
import static org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler.journalRead;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import java.util.concurrent.CompletableFuture;

/** PNX-facing async two-phase finalization. No blocking wait and no force-loading. */
public final class PnxCrossChunkFinalizer {
    private static final Logger LOGGER = LoggerFactory.getLogger(PnxCrossChunkFinalizer.class);

    // Stored in PNX's existing per-chunk extra data with the same LevelDB batch as the blocks.
    // It is evidence of projection only. It is never a substitute for the WAL acknowledgement.
    private static final String PROJECTION = "pnxterra:projection-v1";

    private PnxCrossChunkFinalizer() {}

    public static CompletableFuture<Void> projectTarget(PnxGenerationJournalRuntime runtime, Level level,
                                                         IChunk generatingChunk) {
        ChunkPos target = new ChunkPos(generatingChunk.getX(), generatingChunk.getZ());
        return runtime.activateTarget(target).thenRunAsync(() -> runtime.projectWhileOpen(() -> {
            ChunkFinalizationCoordinator<PnxChunkHandle> coordinator = new ChunkFinalizationCoordinator<>(
                    runtime.worldKey(), runtime.journal(), Runnable::run);
            String digest = coordinator.projectForLighting(target, () -> loadedHandle(level, target, generatingChunk));
            generatingChunk.getExtraData().putString(PROJECTION, digest);
        }), Server.getInstance().getComputeThreadPool());
    }

    /** Only the chunk being lit reaches this hook. Its neighbours remain passive at NEEDS_LIGHTING. */
    public static CompletableFuture<Void> afterLighting(PnxGenerationJournalRuntime runtime, Level level, IChunk chunk) {
        // Pre-existing worlds may have chunks without a projection marker. Never regenerate over them.
        if (!chunk.getExtraData().contains(PROJECTION)) return CompletableFuture.completedFuture(null);
        String digest = chunk.getExtraData().getString(PROJECTION);
        ChunkPos target = new ChunkPos(chunk.getX(), chunk.getZ());
        try {
            runtime.scheduler().ensureHealthy();
            if (!journalRead(runtime.journal(), () -> runtime.journal().isAnchorCompleted(runtime.worldKey(), target)))
                return CompletableFuture.failedFuture(new IllegalStateException("Projection without durable anchor " + target));
            if (journalRead(runtime.journal(), () -> runtime.journal().isChunkApplied(runtime.worldKey(), target, digest)))
                return CompletableFuture.completedFuture(null);
        } catch (RuntimeException failure) {
            runtime.scheduler().observeFailure(failure);
            return CompletableFuture.failedFuture(failure);
        }
        // Prepare only. The Core's post-storage-COMPLETE hook owns publication.
        return prepareTarget(runtime, level, chunk, target, digest);
    }

    private static CompletableFuture<Void> prepareTarget(PnxGenerationJournalRuntime runtime, Level level,
                                                           IChunk generatingChunk, ChunkPos target, String digest) {
        Prepared<PnxChunkHandle> retained = runtime.getPendingFinalization(target);
        if (retained != null) {
            if (retained.chunk().chunk() != generatingChunk) {
                return CompletableFuture.failedFuture(new IllegalStateException(
                        "Pending finalization belongs to a replaced chunk instance: " + target));
            }
            final String currentDigest;
            try {
                currentDigest = journalOperation(runtime.journal(), () -> runtime.journal().placementDigestFor(target));
            } catch (IOException | RuntimeException failure) {
                runtime.scheduler().observeFailure(failure);
                return CompletableFuture.failedFuture(failure);
            }
            if (!currentDigest.equals(retained.digest())) {
                // A new anchor placement invalidated the prepared projection. Drop only this
                // stale handle; the complete target operation is then prepared again.
                if (!runtime.discardStaleFinalization(target, retained)
                        && runtime.<PnxChunkHandle>getPendingFinalization(target) == retained) {
                    return CompletableFuture.failedFuture(new IllegalStateException(
                            "Stale target finalization is still pending while persistence or shutdown prevents invalidation: " + target));
                }
            }
        }
        return runtime.startTargetFinalization(target, () -> {
            Prepared<PnxChunkHandle> current = runtime.getPendingFinalization(target);
            if (current != null) return CompletableFuture.completedFuture(null);
            ChunkFinalizationCoordinator<PnxChunkHandle> coordinator = new ChunkFinalizationCoordinator<>(
                    runtime.worldKey(), runtime.journal(), Runnable::run, PnxLevelExecutor.forLevel(level));
            return coordinator.prepareProjected(target, () -> loadedHandle(level, target, generatingChunk), digest)
                    .thenAccept(prepared -> {
                        runtime.putPendingFinalization(target, prepared);
                        LOGGER.info("[PNX-Terra] Cross-chunk target prepared chunk={}", target);
                    });
        });
    }

    public static void persistTarget(PnxGenerationJournalRuntime runtime, Level level, IChunk generatingChunk) throws IOException {
        ChunkPos target = new ChunkPos(generatingChunk.getX(), generatingChunk.getZ());
        Prepared<PnxChunkHandle> prepared = runtime.getPendingFinalization(target);
        if (prepared == null) throw new IOException("Missing prepared cross-chunk finalization for " + target);
        ChunkFinalizationCoordinator<PnxChunkHandle> coordinator = new ChunkFinalizationCoordinator<>(
                runtime.worldKey(), runtime.journal(), Runnable::run);
        // Reuse the exact handle mutated during prepare. Creating a new PnxChunkHandle
        // around the same IChunk would fail the coordinator's handle identity check.
        // Still verify that the very same backing IChunk remains loaded in this Level.
        runtime.beginTargetPersistence(target, prepared);
        try {
            coordinator.persist(prepared, () -> {
                PnxChunkHandle preparedHandle = prepared.chunk();
                IChunk loaded = level.getChunkIfLoaded(target.x(), target.z());
                return loaded == preparedHandle.chunk() && loaded == generatingChunk
                        ? preparedHandle : null;
            });
            // Clear operation ownership only after save and durable WAL acknowledgement.
            if(!runtime.clearPendingFinalization(target, prepared))
                throw new IOException("Durably persisted target lost exact pending ownership: "+target);
            LOGGER.info("[PNX-Terra] Cross-chunk target persisted chunk={}", target);
        } catch (IOException | RuntimeException failure) {
            runtime.reportJournalFailure(failure);
            throw failure;
        } finally {
            runtime.endTargetPersistence(target);
        }
    }

    /** Core has entered storage COMPLETE but has NOT exposed availability or completed public waiters.
     * Never request our own COMPLETE future: that future is gated on this durable operation. */
    public static CompletableFuture<Void> publishAfterStorageComplete(PnxGenerationJournalRuntime runtime,
                                                                      Level level, IChunk chunk) {
        if (!chunk.getExtraData().contains(PROJECTION)) return CompletableFuture.completedFuture(null);
        ChunkPos target = new ChunkPos(chunk.getX(), chunk.getZ());
        String digest = chunk.getExtraData().getString(PROJECTION);
        try {
            runtime.scheduler().ensureHealthy();
            if (journalRead(runtime.journal(), () -> runtime.journal().isChunkApplied(runtime.worldKey(), target, digest)))
                return CompletableFuture.completedFuture(null);
            var fixture=runtime.fixtureGroupPublication();
            if(fixture!=null){var offered=fixture.offer(chunk);if(offered!=null)return offered;}
            if (!runtime.scheduleTargetPersistence(target))
                return CompletableFuture.failedFuture(new IOException("No exclusive prepared target for durable publication: " + target));
        } catch (RuntimeException failure) {
            runtime.scheduler().observeFailure(failure);
            return CompletableFuture.failedFuture(failure);
        }
        var result = new CompletableFuture<Void>();
        try {
            PnxLevelExecutor.forLevel(level).execute(() -> {
                Throwable failure = null;
                try {
                    persistTarget(runtime, level, chunk);
                } catch (Throwable problem) {
                    failure = problem;
                    LOGGER.error("[PNX-Terra] Durable target persistence failed chunk={}", target, problem);
                } finally {
                    runtime.clearScheduledTargetPersistence(target);
                }
                // Completion happens only after save+WAL acknowledgement and owner release.
                if (failure == null) result.complete(null);
                else result.completeExceptionally(failure);
            });
        } catch (Throwable schedulingFailure) {
            runtime.clearScheduledTargetPersistence(target);
            result.completeExceptionally(schedulingFailure);
        }
        return result;
    }

    private static PnxChunkHandle loadedHandle(Level level, ChunkPos target, IChunk expected) {
        IChunk loaded = level.getChunkIfLoaded(target.x(), target.z());
        if (loaded == null || loaded != expected) return null;
        return new PnxChunkHandle(loaded);
    }

}
