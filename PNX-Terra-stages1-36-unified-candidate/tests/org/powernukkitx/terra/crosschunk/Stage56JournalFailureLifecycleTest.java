package org.powernukkitx.terra.crosschunk;

import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import org.powernukkitx.terra.crosschunk.journal.BlockWrite;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.JournalCapacityException;
import org.powernukkitx.terra.crosschunk.journal.PlacementDigest;
import org.powernukkitx.terra.crosschunk.journal.PlacementJournal;
import org.powernukkitx.terra.crosschunk.journal.PlacementKey;
import org.powernukkitx.terra.crosschunk.journal.PlacementProjection;
import org.powernukkitx.terra.crosschunk.journal.PlacementRecord;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.file.Files;
import java.util.List;
import java.util.NavigableMap;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.logging.Handler;
import java.util.logging.LogRecord;
import java.util.logging.Logger;

@SuppressWarnings("try") // Quota fixtures are intentionally restored on every failure path.
public final class Stage56JournalFailureLifecycleTest {
    public static void main(String[] args) throws Exception {
        AtomicInteger logs = new AtomicInteger();
        Logger logger = Logger.getLogger(CrossChunkDependencyScheduler.class.getName());
        Handler handler = new Handler() {
            @Override public void publish(LogRecord record) {
                if (record.getMessage().contains("Journal failure halted")) logs.incrementAndGet();
            }
            @Override public void flush() { }
            @Override public void close() { }
        };
        logger.addHandler(handler);
        try {
            startQuota();
            placementQuotaStopsRetries();
            completionQuota(false);
            completionQuota(true);
            ackQuotaAndSaveFailure();
            check(logs.get() == 5, "expected exactly one log per failed scheduler, got " + logs);
        } finally { logger.removeHandler(handler); }
        IOException io = new JournalCapacityException("wrapped index quota");
        try (PlacementJournal journal = journal()) {
        try {
            CrossChunkDependencyScheduler.journalOperation(journal, () -> { throw new IllegalStateException("index", io); });
            throw new AssertionError("wrapped index I/O was not marked");
        } catch (RuntimeException expected) {
            check(CrossChunkDependencyScheduler.isJournalFailure(expected), "wrapped index failure lacks marker");
            check(expected.getCause().getCause() == io, "wrapped index cause was lost");
        }
        RuntimeException ordinary = new IllegalArgumentException("ordinary generation failure");
        try {
            CrossChunkDependencyScheduler.journalOperation(journal, () -> { throw ordinary; });
            throw new AssertionError("ordinary failure was swallowed");
        } catch (RuntimeException expected) {
            check(expected == ordinary && !CrossChunkDependencyScheduler.isJournalFailure(expected),
                    "ordinary failure was misclassified as permanent journal failure");
        }
        IOException transientIo = new IOException("temporary free-space admission");
        try {
            CrossChunkDependencyScheduler.journalOperation(journal, () -> { throw transientIo; });
            throw new AssertionError("transient failure was swallowed");
        } catch (IOException expected) {
            check(expected == transientIo && !CrossChunkDependencyScheduler.isJournalFailure(expected),
                    "pre-WAL transient I/O was latched");
        }
        field(PlacementJournal.class, "poisoned").setBoolean(journal, true);
        try {
            Throwable poisoned = failure(() -> CrossChunkDependencyScheduler.journalOperation(
                    journal, () -> { throw transientIo; }));
            check(CrossChunkDependencyScheduler.isJournalFailure(poisoned),
                    "uncertain durability was not marked permanent");
        } finally { field(PlacementJournal.class, "poisoned").setBoolean(journal, false); }
        }
        System.out.println("Stage56JournalFailureLifecycleTest: PASS");
    }

    private static void startQuota() throws Exception {
        try (PlacementJournal journal = journal();
             CrossChunkDependencyScheduler scheduler = new CrossChunkDependencyScheduler("start", journal)) {
            ChunkPos anchor = new ChunkPos(1, 1);
            CompletableFuture<Void> barrier = scheduler.registerTarget(anchor, 0, 0, false);
            Throwable first;
            try (Quota ignored = new Quota(journal, 0)) {
                first = failure(() -> scheduler.openAnchor(anchor));
            }
            check(barrier.isCompletedExceptionally(), "journal failure left dependency barrier pending");
            // Quota fixture has been removed: a retry would now succeed without the permanent latch.
            for (int i = 0; i < 200; i++) {
                check(failure(() -> scheduler.openAnchor(anchor)) == first, "first cause was replaced");
                check(failure(() -> scheduler.registerTarget(anchor, 0, 0, true)) == first, "target bypassed latch");
            }
            check(!journal.isAnchorStarted("start", anchor) && !journal.isAnchorCompleted("start", anchor),
                    "failed start fabricated durable progress");
        }
    }

    private static void placementQuotaStopsRetries() throws Exception {
        AtomicInteger requests = new AtomicInteger();
        try (PlacementJournal journal = journal();
             CrossChunkDependencyScheduler scheduler = new CrossChunkDependencyScheduler("placement", journal,
                     new CrossChunkDependencyScheduler.AnchorRequester() {
                         @Override public boolean request(ChunkPos anchor) { requests.incrementAndGet(); return true; }
                         @Override public boolean isInFlight(ChunkPos anchor) { return false; }
                     })) {
            ChunkPos anchor = new ChunkPos(0, 0);
            var session = scheduler.openAnchor(anchor);
            var ticket = session.beginPlacement();
            var barrier = scheduler.registerTarget(anchor, 16, 16, true);
            Throwable first;
            try (Quota ignored = new Quota(journal, 0)) {
                first = failure(() -> ticket.commit(record("placement", anchor, ticket.ordinal())));
            }
            int stoppedAt = requests.get();
            ticket.abort();
            ticket.close();
            session.close();
            Thread.sleep(800);
            check(requests.get() == stoppedAt, "permanent journal failure kept retrying source generation");
            check(barrier.isCompletedExceptionally(), "dependent barrier did not fail");
            check(failure(() -> scheduler.openAnchor(anchor)) == first, "failed anchor was reopened");
            check(!journal.isAnchorCompleted("placement", anchor), "failed anchor was marked DONE");
            check(journal.placementsFor(anchor).isEmpty(), "rejected placement was published");
        }
    }

