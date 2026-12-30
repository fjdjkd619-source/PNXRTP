package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;

public final class JournalShardedIndexTest {
    private JournalShardedIndexTest() { }

    public static void main(String[] args) throws Exception {
        run();
        System.out.println("JournalShardedIndexTest: PASS");
    }

    public static void run() throws Exception {
        sizesShardHeapReservationToEncodedData();
        roundTripsAndUpdatesPartitionedEntries();
        crossesPackedWriteBoundary();
        removesAbandonedTemporaryFilesOnOpen();
        rejectsCorruptShardWithoutReturningPartialValues();
        rejectsTruncatedShardWithoutReturningPartialValues();
        enforcesExactEncodedShardByteLimit();
        countsManySmallValuesBeforePublishing();
        reservesTemporaryReplacementBytesAgainstRootQuota();
        preflightBatchChecksSequentialSameShardReplacementPeak();
        serializesShardReadsAcrossIndexInstances();
    }

    private static void crossesPackedWriteBoundary() throws Exception {
        Path directory = newRegisteredDirectory("journal-shard-packed");
        String key = "test";
        for (int size : new int[]{8191, 8192, 8193, 32767, 32768, 32769, 32768, 131071, 131072, 131073, 131072, 128}) {
            byte[] value = new byte[size - 16 - 8 - key.length() - 4];
            new java.util.Random(size).nextBytes(value);
            try (var index = new JournalShardedIndex(directory)) {
                index.put("anchors", key, value);
                require(Files.size(index.shardPathForTest("anchors", key)) == size, "wrong boundary size");
            }
            try (var index = new JournalShardedIndex(directory)) {
                require(java.util.Arrays.equals(value, index.get("anchors", key)), "boundary read failed");
            }
        }
    }

    private static void sizesShardHeapReservationToEncodedData() throws Exception {
        long mib = 1024L * 1024L;
        require(JournalShardGate.heapReservationBytes(0L) == mib,
                "empty shard did not receive the minimum heap reservation");
        require(JournalShardGate.heapReservationBytes(mib) == 4L * mib,
                "small shard reservation was not proportional to encoded size");
        require(JournalShardGate.heapReservationBytes(mib, 2L * mib) == 12L * mib,
                "incoming shard bytes were omitted from the reservation");
        require(JournalShardGate.heapReservationBytes(80L * mib) == 320L * mib,
                "maximum shard reservation did not preserve the maximum expansion bound");
        require(JournalShardGate.heapReservationBytes(64L * 1024L * 1024L) <= 256L * mib,
                "one bounded WAL record unexpectedly requires a maximum shard reservation");
        expectIOException(() -> JournalShardGate.heapReservationBytes(-1L));
        expectIOException(() -> JournalShardGate.heapReservationBytes(Long.MAX_VALUE, 1L));
    }

    private static void roundTripsAndUpdatesPartitionedEntries() throws Exception {
        Path directory = newRegisteredDirectory("journal-sharded-index");
        String updatedKey = "placement:stable-id-257";
        try (JournalShardedIndex index = new JournalShardedIndex(directory)) {
            for (int value = 0; value < 6_000; value++) {
                index.put("placements", "placement:stable-id-" + value,
                        ("record-" + value).getBytes(java.nio.charset.StandardCharsets.UTF_8));
            }
            require(index.putIfAbsent("placements", updatedKey, bytes("duplicate")) == false,
                    "putIfAbsent replaced an existing index value");
            index.put("placements", updatedKey, bytes("updated"));
            require(text(index.get("placements", updatedKey)).equals("updated"),
                    "sharded index did not return the updated value");
            require(index.entryCount("placements") == 6_000,
                    "sharded index entry count is incorrect");
            AtomicInteger visited = new AtomicInteger();
            index.forEach("placements", (key, value) -> visited.incrementAndGet());
            require(visited.get() == 6_000, "sharded index scan missed entries");
        }
        try (JournalShardedIndex restored = new JournalShardedIndex(directory)) {
            require(text(restored.get("placements", updatedKey)).equals("updated"),
                    "sharded index did not survive reopen");
            require(restored.entryCount("placements") == 6_000,
                    "reopened sharded index entry count changed");
        }
        try (var paths = Files.walk(directory)) {
            require(paths.noneMatch(path -> path.getFileName().toString().endsWith(".tmp")),
                    "sharded index left a temporary publication file");
        }
    }

    private static void removesAbandonedTemporaryFilesOnOpen() throws Exception {
        Path directory = newRegisteredDirectory("journal-sharded-index-stale-temp");
        Path shardDirectory = directory.resolve("placements/0a");
        Files.createDirectories(shardDirectory);
        Path abandoned = shardDirectory.resolve("0b.idx-crash-residue.tmp");
        Path unrelated = directory.resolve("keep.tmp");
        Files.writeString(abandoned, "unpublished shard bytes");
        Files.writeString(unrelated, "not a shard publication temp");
        try (JournalShardedIndex index = new JournalShardedIndex(directory)) {
            require(!Files.exists(abandoned),
                    "sharded index did not remove an abandoned atomic-publication temp file");
            require(Files.exists(unrelated),
                    "sharded index removed a file that is not a shard publication temp");
            index.put("placements", "stable-id", bytes("recovered"));
            require(text(index.get("placements", "stable-id")).equals("recovered"),
                    "sharded index was unusable after stale-temp cleanup");
        }
    }

