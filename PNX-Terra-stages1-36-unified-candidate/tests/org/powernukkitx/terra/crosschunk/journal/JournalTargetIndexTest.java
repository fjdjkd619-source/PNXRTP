package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;
import java.util.Set;

public final class JournalTargetIndexTest {
    public static void main(String[] args) throws Exception {
        streamsMoreThanOldWorldCeilingWithBoundedPages();
        rejectsCorruptAndFullTargets();
        liveBatchQuotaRejectsBeforeWal();
        spoolByteQuotaRejectsEveryEventBeforeWal();
        System.out.println("JournalTargetIndexTest: PASS");
    }

    private static void streamsMoreThanOldWorldCeilingWithBoundedPages() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path root = Files.createTempDirectory("target-pages");
        JournalCommittedDiskUsage.registerRoot(root);
        try (JournalShardedIndex store = new JournalShardedIndex(root)) {
            JournalTargetIndex index = new JournalTargetIndex(store);
            int perPage = 11_000;
            int expected = 16 * perPage;
            long total = 0;
            for (int targetNumber = 0; targetNumber < 3; targetNumber++) {
                ChunkPos target = new ChunkPos(-targetNumber, targetNumber);
                for (int page = 0; page < 16; page++)
                    store.put("target-pages", key(target) + "/" + Character.forDigit(page, 16),
                            page(page, perPage));
                store.put("target-directory", key(target), directory(perPage, -1));
                require(index.count(target) == expected, "directory count");
                int[] count = {0};
                index.forEach(target, id -> {
                    int ordinal = count[0]++;
                    require(id.equals(id(ordinal / perPage, ordinal % perPage)),
                            "stream skipped/reordered/altered an identity");
                });
                require(count[0] == expected, "stream count");
                total += count[0];
            }
            require(total == 528_000 && total > 515_625, "fixture did not cross old ceiling");
            ChunkPos target = new ChunkPos(-1, 1);
            String added = id(5, 999_999);
            List<JournalShardedIndex.Mutation> changes = index.plan(added, Set.of(target));
            store.preflightBatch(changes);
            publish(store, changes);
            require(index.count(target) == expected + 1, "new link rejected above old world ceiling");
            require(index.plan(added, Set.of(target)).isEmpty(), "duplicate inserted twice");
            int[] addedCount = {0};
            index.forEach(target, value -> { if (value.equals(added)) addedCount[0]++; });
            require(addedCount[0] == 1, "exact membership changed");
            require(JournalHeapBudget.reservedBytesForTest() == 0L, "stream leaked heap lease");
            // A consumer failure must not retain its page/heap reservation.
            expectIOException(() -> index.forEach(target, value -> { throw new IOException("consumer"); }));
            require(JournalHeapBudget.reservedBytesForTest() == 0L, "failed stream leaked heap lease");
        }
    }

    private static void rejectsCorruptAndFullTargets() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path root = Files.createTempDirectory("target-invalid");
        JournalCommittedDiskUsage.registerRoot(root);
        try (JournalShardedIndex store = new JournalShardedIndex(root)) {
            JournalTargetIndex index = new JournalTargetIndex(store);
            ChunkPos target = new ChunkPos(2, 3);
            store.put("target-directory", key(target), directory(1, 0));
            expectIOException(() -> index.forEach(target, value -> { }));
            store.put("target-pages", key(target) + "/0", page(1, 1));
            expectIOException(() -> index.forEach(target, value -> { }));
            byte[] unordered = page(0, 2);
            System.arraycopy(unordered, 4, unordered, 36, 32);
            store.put("target-directory", key(target), directory(2, 0));
            store.put("target-pages", key(target) + "/0", unordered);
            expectIOException(() -> index.forEach(target, value -> { }));
            byte[] negative = directory(0, 0);
            ByteBuffer.wrap(negative).putInt(4, -1);
            store.put("target-directory", key(target), negative);
            expectIOException(() -> index.count(target));
            store.put("target-directory", key(target), directory(250_000, 0));
            store.put("target-pages", key(target) + "/0", page(0, 250_000));
            expectCapacity(() -> index.plan(id(0, 999_999), Set.of(target)));
            require(index.plan(id(0, 1), Set.of(target)).isEmpty(),
                    "full-target duplicate must remain idempotent");
        }
    }

    private static void liveBatchQuotaRejectsBeforeWal() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path wal = Files.createTempDirectory("target-live-quota").resolve("world.wal");
        List<BlockWrite> writes = new ArrayList<>();
        for (int number = 0; number < 65; number++)
            writes.add(new BlockWrite(number * 16, 70, 0, 0, new byte[]{1}));
        PlacementRecord record = new PlacementRecord(new PlacementKey("world", 1L, new ChunkPos(0, 0),
                "quota", "quota", 0, 70, 0, 0, 0), writes);
        int prefix = Character.digit(record.key().stableId().charAt(0), 16);
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            Field field = PlacementJournal.class.getDeclaredField("placementStore");
            field.setAccessible(true);
            JournalShardedIndex store = (JournalShardedIndex) field.get(journal);
            byte[] page = page(prefix, 8_000);
            for (ChunkPos target : record.targetChunks()) {
                store.put("target-pages", key(target) + "/" + Character.forDigit(prefix, 16), page);
                store.put("target-directory", key(target), directory(8_000, prefix));
            }
            long before = Files.size(wal);
            expectCapacity(() -> journal.appendPlacement(record));
            require(Files.size(wal) == before, "live mutation quota failed after durable WAL append");
            require(journal.lastSequence() == 0L, "rejection advanced sequence");
            require(!journal.requiresMaintenance(), "pre-WAL rejection poisoned journal");
        }
        // Fake derived fixture is discarded, not adopted as authoritative history.
        try (PlacementJournal restored = new PlacementJournal(wal)) {
            require(restored.appendPlacement(record) == 1L, "recovery trusted old derived files");
        }
    }

    private static void spoolByteQuotaRejectsEveryEventBeforeWal() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path wal = Files.createTempDirectory("target-spool-bytes").resolve("world.wal");
        ChunkPos target = new ChunkPos(0, 0);
        PlacementRecord record = new PlacementRecord(new PlacementKey("world", 1L, target,
                "spool", "quota", 0, 70, 0, 0, 0),
                List.of(new BlockWrite(0, 70, 0, 0, new byte[]{1})));
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            Field historyField = PlacementJournal.class.getDeclaredField("history");
            historyField.setAccessible(true);
            JournalEventSpool spool = (JournalEventSpool) historyField.get(journal);
            Field bytes = JournalEventSpool.class.getDeclaredField("bytesWritten");
            bytes.setAccessible(true);
            Field maximum = JournalEventSpool.class.getDeclaredField("MAX_SPOOL_BYTES");
            maximum.setAccessible(true);
            bytes.setLong(spool, maximum.getLong(null));
            String digest = PlacementDigest.compute(List.of(), target);
            for (IoAction action : List.<IoAction>of(
                    () -> journal.appendPlacement(record),
                    () -> journal.appendAnchorStarted("world", target),
                    () -> journal.appendAnchorCompleted("world", target),
                    () -> journal.appendChunkApplied("world", target, digest))) {
                expectCapacity(action);
                require(Files.size(wal) == 0L, "spool byte quota checked after WAL append");
                require(journal.lastSequence() == 0L, "spool rejection advanced sequence");
                require(!journal.requiresMaintenance(), "pre-WAL spool rejection poisoned journal");
            }
            bytes.setLong(spool, 0L);
            require(journal.appendPlacement(record) == 1L, "rejected WAL frame became visible");
        }
    }

    private static String key(ChunkPos target) {
        return target.x() + ":" + target.z();
    }

    private static byte[] directory(int count, int page) {
        ByteBuffer bytes = ByteBuffer.allocate(68).putInt(0x50585450);
        for (int number = 0; number < 16; number++)
            bytes.putInt(page < 0 || page == number ? count : 0);
        return bytes.array();
    }

    private static byte[] page(int prefix, int count) {
        ByteBuffer bytes = ByteBuffer.allocate(4 + count * 32).putInt(~count);
        for (int number = 0; number < count; number++)
            bytes.put(HexFormat.of().parseHex(id(prefix, number)));
        return bytes.array();
    }

    private static String id(int prefix, int number) {
        byte[] bytes = new byte[32];
        bytes[0] = (byte) (prefix << 4);
        ByteBuffer.wrap(bytes).putInt(28, number);
        return HexFormat.of().formatHex(bytes);
    }

    private static void publish(JournalShardedIndex store, List<JournalShardedIndex.Mutation> mutations)
            throws IOException {
        for (JournalShardedIndex.Mutation mutation : mutations)
            store.put(mutation.family(), mutation.key(), mutation.value());
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (IOException expected) {
            // Fail closed; no approximate membership or eviction.
        }
    }

    private static void expectCapacity(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected fixed-quota exception");
        } catch (JournalCapacityException expected) {
            // Precisely distinguish a hard quota from transient IO/heap/free space.
        }
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    @FunctionalInterface
    private interface IoAction { void run() throws Exception; }
}