    private static void completionQuota(boolean lastTicket) throws Exception {
        String world = "completion-" + lastTicket;
        try (PlacementJournal journal = journal();
             CrossChunkDependencyScheduler scheduler = new CrossChunkDependencyScheduler(world, journal)) {
            ChunkPos anchor = new ChunkPos(-1, 2);
            var session = scheduler.openAnchor(anchor);
            var ticket = lastTicket ? session.beginPlacement() : null;
            if (lastTicket) session.finishPopulation();
            try (Quota ignored = new Quota(journal, lastTicket ? 1 : 0)) {
                Throwable first = failure(() -> {
                    if (lastTicket) ticket.commit(record(world, anchor, ticket.ordinal()));
                    else session.finishPopulation();
                });
                check(CrossChunkDependencyScheduler.isJournalFailure(first), "completion failure lacks marker");
                if (ticket != null) ticket.abort();
            } finally { session.close(); }
            check(!journal.isAnchorCompleted(world, anchor), "quota failure fabricated anchor completion");
        }
    }

    private static void ackQuotaAndSaveFailure() throws Exception {
        try (PlacementJournal journal = journal();
             CrossChunkDependencyScheduler scheduler = new CrossChunkDependencyScheduler("ack", journal)) {
            ChunkPos target = new ChunkPos(0, 0);
            FakeChunk chunk = new FakeChunk(target);
            var coordinator = new ChunkFinalizationCoordinator<FakeChunk>("ack", journal, Runnable::run);
            var prepared = coordinator.prepare(target, CompletableFuture.completedFuture(null), () -> chunk).join();
            chunk.failSave = true;
            Throwable saveFailure = failure(() -> coordinator.persist(prepared, () -> chunk));
            check(!CrossChunkDependencyScheduler.isJournalFailure(saveFailure),
                    "chunk save failure was misclassified as journal failure");
            scheduler.observeFailure(saveFailure);
            check(!scheduler.hasJournalFailure(), "retryable chunk failure poisoned scheduler");
            chunk.failSave = false;
            try (Quota ignored = new Quota(journal, 0)) {
                Throwable ackFailure = failure(() -> coordinator.persist(prepared, () -> chunk));
                check(CrossChunkDependencyScheduler.isJournalFailure(ackFailure), "ack failure lacks marker");
                scheduler.observeFailure(ackFailure);
                check(scheduler.hasJournalFailure(), "ack failure did not halt source generation");
            }
            check(chunk.saves == 2, "durable chunk save was not attempted before acknowledgement");
            check(!journal.isChunkApplied("ack", target, prepared.digest()), "failed ack fabricated target completion");
        }
    }

    private static PlacementRecord record(String world, ChunkPos anchor, long ordinal) {
        return new PlacementRecord(new PlacementKey(world, 1L, anchor, "feature", "structure",
                anchor.x() * 16, 64, anchor.z() * 16, 0, ordinal),
                List.of(new BlockWrite(anchor.x() * 16, 64, anchor.z() * 16, 0, new byte[]{1})));
    }
    private static java.nio.file.Path journalRoot;
    private static int journalNumber;
    private static PlacementJournal journal() throws Exception {
        if (journalRoot == null) journalRoot = Files.createTempDirectory("journal-failure-lifecycle");
        return new PlacementJournal(journalRoot.resolve("test-" + journalNumber++ + ".wal"));
    }
    private interface Action { void run() throws Exception; }
    private static Throwable failure(Action action) throws Exception {
        try { action.run(); }
        catch (IOException | RuntimeException expected) { return expected; }
        throw new AssertionError("expected fail-closed rejection");
    }
    private static Field field(Class<?> type, String name) throws Exception {
        Field result = type.getDeclaredField(name);
        result.setAccessible(true);
        return result;
    }
    /** Counter-only quota fixture: no fake DONE, disk/index production guard or journal code changes. */
    @SuppressWarnings("try")
    private static final class Quota implements AutoCloseable {
        private final Object history;
        private final Field count;
        private final int previous;
        Quota(PlacementJournal journal, int remaining) throws Exception {
            history = field(PlacementJournal.class, "history").get(journal);
            count = field(history.getClass(), "eventCount");
            previous = count.getInt(history);
            count.setInt(history, field(history.getClass(), "MAX_EVENTS").getInt(null) - remaining);
        }
        @Override public void close() throws Exception { count.setInt(history, previous); }
    }
    private static final class FakeChunk implements ChunkFinalizationCoordinator.ChunkHandle {
        private final ChunkPos target;
        private boolean failSave;
        private int saves;
        FakeChunk(ChunkPos target) { this.target = target; }
        @Override public ChunkPos position() { return target; }
        @Override public boolean isLoaded() { return true; }
        @Override public boolean isGenerationComplete() { return true; }
        @Override public boolean isGenerated() { return true; }
        @Override public boolean isInitiated() { return true; }
        @Override public void applyProjection(NavigableMap<PlacementProjection.Position, PlacementProjection.Winner> projection) { }
        @Override public void saveDurably() throws IOException {
            saves++;
            if (failSave) throw new IOException("retryable chunk save");
        }
    }
    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
