package org.powernukkitx.terra.crosschunk.runtime;

import org.powernukkitx.level.Level;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PlacementProjection;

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

        CountDownLatch closeStarted = new CountDownLatch(1);
        AtomicReference<Throwable> closeFailure = new AtomicReference<>();
        Thread closer = new Thread(() -> {
            closeStarted.countDown();
            try { runtime.close(); }
            catch (Throwable failure) { closeFailure.set(failure); }
        }, "runtime-close-test");
        closer.start();
        if (!closeStarted.await(2, TimeUnit.SECONDS)) throw new AssertionError("close did not start");
        Thread.sleep(100);
        if (!closer.isAlive()) throw new AssertionError("shutdown passed an unacknowledged target");

        runtime.beginTargetPersistence(target, prepared);
        boolean concurrentPersistRejected = false;
        try { runtime.beginTargetPersistence(target, prepared); }
        catch (IOException expected) { concurrentPersistRejected = true; }
        if (!concurrentPersistRejected) throw new AssertionError("parallel target persistence was not rejected");
        try {
            coordinator.persist(prepared, () -> chunk);
            if (!runtime.clearPendingFinalization(target, prepared))
                throw new AssertionError("durably acknowledged target was not released");
        } finally {
            runtime.endTargetPersistence(target);
        }
        closer.join(5000);
        if (closer.isAlive()) throw new AssertionError("shutdown did not finish after durable acknowledgement");
        if (closeFailure.get() != null) throw new AssertionError("runtime close failed", closeFailure.get());

        // Reopening the same world must reacquire the WAL lock and replay the durable ack.
        PnxGenerationJournalRuntime reopened = PnxGenerationJournalRuntime.open(directory, level, 0);
        if (reopened.journal().lastSequence() <= 0) throw new AssertionError("durable acknowledgement was not recovered");
        reopened.close();
        System.out.println("PnxGenerationJournalRuntimeLifecycleTest: PASS");
    }

    private static final class FakeChunk implements ChunkFinalizationCoordinator.ChunkHandle {
        private final ChunkPos position;
        private int saves;
        private boolean failSave;
        FakeChunk(ChunkPos position) { this.position = position; }
        @Override public ChunkPos position() { return position; }
        @Override public boolean isLoaded() { return true; }
        @Override public boolean isGenerated() { return true; }
        @Override public boolean isInitiated() { return true; }
        @Override public void applyProjection(NavigableMap<PlacementProjection.Position, PlacementProjection.Winner> projection) { }
        @Override public void saveDurably() throws IOException {
            saves++;
            if (failSave) throw new IOException("simulated target save failure");
        }
    }
}
