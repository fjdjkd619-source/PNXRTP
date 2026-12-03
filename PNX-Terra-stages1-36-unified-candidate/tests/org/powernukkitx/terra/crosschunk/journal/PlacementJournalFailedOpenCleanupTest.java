package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;

public final class PlacementJournalFailedOpenCleanupTest {
    private PlacementJournalFailedOpenCleanupTest() { }

    public static void main(String[] args) throws Exception {
        cleanupAfterErrorAttemptsEveryResourceAndReleasesWalLock();
        System.out.println("PlacementJournalFailedOpenCleanupTest: PASS");
    }

    private static void cleanupAfterErrorAttemptsEveryResourceAndReleasesWalLock() throws Exception {
        Path directory = Files.createTempDirectory("journal-failed-open-cleanup");
        JournalCommittedDiskUsage.resetForTest();
        JournalCommittedDiskUsage.registerRoot(directory);
        JournalCommittedDiskUsage.reconcileRoot();
        Path wal = directory.resolve("world.wal");
        Path spoolPath = directory.resolve("history.spool");
        Path indexRoot = directory.resolve("indexes");

        FileChannel channel = FileChannel.open(wal,
                StandardOpenOption.CREATE, StandardOpenOption.READ, StandardOpenOption.WRITE);
        FileLock processLock = channel.tryLock();
        require(processLock != null, "test could not acquire the WAL lock");

        JournalEventSpool history = new JournalEventSpool(spoolPath);
        history.append(new JournalEvent.AnchorStarted(1, "world", new ChunkPos(2, 3)));
        JournalShardedIndex index = new JournalShardedIndex(indexRoot);
        index.put("placements", "stable-key", "value".getBytes(java.nio.charset.StandardCharsets.UTF_8));

        // Replace the open spool pathname with a non-empty directory so close() reports
        // a deterministic cleanup failure while the helper must still release the WAL lock.
        Files.delete(spoolPath);
        Files.createDirectory(spoolPath);
        Path spoolChild = Files.writeString(spoolPath.resolve("child.bin"), "keep");

        AssertionError primary = new AssertionError("injected constructor failure");
        PlacementJournal.cleanupFailedOpen(primary, history, index, processLock, channel);

        require(primary.getSuppressed().length == 1,
                "history cleanup failure was not suppressed onto the primary Error");
        require(!channel.isOpen(), "failed-open cleanup did not close the WAL channel");
        require(!processLock.isValid(), "failed-open cleanup did not release the WAL file lock");
        expectIOException(() -> index.get("placements", "stable-key"));

        try (FileChannel reopened = FileChannel.open(wal,
                StandardOpenOption.CREATE, StandardOpenOption.READ, StandardOpenOption.WRITE)) {
            FileLock reopenedLock = reopened.tryLock();
            require(reopenedLock != null, "WAL lock could not be reacquired after failed-open cleanup");
            reopenedLock.release();
        }

        Files.delete(spoolChild);
        Files.delete(spoolPath);
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (IOException expected) {
            // Expected closed index.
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
