package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

public final class JournalShardedIndexStartupSafetyTest {
    private JournalShardedIndexStartupSafetyTest() { }

    public static void main(String[] args) throws Exception {
        constructorRejectsSymlinkBeforeRemovingAbandonedTemps();
        resetRejectsSymlinkBeforeDeletingExistingShards();
        System.out.println("JournalShardedIndexStartupSafetyTest: PASS");
    }

    private static void constructorRejectsSymlinkBeforeRemovingAbandonedTemps() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-index-startup-symlink");
        JournalCommittedDiskUsage.registerRoot(directory);
        JournalCommittedDiskUsage.reconcileRoot();
        Path root = Files.createDirectory(directory.resolve("indexes"));
        Path abandoned = Files.createDirectories(root.resolve("aa")).resolve("0b.idx-crash.tmp");
        Files.writeString(abandoned, "unpublished");
        Path external = Files.createDirectory(directory.resolve("external"));
        Path sentinel = Files.writeString(external.resolve("sentinel.txt"), "preserve");
        Path link = root.resolve("external-link");
        try {
            Files.createSymbolicLink(link, external);
        } catch (UnsupportedOperationException unsupported) {
            return;
        }

        IOException failure = expectIOException(() -> {
            try (JournalShardedIndex index = new JournalShardedIndex(root)) {
                require(index != null, "unexpectedly opened index with a symlink");
            }
        });
        require(isOwnedTreeRejection(failure),
                "index constructor failed for a reason other than rejecting the symlink");
        require(Files.exists(abandoned),
                "constructor deleted a temp file before validating the complete index tree");
        require(Files.isSymbolicLink(link),
                "constructor removed the suspicious index symlink instead of failing closed");
        require(Files.readString(sentinel).equals("preserve"),
                "constructor modified the external symlink target");
    }

    private static void resetRejectsSymlinkBeforeDeletingExistingShards() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-index-reset-symlink");
        JournalCommittedDiskUsage.registerRoot(directory);
        JournalCommittedDiskUsage.reconcileRoot();
        Path root = directory.resolve("indexes");
        Path external = Files.createDirectory(directory.resolve("external"));
        Path sentinel = Files.writeString(external.resolve("sentinel.txt"), "preserve");
        try (JournalShardedIndex index = new JournalShardedIndex(root)) {
            index.put("placements", "stable-key", "stable-value".getBytes(java.nio.charset.StandardCharsets.UTF_8));
            Path shard = index.shardPathForTest("placements", "stable-key");
            Path link = root.resolve("external-link");
            try {
                Files.createSymbolicLink(link, external);
            } catch (UnsupportedOperationException unsupported) {
                return;
            }

            IOException failure = expectIOException(index::reset);
            require(isOwnedTreeRejection(failure),
                    "index reset failed for a reason other than rejecting the symlink");
            require(Files.exists(shard),
                    "index reset deleted existing shard data before validating the complete tree");
            require(new String(index.get("placements", "stable-key"),
                            java.nio.charset.StandardCharsets.UTF_8).equals("stable-value"),
                    "index became unreadable after rejected reset");
            require(Files.readString(sentinel).equals("preserve"),
                    "index reset modified the external symlink target");
        }
    }

    private static boolean isOwnedTreeRejection(IOException failure) {
        return failure.getMessage() != null
                && failure.getMessage().contains("non-regular entry");
    }

    private static IOException expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (IOException expected) {
            return expected;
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
