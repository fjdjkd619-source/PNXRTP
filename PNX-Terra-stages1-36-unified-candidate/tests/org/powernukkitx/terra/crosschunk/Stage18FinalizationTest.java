package org.powernukkitx.terra.crosschunk;

import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import org.powernukkitx.terra.crosschunk.journal.*;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.NavigableMap;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import java.util.concurrent.atomic.AtomicInteger;

public final class Stage18FinalizationTest {
    private static int assertions;
    public static void main(String[] args) throws Exception {
        Path dir = Files.createTempDirectory("stage18-finalize-");
        Path wal = dir.resolve("journal.wal");
        ChunkPos target = new ChunkPos(-2, 3);
        String world = "test-world";
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            PlacementRecord first = record(world, new ChunkPos(-1, 3), "feature-a", -28, 8, 48, (byte) 11);
            journal.appendAnchorStarted(world, first.key().anchor());
            journal.appendPlacement(first);
            journal.appendAnchorCompleted(world, first.key().anchor());

            FakeChunk chunk = new FakeChunk(target);
            ChunkFinalizationCoordinator<FakeChunk> coordinator = new ChunkFinalizationCoordinator<>(world, journal, Runnable::run);
            CompletableFuture<Void> barrier = new CompletableFuture<>();
            AtomicInteger lookups = new AtomicInteger();
            CompletableFuture<ChunkFinalizationCoordinator.Prepared<FakeChunk>> preparedFuture = coordinator.prepare(
                    target, barrier, () -> { lookups.incrementAndGet(); return chunk; });
            check(!preparedFuture.isDone(), "target waits for dependency barrier");
            check(chunk.applyCount == 0, "no writes before barrier");
            barrier.complete(null);
            var prepared = preparedFuture.join();
            check(chunk.applyCount == 1, "projection applied after barrier");
            check(!journal.isChunkApplied(world, target, prepared.digest()), "no acknowledgement before save");
            coordinator.persist(prepared, () -> chunk);
            check(chunk.saveCount == 1, "target saved exactly once");
            check(journal.isChunkApplied(world, target, prepared.digest()), "acknowledgement follows save");

            var replay = coordinator.prepare(target, CompletableFuture.completedFuture(null), () -> chunk).join();
            check(replay.alreadyApplied(), "recovered matching digest skips redundant writes");
            int applies = chunk.applyCount;
            coordinator.persist(replay, () -> chunk);
            check(chunk.applyCount == applies && chunk.saveCount == 1, "matching digest is idempotent");

            PlacementRecord late = record(world, new ChunkPos(-1, 3), "feature-b", -27, 9, 49, (byte) 22);
            journal.appendPlacement(late);
            var changed = coordinator.prepare(target, CompletableFuture.completedFuture(null), () -> chunk).join();
            check(!changed.alreadyApplied(), "new placement invalidates prior digest");
            check(chunk.applyCount == applies + 1, "new projection is reapplied");
            coordinator.persist(changed, () -> chunk);
            check(journal.isChunkApplied(world, target, changed.digest()), "new digest acknowledged after save");

            FakeChunk failing = new FakeChunk(new ChunkPos(10, -10));
            failing.failSave = true;
            PlacementRecord third = record(world, new ChunkPos(10, -10), "feature-c", 160, 4, -160, (byte) 33);
            journal.appendAnchorStarted(world, third.key().anchor());
            journal.appendPlacement(third);
            journal.appendAnchorCompleted(world, third.key().anchor());
            var failedPrepared = coordinator.prepare(new ChunkPos(10, -10), CompletableFuture.completedFuture(null), () -> failing).join();
            boolean failed = false;
            try { coordinator.persist(failedPrepared, () -> failing); } catch (IOException expected) { failed = true; }
            check(failed, "save failure propagates");
            check(!journal.isChunkApplied(world, new ChunkPos(10, -10), failedPrepared.digest()), "save failure withholds acknowledgement");

            FakeChunk erroring = new FakeChunk(new ChunkPos(20, 20));
            AssertionError intentFailure = new AssertionError("simulated fatal intent failure");
            erroring.failIntentError = intentFailure;
            erroring.failRollback = true;
            boolean fatalIntentPropagated = false;
            try {
                coordinator.prepare(new ChunkPos(20, 20), CompletableFuture.completedFuture(null), () -> erroring).join();
            } catch (java.util.concurrent.CompletionException expected) {
                fatalIntentPropagated = expected.getCause() == intentFailure;
            }
            check(fatalIntentPropagated, "fatal pre-save intent failure propagates without being wrapped");
            check(erroring.entityRollbackCount == 1 && erroring.blockEntityRollbackCount == 1,
                    "both staged intent families roll back after a fatal pre-save failure");
            check(intentFailure.getSuppressed().length == 2,
                    "rollback failures are suppressed on the original fatal intent failure");

            FakeChunk missing = null;
            AtomicInteger missingLookups = new AtomicInteger();
            boolean refused = false;
            try {
                coordinator.prepare(new ChunkPos(50, 50), CompletableFuture.completedFuture(null), () -> {
                    missingLookups.incrementAndGet(); return missing;
                }).join();
            } catch (RuntimeException expected) { refused = true; }
            check(refused && missingLookups.get() == 1, "missing chunk is rejected without any load API");

            var stale = coordinator.prepare(target, CompletableFuture.completedFuture(null), () -> chunk).join();
            journal.appendPlacement(record(world, new ChunkPos(-1, 3), "feature-d", -26, 9, 50, (byte) 44));
            boolean staleRejected = false;
            try { coordinator.persist(stale, () -> chunk); } catch (IOException expected) { staleRejected = true; }
            check(staleRejected, "late journal append closes the apply-save-ack race");

            var preparedBeforeUnload = coordinator.prepare(target, CompletableFuture.completedFuture(null), () -> chunk).join();
            FakeChunk replacementInstance = new FakeChunk(target);
            boolean unloadRaceRejected = false;
            try { coordinator.persist(preparedBeforeUnload, () -> replacementInstance); }
            catch (IOException expected) { unloadRaceRejected = true; }
            check(unloadRaceRejected, "unloaded/replaced chunk instance cannot receive stale acknowledgement");
        }

