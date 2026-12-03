package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.file.Files;
import java.nio.file.Path;

public final class PlacementJournalShardQuotaPreflightTest {
    private static final long INDEX_ROOT_QUOTA = 320L * 1024L * 1024L;

    private PlacementJournalShardQuotaPreflightTest() { }

    public static void main(String[] args) throws Exception {
        deterministicRootQuotaFailureHappensBeforeWalAppend();
        multiShardReplacementPeakIsCheckedInMutationOrder();
        System.out.println("PlacementJournalShardQuotaPreflightTest: PASS");
    }

    private static void deterministicRootQuotaFailureHappensBeforeWalAppend() throws Exception {
        Path directory = Files.createTempDirectory("journal-shard-preflight");
        Path wal = directory.resolve("world.wal");
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            JournalShardedIndex index = placementStore(journal);
            setTotalBytes(index, INDEX_ROOT_QUOTA);
            long before = Files.size(wal);

            expectIOException(() -> journal.appendAnchorStarted("world", new ChunkPos(12, -4)));

            require(Files.size(wal) == before,
                    "physical shard-root quota failure was discovered only after WAL append");
            require(!journal.isAnchorStarted("world", new ChunkPos(12, -4)),
                    "rejected anchor identity appeared in the derived index");

            // Remove the injected quota condition: a preflight rejection must not poison the journal.
            setTotalBytes(index, 0L);
            journal.appendAnchorStarted("world", new ChunkPos(12, -4));
            require(journal.isAnchorStarted("world", new ChunkPos(12, -4)),
                    "journal did not remain usable after pre-WAL quota rejection");
        }
    }

    private static void multiShardReplacementPeakIsCheckedInMutationOrder() throws Exception {
        Path directory = Files.createTempDirectory("journal-shard-preflight-batch");
        Path wal = directory.resolve("world.wal");
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            JournalShardedIndex index = placementStore(journal);
            setTotalBytes(index, INDEX_ROOT_QUOTA - 60L);
            long before = Files.size(wal);

            expectIOException(() -> journal.appendAnchorCompleted("world", new ChunkPos(3, 7)));

            require(Files.size(wal) == before,
                    "multi-shard replacement peak was not rejected before WAL append");
            require(!journal.isAnchorStarted("world", new ChunkPos(3, 7))
                            && !journal.isAnchorCompleted("world", new ChunkPos(3, 7)),
                    "rejected multi-shard batch changed anchor indexes");

            setTotalBytes(index, 0L);
            journal.appendAnchorCompleted("world", new ChunkPos(3, 7));
            require(journal.isAnchorStarted("world", new ChunkPos(3, 7))
                            && journal.isAnchorCompleted("world", new ChunkPos(3, 7)),
                    "journal did not publish both anchor indexes after quota became available");
        }
    }

    private static JournalShardedIndex placementStore(PlacementJournal journal) throws Exception {
        Field field = PlacementJournal.class.getDeclaredField("placementStore");
        field.setAccessible(true);
        return (JournalShardedIndex) field.get(journal);
    }

    private static void setTotalBytes(JournalShardedIndex index, long bytes) throws Exception {
        Field field = JournalShardedIndex.class.getDeclaredField("totalBytes");
        field.setAccessible(true);
        field.setLong(index, bytes);
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (IOException expected) {
            // Expected fail-closed pre-WAL capacity rejection.
        }
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    @FunctionalInterface
    private interface IoAction {
        void run() throws Exception;
    }
}