    private static void rejectsCorruptShardWithoutReturningPartialValues() throws Exception {
        Path directory = newRegisteredDirectory("journal-sharded-index-corrupt");
        String key = "anchor:world:12:-4";
        try (JournalShardedIndex index = new JournalShardedIndex(directory)) {
            index.put("anchors", key, bytes("started"));
            Path shard = index.shardPathForTest("anchors", key);
            byte[] content = Files.readAllBytes(shard);
            content[content.length - 1] ^= 0x01;
            Files.write(shard, content);
            expectIOException(() -> index.get("anchors", key));
        }
    }

    private static void rejectsTruncatedShardWithoutReturningPartialValues() throws Exception {
        Path directory = newRegisteredDirectory("journal-sharded-index-truncated");
        String key = "truncated-shard-key";
        try (JournalShardedIndex index = new JournalShardedIndex(directory)) {
            index.put("anchors", key, bytes("complete-value"));
            Path shard = index.shardPathForTest("anchors", key);
            try (var channel = java.nio.channels.FileChannel.open(shard,
                    java.nio.file.StandardOpenOption.WRITE)) {
                channel.truncate(Files.size(shard) - 2);
            }
            expectIOException(() -> index.get("anchors", key));
        }
    }

    private static void enforcesExactEncodedShardByteLimit() throws Exception {
        Path directory = newRegisteredDirectory("journal-sharded-index-byte-limit");
        try (JournalShardedIndex index = new JournalShardedIndex(directory)) {
            List<String> keys = keysInSameShard(index, "placements", 3);
            byte[] firstValue = new byte[64 * 1024 * 1024];
            long exactFileBytes = 80L * 1024 * 1024;
            long fixedBytes = 16L + Integer.BYTES;
            long firstEntryBytes = Integer.BYTES * 2L
                    + keys.get(0).getBytes(java.nio.charset.StandardCharsets.UTF_8).length
                    + firstValue.length;
            int secondValueLength = Math.toIntExact(exactFileBytes - fixedBytes - firstEntryBytes
                    - Integer.BYTES * 2L
                    - keys.get(1).getBytes(java.nio.charset.StandardCharsets.UTF_8).length);
            require(secondValueLength >= 0 && secondValueLength <= 64 * 1024 * 1024,
                    "test fixture cannot reach the exact shard byte boundary");

            index.put("placements", keys.get(0), firstValue);
            index.put("placements", keys.get(1), new byte[secondValueLength]);
            Path shard = index.shardPathForTest("placements", keys.get(0));
            require(Files.size(shard) == exactFileBytes,
                    "shard did not accept a file exactly at the 80 MiB limit");
            require(index.get("placements", keys.get(0)).length == firstValue.length,
                    "streaming shard read did not return the maximum-size value");

            expectIOException(() -> index.put("placements", keys.get(2), new byte[1]));
            require(Files.size(shard) == exactFileBytes,
                    "over-limit update changed the previously published shard");
            try (var paths = Files.walk(directory)) {
                require(paths.noneMatch(path -> path.getFileName().toString().endsWith(".tmp")),
                        "over-limit update left a temporary publication file");
            }
        }
    }

    private static void countsManySmallValuesBeforePublishing() throws Exception {
        Path directory = newRegisteredDirectory("journal-sharded-index-many-small-values");
        try (JournalShardedIndex index = new JournalShardedIndex(directory)) {
            List<String> keys = keysInSameShard(index, "placements", 128);
            byte[] value = new byte[32];
            for (String key : keys) index.put("placements", key, value);
            require(index.entryCount("placements") == keys.size(),
                    "many-small-values update lost entries");
            AtomicInteger visited = new AtomicInteger();
            index.forEach("placements", (key, stored) -> visited.incrementAndGet());
            require(visited.get() == keys.size(),
                    "many-small-values scan returned an incomplete shard");
        }
    }

    private static void reservesTemporaryReplacementBytesAgainstRootQuota() throws Exception {
        Path directory = newRegisteredDirectory("journal-sharded-index-replacement-peak");
        try (JournalShardedIndex index = new JournalShardedIndex(directory)) {
            String key = "replacement-peak-key";
            byte[] original = bytes("durable-original");
            index.put("placements", key, original);
            Path shard = index.shardPathForTest("placements", key);
            long originalSize = Files.size(shard);
            byte[] originalFile = Files.readAllBytes(shard);

            java.lang.reflect.Field totalBytes = JournalShardedIndex.class.getDeclaredField("totalBytes");
            totalBytes.setAccessible(true);
            totalBytes.setLong(index, 320L * 1024 * 1024);

            expectIOException(() -> index.put("placements", key, original));
            require(Files.size(shard) == originalSize,
                    "replacement peak rejection changed the existing shard");
            require(java.util.Arrays.equals(Files.readAllBytes(shard), originalFile),
                    "replacement peak rejection changed the existing shard bytes");
            try (var paths = Files.walk(directory)) {
                require(paths.noneMatch(path -> path.getFileName().toString().endsWith(".tmp")),
                        "peak quota rejection left a temporary publication file");
            }
        }
    }

