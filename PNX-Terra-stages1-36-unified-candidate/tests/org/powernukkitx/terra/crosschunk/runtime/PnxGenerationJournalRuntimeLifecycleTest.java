package org.powernukkitx.terra.crosschunk.runtime;

import org.powernukkitx.level.Level;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PlacementJournal;
import org.powernukkitx.terra.crosschunk.journal.PlacementProjection;
import org.powernukkitx.terra.crosschunk.journal.PlacementRecord;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.NavigableMap;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;

public final class PnxGenerationJournalRuntimeLifecycleTest {
    public static void main(String[] args) throws Exception {
        Path directory = Files.createTempDirectory("pnx-runtime-lifecycle-");
        Level level = new Level();
        PnxGenerationJournalRuntime runtime = PnxGenerationJournalRuntime.open(directory, level, 0);
        ChunkPos target = new ChunkPos(3, -2);
        FakeChunk chunk = new FakeChunk(target);
        ChunkFinalizationCoordinator<FakeChunk> coordinator =
                new ChunkFinalizationCoordinator<>(runtime.worldKey(), runtime.journal(), Runnable::run);
        CompletableFuture<Void> preparedFuture = runtime.startTargetFinalization(target, () ->
                coordinator.prepare(target, CompletableFuture.completedFuture(null), () -> chunk)
                        .thenAccept(prepared -> runtime.putPendingFinalization(target, prepared)));
        preparedFuture.join();
        ChunkFinalizationCoordinator.Prepared<FakeChunk> prepared = runtime.getPendingFinalization(target);
        if (prepared == null) throw new AssertionError("prepared target was not retained");

        chunk.failSave = true;
        runtime.beginTargetPersistence(target, prepared);
        boolean saveFailureObserved = false;
        try {
            coordinator.persist(prepared, () -> chunk);
        } catch (IOException expected) {
            saveFailureObserved = true;
        } finally {
            runtime.endTargetPersistence(target);
        }
        ChunkFinalizationCoordinator.Prepared<FakeChunk> retainedAfterSaveFailure =
                runtime.getPendingFinalization(target);
        if (!saveFailureObserved || retainedAfterSaveFailure != prepared) {
            throw new AssertionError("save failure discarded the pending target operation");
        }
        chunk.failSave = false;

        runtime.beginTargetPersistence(target, prepared);
        boolean discardedDuringPersistence = runtime.discardStaleFinalization(target, prepared);
        runtime.endTargetPersistence(target);
        if (discardedDuringPersistence || runtime.<FakeChunk>getPendingFinalization(target) != prepared) {
            throw new AssertionError("stale finalization cleanup removed a target during durable persistence");
        }

        ChunkPos staleTarget = new ChunkPos(-4, 5);
        FakeChunk staleChunk = new FakeChunk(staleTarget);
        ChunkFinalizationCoordinator.Prepared<FakeChunk> stalePrepared = coordinator
                .prepare(staleTarget, CompletableFuture.completedFuture(null), () -> staleChunk).join();
        runtime.putPendingFinalization(staleTarget, stalePrepared);
        if (!runtime.discardStaleFinalization(staleTarget, stalePrepared)
                || runtime.getPendingFinalization(staleTarget) != null) {
            throw new AssertionError("stale prepared target was not safely discarded while runtime was open");
        }
        PlacementJournal.JournalStats beforeCloseStats = runtime.journal().stats();

        CountDownLatch closeStarted = new CountDownLatch(1);
        CountDownLatch saveEntered = new CountDownLatch(1);
        CountDownLatch releaseSave = new CountDownLatch(1);
        AtomicReference<Throwable> closeFailure = new AtomicReference<>();
        CompletableFuture<Void> shutdownBarrier = runtime.registerTarget(new ChunkPos(8, 8), 0, false);
        runtime.beginShutdown();
        runtime.beginShutdown();
        if (!shutdownBarrier.isCompletedExceptionally()) {
            throw new AssertionError("server shutdown left a dependency barrier waiting on new chunk requests");
        }
        boolean rejectedNewTarget = false;
        try {
            runtime.registerTarget(new ChunkPos(8, 8), 0, false);
        } catch (IllegalStateException expected) {
            rejectedNewTarget = expected.getMessage().contains("shutting down");
        }
        if (!rejectedNewTarget) throw new AssertionError("server shutdown accepted a new target barrier");
        chunk.saveEntered = saveEntered;
        chunk.releaseSave = releaseSave;
        Thread closer = new Thread(() -> {
            closeStarted.countDown();
            try { runtime.close(); }
            catch (Throwable failure) { closeFailure.set(failure); }
        }, "runtime-close-test");
        closer.start();
        if (!closeStarted.await(2, TimeUnit.SECONDS)) throw new AssertionError("close did not start");
        if (!saveEntered.await(2, TimeUnit.SECONDS)) throw new AssertionError("shutdown did not persist its prepared target");
        if (!closer.isAlive()) throw new AssertionError("shutdown passed a target while its durable save was blocked");
        releaseSave.countDown();
        closer.join(5000);
        if (closer.isAlive()) throw new AssertionError("shutdown did not finish after durable acknowledgement");
        if (closeFailure.get() != null) throw new AssertionError("runtime close failed", closeFailure.get());

        // Reopening the same world must reacquire the WAL lock and replay the durable ack.
        PnxGenerationJournalRuntime reopened = PnxGenerationJournalRuntime.open(directory, level, 0);
        PlacementJournal.JournalStats recoveredStats = reopened.journal().stats();
        if (recoveredStats.lastSequence() <= 0) throw new AssertionError("durable acknowledgement was not recovered");
        if (recoveredStats.appliedChunkCount() != beforeCloseStats.appliedChunkCount() + 1
                || recoveredStats.eventCount() != beforeCloseStats.eventCount() + 1
                || !reopened.journal().isChunkApplied(reopened.worldKey(), target, prepared.digest())) {
            throw new AssertionError("shutdown did not persist and recover the prepared target's applied record");
        }
        reopened.close();

        Level deferredLevel = level;
        PnxGenerationJournalRuntime deferredRuntime = PnxGenerationJournalRuntime.open(directory, deferredLevel, 0);
        ChunkPos deferredTarget = new ChunkPos(7, 7);
        PlacementRecord deferredRecord = new PlacementRecord(
                new org.powernukkitx.terra.crosschunk.journal.PlacementKey(
                        deferredRuntime.worldKey(), 77L, deferredTarget, "feature", "structure", 112, 64, 112, 0, 1),
                java.util.List.of(new org.powernukkitx.terra.crosschunk.journal.BlockWrite(112, 64, 112, 0, new byte[]{1})));
        deferredRuntime.journal().appendPlacement(deferredRecord);
        FakeChunk incomplete = new FakeChunk(deferredTarget);
        incomplete.generationComplete = false;
        ChunkFinalizationCoordinator<FakeChunk> deferredCoordinator = new ChunkFinalizationCoordinator<>(
                deferredRuntime.worldKey(), deferredRuntime.journal(), Runnable::run);
        var deferredPrepared = deferredCoordinator.prepare(deferredTarget,
                CompletableFuture.completedFuture(null), () -> incomplete).join();
        deferredRuntime.startTargetFinalization(deferredTarget, () -> {
            deferredRuntime.putPendingFinalization(deferredTarget, deferredPrepared);
            return new CompletableFuture<>();
        });
        deferredRuntime.close();
        if (incomplete.saves != 0) throw new AssertionError("shutdown attempted to persist an incomplete chunk");

        PnxGenerationJournalRuntime deferredReopened = PnxGenerationJournalRuntime.open(directory, deferredLevel, 0);
        String deferredDigest = org.powernukkitx.terra.crosschunk.journal.PlacementDigest.compute(
                deferredReopened.journal().placementsFor(deferredTarget), deferredTarget);
        if (deferredReopened.journal().isChunkApplied(deferredReopened.worldKey(), deferredTarget, deferredDigest))
            throw new AssertionError("shutdown acknowledged an incomplete target instead of leaving WAL replayable");
        deferredReopened.close();
        PnxGenerationJournalRuntime failedRuntime = PnxGenerationJournalRuntime.open(directory, level, 0);
        CompletableFuture<Void> failedBarrier = failedRuntime.registerTarget(new ChunkPos(9, 9), 0, false);
        RuntimeException originalFailure = null;
        try {
            failedRuntime.projectWhileOpen(() ->
                    org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler.journalRead(
                            failedRuntime.journal(), () -> {
                                throw new IllegalStateException("index quota",
                                        new org.powernukkitx.terra.crosschunk.journal.JournalCapacityException("fixed quota"));
                            }));
        } catch (RuntimeException expected) { originalFailure = expected; }
        if (originalFailure == null || !failedBarrier.isCompletedExceptionally())
            throw new AssertionError("runtime projection journal failure did not fail dependencies");
        CompletableFuture<Void> rejected = failedRuntime.startTargetFinalization(new ChunkPos(9, 9), () -> {
            throw new AssertionError("failed runtime executed another target starter");
        });
        try { rejected.join(); throw new AssertionError("failed runtime accepted another target"); }
        catch (java.util.concurrent.CompletionException expected) {
            if (expected.getCause() != originalFailure) throw new AssertionError("first journal cause was lost");
        }
        failedRuntime.close();
        PnxGenerationJournalRuntime recoveredRuntime = PnxGenerationJournalRuntime.open(directory, level, 0);
        if (recoveredRuntime.scheduler().hasJournalFailure()) throw new AssertionError("reopened runtime retained old latch");
        recoveredRuntime.close();
        System.out.println("PnxGenerationJournalRuntimeLifecycleTest: PASS");
    }

    private static final class FakeChunk implements ChunkFinalizationCoordinator.ChunkHandle {
        private final ChunkPos position;
        private int saves;
        private boolean failSave;
        private boolean generationComplete = true;
        private CountDownLatch saveEntered;
        private CountDownLatch releaseSave;
        FakeChunk(ChunkPos position) { this.position = position; }
        @Override public ChunkPos position() { return position; }
        @Override public boolean isGenerationComplete() { return generationComplete; }
        @Override public boolean isLoaded() { return true; }
        @Override public boolean isGenerated() { return true; }
        @Override public boolean isInitiated() { return true; }
        @Override public void applyProjection(NavigableMap<PlacementProjection.Position, PlacementProjection.Winner> projection) { }
        @Override public void saveDurably() throws IOException {
            saves++;
            if (failSave) throw new IOException("simulated target save failure");
            if (saveEntered != null) {
                saveEntered.countDown();
                try {
                    if (!releaseSave.await(2, TimeUnit.SECONDS)) throw new IOException("simulated durable save timed out");
                } catch (InterruptedException interrupted) {
                    Thread.currentThread().interrupt();
                    throw new IOException("simulated durable save interrupted", interrupted);
                }
            }
        }
    }
}
