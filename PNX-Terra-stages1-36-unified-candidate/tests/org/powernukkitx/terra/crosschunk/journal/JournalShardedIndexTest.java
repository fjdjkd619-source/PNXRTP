package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.concurrent.atomic.AtomicInteger;

public final class JournalShardedIndexTest {
    private JournalShardedIndexTest() { }

    public static void main(String[] args) throws Exception {
        run();
        System.out.println("JournalShardedIndexTest: PASS");
    }

    public static void run() throws Exception {
        roundTripsAndUpdatesPartitionedEntries();
        rejectsCorruptShardWithoutReturningPartialValues();
    }

    private static void roundTripsAndUpdatesPartitionedEntries() throws Exception {
        Path directory = Files.createTempDirectory("journal-sharded-index");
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

    private static void rejectsCorruptShardWithoutReturningPartialValues() throws Exception {
        Path directory = Files.createTempDirectory("journal-sharded-index-corrupt");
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

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    @FunctionalInterface
    private interface IoAction {
        void run() throws Exception;
    }
}