        // A successful chunk save followed by an acknowledgement failure must not
        // manufacture an applied marker. Reopen must replay only the durable WAL prefix.
        Path ackFailureWal = dir.resolve("ack-failure.wal");
        ChunkPos ackTarget = new ChunkPos(30, -30);
        try (PlacementJournal ackJournal = new PlacementJournal(ackFailureWal)) {
            PlacementRecord ackRecord = record(world, ackTarget, "feature-ack-failure",
                    ackTarget.x() * 16, 12, ackTarget.z() * 16, (byte) 55);
            ackJournal.appendAnchorStarted(world, ackTarget);
            ackJournal.appendPlacement(ackRecord);
            ackJournal.appendAnchorCompleted(world, ackTarget);
            FakeChunk ackChunk = new FakeChunk(ackTarget);
            ChunkFinalizationCoordinator<FakeChunk> ackCoordinator =
                    new ChunkFinalizationCoordinator<>(world, ackJournal, Runnable::run);
            var ackPrepared = ackCoordinator.prepare(ackTarget,
                    CompletableFuture.completedFuture(null), () -> ackChunk).join();
            ackChunk.afterSave = () -> poison(ackJournal);
            boolean acknowledgementFailed = false;
            try { ackCoordinator.persist(ackPrepared, () -> ackChunk); }
            catch (IOException expected) { acknowledgementFailed = true; }
            check(acknowledgementFailed && ackChunk.saveCount == 1,
                    "acknowledgement failure occurs after chunk save");
        }
        try (PlacementJournal recovered = new PlacementJournal(ackFailureWal)) {
            check(!recovered.isChunkApplied(world, ackTarget,
                    PlacementDigest.compute(recovered.placementsFor(ackTarget), ackTarget)),
                    "failed acknowledgement is absent after WAL recovery");
        }
        System.out.println("Stage18FinalizationTest: PASS (" + assertions + " assertions)");
    }

    private static void poison(PlacementJournal journal) {
        try {
            var field = PlacementJournal.class.getDeclaredField("poisoned");
            field.setAccessible(true);
            field.setBoolean(journal, true);
        } catch (ReflectiveOperationException failure) {
            throw new AssertionError("Could not inject acknowledgement failure", failure);
        }
    }

    private static PlacementRecord record(String world, ChunkPos anchor, String feature, int x, int y, int z, byte state) {
        PlacementKey key = new PlacementKey(world, 987654321L, anchor, feature, "test:structure", x, y, z, 0, 1);
        return new PlacementRecord(key, List.of(new BlockWrite(x, y, z, 0, new byte[]{state})));
    }
    private static void check(boolean value, String message) {
        assertions++; if (!value) throw new AssertionError(message);
    }
    private static final class FakeChunk implements ChunkFinalizationCoordinator.ChunkHandle {
        private final ChunkPos position;
        private int applyCount;
        private int saveCount;
        private boolean failSave;
        private Runnable afterSave = () -> { };
        private AssertionError failIntentError;
        private boolean failRollback;
        private int entityRollbackCount;
        private int blockEntityRollbackCount;
        private NavigableMap<PlacementProjection.Position, PlacementProjection.Winner> lastProjection;
        FakeChunk(ChunkPos position) { this.position = position; }
        @Override public ChunkPos position() { return position; }
        @Override public boolean isGenerationComplete() { return true; }
        @Override public boolean isLoaded() { return true; }
        @Override public boolean isGenerated() { return true; }
        @Override public boolean isInitiated() { return true; }
        @Override public void applyProjection(NavigableMap<PlacementProjection.Position, PlacementProjection.Winner> projection) {
            applyCount++; lastProjection = projection;
        }
        @Override public void applyBlockEntityIntents(NavigableMap<PlacementProjection.Position, PlacementProjection.EntityWinner> intents) {
            if (failIntentError != null) throw failIntentError;
        }
        @Override public void rollbackEntitySpawnIntents() {
            entityRollbackCount++;
            if (failRollback) throw new IllegalStateException("simulated entity rollback failure");
        }
        @Override public void rollbackBlockEntityIntents() {
            blockEntityRollbackCount++;
            if (failRollback) throw new IllegalStateException("simulated block entity rollback failure");
        }
        @Override public void saveDurably() throws IOException {
            saveCount++;
            if (failSave) throw new IOException("simulated storage failure");
            afterSave.run();
        }
    }
}