    private static void preflightBatchChecksSequentialSameShardReplacementPeak() throws Exception {
        Path directory = newRegisteredDirectory("journal-sharded-index-preflight-batch");
        try (JournalShardedIndex index = new JournalShardedIndex(directory)) {
            List<String> keys = keysInSameShard(index, "placements", 2);
            byte[] value = bytes("x");
            java.lang.reflect.Field totalBytes = JournalShardedIndex.class.getDeclaredField("totalBytes");
            totalBytes.setAccessible(true);
            totalBytes.setLong(index, 320L * 1024 * 1024 - 60L);

            expectIOException(() -> index.preflightBatch(List.of(
                    new JournalShardedIndex.Mutation("placements", keys.get(0), value, false),
                    new JournalShardedIndex.Mutation("placements", keys.get(1), value, false))));
            Path shard = index.shardPathForTest("placements", keys.get(0));
            require(!Files.exists(shard),
                    "failed same-shard batch preflight published part of the projected shard");

            totalBytes.setLong(index, 0L);
            index.preflightBatch(List.of(
                    new JournalShardedIndex.Mutation("placements", keys.get(0), value, false),
                    new JournalShardedIndex.Mutation("placements", keys.get(1), value, false)));
            require(!Files.exists(shard), "successful preflight wrote data before WAL commit");
            index.put("placements", keys.get(0), value);
            index.put("placements", keys.get(1), value);
            require(index.get("placements", keys.get(0)).length == 1
                            && index.get("placements", keys.get(1)).length == 1,
                    "same-shard writes failed after successful preflight");
        }
    }

    private static List<String> keysInSameShard(JournalShardedIndex index, String family, int count)
            throws IOException {
        List<String> keys = new ArrayList<>(count);
        Path target = null;
        for (int candidate = 0; keys.size() < count; candidate++) {
            String key = "same-shard-" + candidate;
            Path path = index.shardPathForTest(family, key);
            if (target == null) target = path;
            if (target.equals(path)) keys.add(key);
        }
        return keys;
    }

    private static byte[] bytes(String value) {
        return value.getBytes(java.nio.charset.StandardCharsets.UTF_8);
    }

    private static String text(byte[] value) {
        return new String(value, java.nio.charset.StandardCharsets.UTF_8);
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (IOException expected) {
            // Expected fail-closed behavior.
        }
    }

    private static void serializesShardReadsAcrossIndexInstances() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path sharedRoot = Files.createTempDirectory("journal-shard-gate-root");
        JournalCommittedDiskUsage.registerRoot(sharedRoot);
        JournalCommittedDiskUsage.reconcileRoot();
        Path firstDirectory = Files.createDirectories(sharedRoot.resolve("first-index"));
        Path secondDirectory = Files.createDirectories(sharedRoot.resolve("second-index"));
        try (JournalShardedIndex first = new JournalShardedIndex(firstDirectory);
             JournalShardedIndex second = new JournalShardedIndex(secondDirectory)) {
            first.put("placements", "first-world-key", bytes("first"));
            second.put("placements", "second-world-key", bytes("second"));

            JournalShardGate.Lease held = JournalShardGate.acquire();
            CountDownLatch attempting = new CountDownLatch(1);
            CountDownLatch completed = new CountDownLatch(1);
            AtomicReference<byte[]> value = new AtomicReference<>();
            AtomicReference<Throwable> failure = new AtomicReference<>();
            Thread reader = new Thread(() -> {
                attempting.countDown();
                try {
                    value.set(second.get("placements", "second-world-key"));
                    completed.countDown();
                } catch (Throwable problem) {
                    failure.set(problem);
                }
            }, "journal-shard-cross-world-reader");
            try {
                reader.start();
                require(attempting.await(5, TimeUnit.SECONDS), "cross-world shard reader did not start");
                require(!completed.await(100, TimeUnit.MILLISECONDS),
                        "second index materialized a shard while the process-wide permit was held");
            } finally {
                held.close();
                reader.join(5_000);
            }
            require(!reader.isAlive(), "cross-world shard reader did not terminate");
            require(completed.getCount() == 0, "cross-world shard reader did not proceed after permit release");
            if (failure.get() != null) throw new AssertionError("cross-world shard read failed", failure.get());
            require(text(value.get()).equals("second"),
                    "cross-world shard read returned an unexpected value");
        }
    }

    private static Path newRegisteredDirectory(String prefix) throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory(prefix);
        JournalCommittedDiskUsage.registerRoot(directory);
        JournalCommittedDiskUsage.reconcileRoot();
        return directory;
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    @FunctionalInterface
    private interface IoAction {
        void run() throws Exception;
    }
}
