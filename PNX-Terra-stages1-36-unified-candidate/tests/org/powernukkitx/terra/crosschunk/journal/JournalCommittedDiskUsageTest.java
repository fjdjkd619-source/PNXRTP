package org.powernukkitx.terra.crosschunk.journal;

import java.nio.file.Files;
import java.nio.file.Path;

public final class JournalCommittedDiskUsageTest {
    private JournalCommittedDiskUsageTest() { }

    public static void main(String[] args) throws Exception {
        reconcilesOwnedFilesAndCrashResidue();
        replacesSnapshotsWithoutDoubleCounting();
        rejectsSymbolicLinksInOwnedTrees();
        placementJournalRefreshesInventoryOnOpenAndClose();
        System.out.println("JournalCommittedDiskUsageTest: PASS");
    }

    private static void reconcilesOwnedFilesAndCrashResidue() throws Exception {
        Path parent = Files.createTempDirectory("journal-committed-inventory");
        Path wal = parent.resolve("world-a.wal");
        Path checkpoint = parent.resolve("world-a.wal.checkpoint");
        Path marker = parent.resolve("world-a.wal.compact");
        Path scratch = parent.resolve("world-a.wal.scratch");
        Path indexes = parent.resolve("world-a.wal.indexes");
        writeBytes(wal, 10);
        writeBytes(checkpoint, 20);
        writeBytes(marker, 5);
        writeBytes(scratch.resolve("history.spool"), 30);
        writeBytes(indexes.resolve("family/shard.bin"), 40);
        writeBytes(parent.resolve("world-a.wal.torn-100"), 7);
        writeBytes(parent.resolve("world-a.wal.checkpoint.payload-crash"), 11);
        writeBytes(parent.resolve("world-a.wal.checkpoint.tmp-crash"), 12);
        writeBytes(parent.resolve("world-a.wal.compact.tmp-crash"), 13);
        writeBytes(parent.resolve("unrelated-server-file.bin"), 100);

        JournalCommittedDiskUsage.Snapshot snapshot =
                JournalCommittedDiskUsage.reconcile(wal, checkpoint, marker, scratch, indexes);
        require(snapshot.totalBytes() == 148L,
                "inventory did not include all owned files and crash residue: " + snapshot.totalBytes());
    }

    private static void replacesSnapshotsWithoutDoubleCounting() throws Exception {
        Path parent = Files.createTempDirectory("journal-committed-inventory-replace");
        Path walA = parent.resolve("a.wal");
        Path walB = parent.resolve("b.wal");
        Path checkpointA = parent.resolve("a.wal.checkpoint");
        Path checkpointB = parent.resolve("b.wal.checkpoint");
        Path markerA = parent.resolve("a.wal.compact");
        Path markerB = parent.resolve("b.wal.compact");
        Path scratchA = parent.resolve("a.wal.scratch");
        Path scratchB = parent.resolve("b.wal.scratch");
        Path indexA = parent.resolve("a.wal.indexes");
        Path indexB = parent.resolve("b.wal.indexes");
        writeBytes(walA, 10);
        writeBytes(walB, 5);

        JournalCommittedDiskUsage.reconcile(walA, checkpointA, markerA, scratchA, indexA);
        JournalCommittedDiskUsage.reconcile(walB, checkpointB, markerB, scratchB, indexB);
        require(JournalCommittedDiskUsage.processWideBytes() >= 15L,
                "process-wide inventory omitted an opened journal");

        writeBytes(walA, 15);
        JournalCommittedDiskUsage.Snapshot replaced =
                JournalCommittedDiskUsage.reconcile(walA, checkpointA, markerA, scratchA, indexA);
        require(replaced.totalBytes() == 15L, "reconciliation did not replace the previous journal snapshot");
        require(JournalCommittedDiskUsage.processWideBytes() >= 20L,
                "process-wide inventory double-counted or lost journal snapshots");
    }

    private static void rejectsSymbolicLinksInOwnedTrees() throws Exception {
        Path parent = Files.createTempDirectory("journal-committed-inventory-link");
        Path wal = parent.resolve("link.wal");
        Path checkpoint = parent.resolve("link.wal.checkpoint");
        Path marker = parent.resolve("link.wal.compact");
        Path scratch = Files.createDirectories(parent.resolve("link.wal.scratch"));
        Path indexes = Files.createDirectories(parent.resolve("link.wal.indexes"));
        Path outside = writeBytes(parent.resolve("outside.bin"), 4);
        Files.write(wal, new byte[1]);
        try {
            Files.createSymbolicLink(scratch.resolve("escape"), outside);
        } catch (UnsupportedOperationException | java.io.IOException | SecurityException unavailable) {
            return;
        }
        try {
            JournalCommittedDiskUsage.reconcile(wal, checkpoint, marker, scratch, indexes);
            throw new AssertionError("symbolic link in journal-owned tree was accepted");
        } catch (java.io.IOException expected) {
            // Fail-closed inventory must not follow or silently skip symbolic links.
        }
    }

    private static void placementJournalRefreshesInventoryOnOpenAndClose() throws Exception {
        Path parent = Files.createTempDirectory("journal-committed-inventory-lifecycle");
        Path wal = parent.resolve("runtime.wal");
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            require(JournalCommittedDiskUsage.snapshot(wal) != null,
                    "journal constructor did not register a startup inventory");
            journal.appendAnchorStarted("world", new ChunkPos(1, 2));
        }
        JournalCommittedDiskUsage.Snapshot snapshot = JournalCommittedDiskUsage.snapshot(wal);
        require(snapshot != null && snapshot.totalBytes() >= Files.size(wal),
                "journal close did not refresh the committed disk inventory");
        require(snapshot.totalBytes() > 0, "journal lifecycle inventory was unexpectedly empty");
    }

    private static Path writeBytes(Path path, int count) throws Exception {
        Files.createDirectories(path.getParent());
        Files.write(path, new byte[count]);
        return path;
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
