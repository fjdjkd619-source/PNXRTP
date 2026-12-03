package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.FileStore;
import java.nio.file.Files;
import java.nio.file.Path;

public final class JournalShardedIndexPublicationCleanupTest {
    private static final long GIB = 1024L * 1024L * 1024L;
    private static final long MAINTENANCE_HEADROOM = 1536L * 1024L * 1024L;

    private JournalShardedIndexPublicationCleanupTest() { }

    public static void main(String[] args) throws Exception {
        failedTempDeletionRetainsReservationUntilVerifiedCleanup();
        System.out.println("JournalShardedIndexPublicationCleanupTest: PASS");
    }

    private static void failedTempDeletionRetainsReservationUntilVerifiedCleanup() throws Exception {
        Path directory = Files.createTempDirectory("journal-shard-publication-cleanup");
        Path undeletable = Files.createDirectory(directory.resolve("blocked.tmp"));
        Path child = Files.writeString(undeletable.resolve("child.bin"), "keep");
        FileStore store = Files.getFileStore(directory);
        long safetyReserve = Math.max(2L * GIB, store.getTotalSpace() / 5L);
        long ordinaryTransientCapacity = store.getUsableSpace() - safetyReserve - MAINTENANCE_HEADROOM;
        if (ordinaryTransientCapacity <= 2) {
            expectIOException(() -> JournalDiskBudget.reserve(directory, 1));
            return;
        }

        JournalDiskBudget.Lease reservation = JournalDiskBudget.reserve(directory, ordinaryTransientCapacity);
        IOException primary = new IOException("primary shard publication failure");
        JournalShardedIndex.deleteTemporaryFileOrRetain(undeletable, reservation, primary);
        require(primary.getSuppressed().length == 1,
                "temp cleanup failure was not suppressed onto the primary publication failure");
        reservation.close();
        expectIOException(() -> JournalDiskBudget.reserve(directory, 1));

        Files.delete(child);
        Files.delete(undeletable);
        require(Files.notExists(undeletable, java.nio.file.LinkOption.NOFOLLOW_LINKS),
                "test cleanup did not verify temp path absence");
        reservation.releaseRetained();

        JournalDiskBudget.Lease afterVerifiedCleanup = JournalDiskBudget.reserve(directory, 1);
        afterVerifiedCleanup.close();
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (IOException expected) {
            // Expected fail-closed reservation.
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
