package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

public final class PlacementJournalOwnedDirectoryCleanupTest {
    private PlacementJournalOwnedDirectoryCleanupTest() { }

    public static void main(String[] args) throws Exception {
        rejectsScratchSymlinkWithoutTouchingExternalTarget();
        rejectsIndexSymlinkWithoutTouchingExternalTarget();
        System.out.println("PlacementJournalOwnedDirectoryCleanupTest: PASS");
    }

    private static void rejectsScratchSymlinkWithoutTouchingExternalTarget() throws Exception {
        verifyOwnedTreeSymlinkIsRejected(".scratch");
    }

    private static void rejectsIndexSymlinkWithoutTouchingExternalTarget() throws Exception {
        verifyOwnedTreeSymlinkIsRejected(".indexes");
    }

    private static void verifyOwnedTreeSymlinkIsRejected(String suffix) throws Exception {
        Path directory = Files.createTempDirectory("journal-owned-tree-cleanup");
        Path external = Files.createDirectory(directory.resolve("external"));
        Path sentinel = Files.writeString(external.resolve("sentinel.txt"), "preserve");
        Path wal = directory.resolve("world.wal");
        Path owned = directory.resolve("world.wal" + suffix);
        Files.createDirectories(owned);
        Path link = owned.resolve("external-link");
        try {
            Files.createSymbolicLink(link, external);
        } catch (UnsupportedOperationException unsupported) {
            return;
        }

        IOException failure;
        try {
            failure = expectIOException(() -> {
                try (PlacementJournal journal = new PlacementJournal(wal)) {
                    require(journal.lastSequence() == 0L,
                            "new journal unexpectedly recovered events");
                }
            });
        } catch (IOException unexpected) {
            throw unexpected;
        }

        require(failure.getMessage() != null
                        && failure.getMessage().contains("non-regular entry"),
                "journal failed for a reason other than rejecting the owned-tree symlink");
        require(Files.isSymbolicLink(link),
                "startup cleanup removed the suspicious symlink instead of failing closed");
        require(Files.readString(sentinel).equals("preserve"),
                "startup cleanup modified the symlink target outside the journal tree");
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
