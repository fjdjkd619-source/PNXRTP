package org.powernukkitx.terra.crosschunk.finalize;

import org.powernukkitx.Server;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator.Prepared;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PlacementDigest;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;
import org.powernukkitx.terra.crosschunk.runtime.PnxLevelExecutor;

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
        return runtime.startTargetFinalization(target, () -> {
            Prepared<PnxChunkHandle> retained = runtime.getPendingFinalization(target);
            if (retained != null) {
                if (retained.chunk().chunk() != generatingChunk) {
                    return CompletableFuture.failedFuture(new IllegalStateException(
                            "Pending finalization belongs to a replaced chunk instance: " + target));
                }
                String currentDigest = PlacementDigest.compute(runtime.journal().placementsFor(target), target);
                if (currentDigest.equals(retained.digest())) {
                    // A previous attempt already prepared this exact chunk. In particular, keep
                    // this handle after a save failure so the persist stage can retry without
                    // applying block entities, entity spawns or physics a second time.
                    return CompletableFuture.completedFuture(null);
                }
                // New anchor placements arrived after prepare. Discard only the stale handle;
                // the next prepare replays the full current projection idempotently.
                runtime.clearPendingFinalization(target, retained);
            }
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
        coordinator.persist(prepared, () -> {
            PnxChunkHandle preparedHandle = prepared.chunk();
            IChunk loaded = level.getChunkIfLoaded(target.x(), target.z());
            return loaded == preparedHandle.chunk() && loaded == generatingChunk
                    ? preparedHandle : null;
        });
        // Keep the prepared handle available if save/acknowledgement throws. A later
        // persistence retry must reuse the exact same chunk adapter and staged-intent state.
        runtime.clearPendingFinalization(target, prepared);
        LOGGER.info("[PNX-Terra] Cross-chunk target persisted chunk={}", target);
    }

    private static PnxChunkHandle loadedHandle(Level level, ChunkPos target, IChunk expected) {
        IChunk loaded = level.getChunkIfLoaded(target.x(), target.z());
        if (loaded == null || loaded != expected) return null;
        return new PnxChunkHandle(loaded);
    }

}
