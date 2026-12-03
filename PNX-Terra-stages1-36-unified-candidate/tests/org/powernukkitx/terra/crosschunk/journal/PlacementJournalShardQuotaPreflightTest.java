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
        placementAndSecondaryIndexesArePreflightedBeforeWalAppend();
        multiShardReplacementPeakIsCheckedInMutationOrder();
        chunkAppliedQuotaFailureHappensBeforeWalAppend();
        System.out.println("PlacementJournalShardQuotaPreflightTest: PASS");
    }

    private static void deterministicRootQuotaFailureHappensBeforeWalAppend() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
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

    private static void placementAndSecondaryIndexesArePreflightedBeforeWalAppend() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-placement-shard-preflight");
        Path wal = directory.resolve("world.wal");
        ChunkPos anchor = new ChunkPos(0, 0);
        PlacementKey key = new PlacementKey("world", 77L, anchor, "test:feature", "test:structure",
                1, 64, 1, 0, 0);
        BlockWrite write = new BlockWrite(1, 64, 1, 0, new byte[] {1, 2, 3});
        java.util.UUID entityId = java.util.UUID.randomUUID();
        EntitySpawnIntent spawn = new EntitySpawnIntent(entityId, "minecraft:zombie",
                1.5, 64.0, 1.5, 0.0f, 0.0f, new byte[0]);
        PlacementRecord record = new PlacementRecord(key, java.util.List.of(write),
                java.util.List.of(), java.util.List.of(), java.util.List.of(spawn));

        try (PlacementJournal journal = new PlacementJournal(wal)) {
            JournalShardedIndex index = placementStore(journal);
            setTotalBytes(index, INDEX_ROOT_QUOTA);
            long before = Files.size(wal);

            expectIOException(() -> journal.appendPlacement(record));

            require(Files.size(wal) == before,
                    "placement/secondary-index quota failure was discovered after WAL append");
            require(journal.placementsFor(new ChunkPos(0, 0)).isEmpty(),
                    "rejected placement became visible through the target index");

            setTotalBytes(index, 0L);
            journal.appendPlacement(record);
            require(journal.placementsFor(new ChunkPos(0, 0)).size() == 1,
                    "placement and secondary indexes were not published after quota became available");
        }
    }

    private static void multiShardReplacementPeakIsCheckedInMutationOrder() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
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

    private static void chunkAppliedQuotaFailureHappensBeforeWalAppend() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-chunk-applied-shard-preflight");
        Path wal = directory.resolve("world.wal");
        ChunkPos target = new ChunkPos(-8, 19);
        String digest = PlacementDigest.compute(java.util.List.of(), target);
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            JournalShardedIndex index = placementStore(journal);
            setTotalBytes(index, INDEX_ROOT_QUOTA);
            long before = Files.size(wal);

            expectIOException(() -> journal.appendChunkApplied("world", target, digest));

            require(Files.size(wal) == before,
                    "chunk-applied quota failure was discovered only after WAL append");
            require(!journal.isChunkApplied("world", target, digest),
                    "rejected chunk-applied acknowledgement appeared in the derived index");

            setTotalBytes(index, 0L);
            journal.appendChunkApplied("world", target, digest);
            require(journal.isChunkApplied("world", target, digest),
                    "journal did not publish chunk-applied state after quota became available");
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
