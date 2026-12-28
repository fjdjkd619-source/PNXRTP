package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/** Regression for a retained checkpoint larger than the automatic maintenance interval. */
public final class PlacementJournalHistoryCapacityTest {
    private static final int OLD_HISTORY_CEILING = 450_000;

    public static void main(String[] args) throws Exception {
        checkpointHistoryDoesNotRetriggerCompactionAndReopensAboveOldCeiling();
        hardSpoolQuotaRejectsBeforeWalWithoutCompacting();
        failedAutomaticCompactionIsNotRepeatedUntilExplicitMaintenance();
        System.out.println("PlacementJournalHistoryCapacityTest: PASS");
    }

    private static void checkpointHistoryDoesNotRetriggerCompactionAndReopensAboveOldCeiling()
            throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-history-checkpoint");
        Path wal = directory.resolve("world.wal");
        Path checkpoint = directory.resolve("world.wal.checkpoint");
        ChunkPos historical = new ChunkPos(-1, -1);
        // A checkpoint may retain many events: its watermark, not its retained cardinality,
        // determines whether any new WAL work needs compaction. Repeated metadata keeps this
        // fixture inexpensive to replay without creating hundreds of thousands of shard keys.
        try (JournalEventSpool spool = new JournalEventSpool(directory.resolve("fixture.spool"))) {
            for (int sequence = 1; sequence <= OLD_HISTORY_CEILING; sequence++)
                spool.append(new JournalEvent.AnchorStarted(sequence, "world", historical));
            JournalCheckpoint.writeAtomically(checkpoint, OLD_HISTORY_CEILING, spool);
        }
        long checkpointBytes = Files.size(checkpoint);
        ChunkPos anchor = new ChunkPos(1, 1);
        PlacementRecord record = new PlacementRecord(
                new PlacementKey("world", 77L, anchor, "regression", "history",
                        16, 70, 16, 0, 0L),
                List.of(new BlockWrite(16, 70, 16, 0, new byte[]{1})));
        String digest;
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            require(journal.stats().eventCount() == OLD_HISTORY_CEILING, "fixture event count");
            journal.appendAnchorStarted("world", anchor);
            require(Files.size(wal) > 0L, "append did not remain WAL-backed");
            require(Files.size(checkpoint) == checkpointBytes,
                    "already-checkpointed retained history triggered another full compaction");
            require(journal.stats().eventCount() == OLD_HISTORY_CEILING + 1L,
                    "retained checkpoint cardinality was mistaken for uncompacted WAL work");
            journal.appendPlacement(record);
            journal.appendAnchorCompleted("world", anchor);
            digest = journal.placementDigestFor(anchor);
            journal.appendChunkApplied("world", anchor, digest);
        }
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.stats().eventCount() == OLD_HISTORY_CEILING + 4L,
                    "checkpoint plus WAL tail above the old ceiling did not recover");
            require(restored.appendAnchorStarted("world", historical) == 1L,
                    "historical anchor identity or first sequence changed");
            require(restored.appendAnchorStarted("world", anchor) == OLD_HISTORY_CEILING + 1L,
                    "new anchor identity did not survive reopen");
            require(restored.appendPlacement(record) == OLD_HISTORY_CEILING + 2L,
                    "placement identity/payload was evicted or duplicated");
            require(restored.appendAnchorCompleted("world", anchor) == OLD_HISTORY_CEILING + 3L,
                    "completion acknowledgement did not survive reopen");
            require(restored.appendChunkApplied("world", anchor, digest) == OLD_HISTORY_CEILING + 4L,
                    "applied acknowledgement did not survive reopen");
            restored.compact();
            require(restored.stats().eventCount() == 5L, "explicit compaction lost identities");
        }
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.lastSequence() == OLD_HISTORY_CEILING + 4L,
                    "compaction lost watermark gaps");
            require(restored.placementsFor(anchor).equals(List.of(record)), "placement payload changed");
            require(restored.isChunkApplied("world", anchor, digest), "applied digest changed");
        }
    }

    @SuppressWarnings("try") // Intentional concurrent close exercises shutdown after rejection.
    private static void hardSpoolQuotaRejectsBeforeWalWithoutCompacting() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-history-hard-cap");
        Path wal = directory.resolve("world.wal");
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            JournalEventSpool history = (JournalEventSpool) field(PlacementJournal.class, "history").get(journal);
            int maximum = field(JournalEventSpool.class, "MAX_EVENTS").getInt(null);
            // Only counters are filled: any attempted compaction would detect the deliberately
            // absent fixture bytes. Admission must reject without reading or changing the spool.
            field(JournalEventSpool.class, "eventCount").setInt(history, maximum);
            field(PlacementJournal.class, "checkpointWatermark").setLong(journal, maximum);
            field(PlacementJournal.class, "nextSequence").setLong(journal, maximum + 1L);
            ChunkPos target = new ChunkPos(2, 2);
            PlacementRecord record = new PlacementRecord(
                    new PlacementKey("world", 77L, target, "regression", "hard-cap",
                            32, 70, 32, 0, 0L),
                    List.of(new BlockWrite(32, 70, 32, 0, new byte[]{1})));
            String digest = journal.placementDigestFor(target);
            for (int attempt = 0; attempt < 2; attempt++) {
                IOException failure = expectIOException(
                        () -> journal.appendAnchorStarted("world", target));
                require(failure.getMessage().contains("Event spool event-count limit"),
                        "hard quota should reject directly, without external-sort retries: " + failure);
                require(Files.size(wal) == 0L && journal.lastSequence() == maximum,
                        "quota failure appended a durable frame or consumed its sequence");
            }
            expectIOException(() -> journal.appendPlacement(record));
            expectIOException(() -> journal.appendAnchorCompleted("world", target));
            expectIOException(() -> journal.appendChunkApplied("world", target, digest));
            require(Files.size(wal) == 0L, "another append path bypassed hard-quota admission");
            require(!Files.exists(directory.resolve("world.wal.checkpoint")),
                    "hard quota rejection unexpectedly published a checkpoint");
            // Rejected requests must not leave external-sort work holding the journal lock.
            java.util.concurrent.ExecutorService closer =
                    java.util.concurrent.Executors.newSingleThreadExecutor();
            try {
                closer.submit(() -> { journal.close(); return null; })
                        .get(10L, java.util.concurrent.TimeUnit.SECONDS);
            } finally {
                closer.shutdownNow();
            }
        }
    }

    private static void failedAutomaticCompactionIsNotRepeatedUntilExplicitMaintenance()
            throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-history-maintenance-failure");
        Path wal = directory.resolve("world.wal");
        Path checkpoint = directory.resolve("world.wal.checkpoint");
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            journal.appendAnchorStarted("world", new ChunkPos(0, 0));
            // Simulate an elapsed maintenance interval without a slow 450000-fsync fixture.
            field(PlacementJournal.class, "nextSequence").setLong(journal, OLD_HISTORY_CEILING + 1L);
            Files.createDirectory(checkpoint);
            Files.writeString(checkpoint.resolve("obstruction"), "keep");
            long walBytes = Files.size(wal);
            expectIOException(() -> journal.appendAnchorStarted("world", new ChunkPos(1, 1)));
            Files.delete(checkpoint.resolve("obstruction"));
            Files.delete(checkpoint);
            IOException repeated = expectIOException(
                    () -> journal.appendAnchorStarted("world", new ChunkPos(1, 1)));
            require(repeated.getMessage().contains("Automatic journal compaction is paused"),
                    "failed automatic maintenance was retried instead of failing closed");
            require(Files.size(wal) == walBytes, "failed maintenance changed the WAL");
            journal.compact(); // An explicit successful operator action clears the failure latch.
            journal.appendAnchorStarted("world", new ChunkPos(1, 1));
            require(journal.lastSequence() == OLD_HISTORY_CEILING + 1L,
                    "explicit maintenance did not resume admission");
        }
    }

    private static Field field(Class<?> owner, String name) throws Exception {
        Field field = owner.getDeclaredField(name);
        field.setAccessible(true);
        return field;
    }

    private static IOException expectIOException(IoAction action) throws Exception {
        try { action.run(); }
        catch (IOException expected) { return expected; }
        throw new AssertionError("Expected IOException");
    }

    @FunctionalInterface
    private interface IoAction { void run() throws Exception; }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
