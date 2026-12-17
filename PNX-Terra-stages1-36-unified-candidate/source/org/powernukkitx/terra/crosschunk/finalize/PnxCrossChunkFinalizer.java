package org.powernukkitx.terra.crosschunk.finalize;

import org.powernukkitx.Server;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator.Prepared;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;
import org.powernukkitx.terra.crosschunk.runtime.PnxLevelExecutor;
import org.powernukkitx.level.generator.ChunkGenerationState;

import java.io.IOException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import java.util.concurrent.CompletableFuture;

/** PNX-facing async two-phase finalization. No blocking wait and no force-loading. */
public final class PnxCrossChunkFinalizer {
    private static final Logger LOGGER = LoggerFactory.getLogger(PnxCrossChunkFinalizer.class);

    private PnxCrossChunkFinalizer() {}

    public static CompletableFuture<Void> applyTarget(PnxGenerationJournalRuntime runtime, Level level, IChunk generatingChunk) {
        ChunkPos target = new ChunkPos(generatingChunk.getX(), generatingChunk.getZ());
        Prepared<PnxChunkHandle> retained = runtime.getPendingFinalization(target);
        if (retained != null) {
            if (retained.chunk().chunk() != generatingChunk) {
                return CompletableFuture.failedFuture(new IllegalStateException(
                        "Pending finalization belongs to a replaced chunk instance: " + target));
            }
            final String currentDigest;
            try {
                currentDigest = runtime.journal().placementDigestFor(target);
            } catch (IOException failure) {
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
                    runtime.worldKey(), runtime.journal(), Server.getInstance().getComputeThreadPool(),
                    PnxLevelExecutor.forLevel(level));
            return coordinator.prepare(target, runtime.activateTarget(target),
                            () -> loadedHandle(level, target, generatingChunk))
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
            runtime.clearPendingFinalization(target, prepared);
            LOGGER.info("[PNX-Terra] Cross-chunk target persisted chunk={}", target);
        } finally {
            runtime.endTargetPersistence(target);
        }
    }

    /** Defers the durable acknowledgement until PNX has transitioned this chunk to COMPLETE. */
    public static void persistTargetAfterGeneration(PnxGenerationJournalRuntime runtime, Level level, IChunk generatingChunk) {
        ChunkPos target = new ChunkPos(generatingChunk.getX(), generatingChunk.getZ());
        if (!runtime.scheduleTargetPersistence(target)) return;
        level.requestChunkGenerationToState(target.x(), target.z(), ChunkGenerationState.COMPLETE)
                .whenComplete((completed, generationFailure) -> {
                    if (generationFailure != null) {
                        runtime.clearScheduledTargetPersistence(target);
                        LOGGER.error("[PNX-Terra] Chunk generation failed before durable target persistence chunk={}",
                                target, generationFailure);
                        return;
                    }
                    try {
                        PnxLevelExecutor.forLevel(level).execute(() -> {
                            try {
                                persistTarget(runtime, level, completed);
                            } catch (IOException failure) {
                                LOGGER.error("[PNX-Terra] Durable target persistence failed chunk={}", target, failure);
                            } finally {
                                runtime.clearScheduledTargetPersistence(target);
                            }
                        });
                    } catch (RuntimeException schedulingFailure) {
                        runtime.clearScheduledTargetPersistence(target);
                        LOGGER.error("[PNX-Terra] Could not schedule durable target persistence chunk={}",
                                target, schedulingFailure);
                    }
                });
    }

    private static PnxChunkHandle loadedHandle(Level level, ChunkPos target, IChunk expected) {
        IChunk loaded = level.getChunkIfLoaded(target.x(), target.z());
        if (loaded == null || loaded != expected) return null;
        return new PnxChunkHandle(loaded);
    }

}
