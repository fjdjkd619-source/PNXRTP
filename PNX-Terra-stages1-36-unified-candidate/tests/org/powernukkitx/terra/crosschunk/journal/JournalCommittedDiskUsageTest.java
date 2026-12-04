package org.powernukkitx.terra.crosschunk.journal;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.FileTime;

public final class JournalCommittedDiskUsageTest {
    private JournalCommittedDiskUsageTest() { }

    public static void main(String[] args) throws Exception {
        reconcilesWholeRootIncludingUnopenedWorldsAndCrashResidue();
        replacesRootSnapshotsWithoutDoubleCounting();
        excludesOnlyRegisteredActiveScratchFromCommittedInventory();
        rejectsSymbolicLinksInOwnedTrees();
        rejectsASecondJournalRoot();
        placementJournalRefreshesInventoryOnOpenAndClose();
        reportsTornTailEvidenceCountBytesAndOldestAge();
        reportsAnEmptyTornTailEvidenceInventory();
        resolvesLinuxDeviceIdentityAndFailsClosedWhenUnsupported();
        System.out.println("JournalCommittedDiskUsageTest: PASS");
    }

    private static void reconcilesWholeRootIncludingUnopenedWorldsAndCrashResidue() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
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
        require(snapshot.totalBytes() == 248L,
                "whole-root inventory omitted unopened-world or unrelated root bytes: " + snapshot.totalBytes());
    }

    private static void replacesRootSnapshotsWithoutDoubleCounting() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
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
        require(replaced.totalBytes() == 20L,
                "root reconciliation omitted the unopened sibling WAL after another WAL changed");
        require(JournalCommittedDiskUsage.processWideBytes() == 20L,
                "process-wide root inventory double-counted or lost sibling files");
    }

    private static void excludesOnlyRegisteredActiveScratchFromCommittedInventory() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path root = Files.createTempDirectory("journal-active-scratch-inventory");
        Path activeScratch = root.resolve("world-a.wal.scratch");
        Path unopenedScratch = root.resolve("world-b.wal.scratch");
        writeBytes(root.resolve("world-a.wal"), 10);
        writeBytes(activeScratch.resolve("history.spool"), 30);
        writeBytes(unopenedScratch.resolve("abandoned-run.bin"), 50);
        JournalCommittedDiskUsage.registerRoot(root);
        JournalCommittedDiskUsage.registerActiveScratch(activeScratch);

        JournalCommittedDiskUsage.Snapshot active = JournalCommittedDiskUsage.reconcileRoot();
        require(active.totalBytes() == 60L,
                "active scratch was counted as committed J or unopened crash residue was omitted");

        JournalCommittedDiskUsage.unregisterActiveScratch(activeScratch);
        JournalCommittedDiskUsage.Snapshot closed = JournalCommittedDiskUsage.reconcileRoot();
        require(closed.totalBytes() == 90L,
                "scratch residue was not returned to committed inventory after the owner closed");
    }

    private static void rejectsSymbolicLinksInOwnedTrees() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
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

    private static void rejectsASecondJournalRoot() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path first = Files.createTempDirectory("journal-root-first");
        Path second = Files.createTempDirectory("journal-root-second");
        JournalCommittedDiskUsage.registerRoot(first);
        try {
            JournalCommittedDiskUsage.registerRoot(second);
            throw new AssertionError("a second process-wide journal root was accepted");
        } catch (java.io.IOException expected) {
            // Different roots would make unopened-world inventory incomplete.
        }
    }

    private static void placementJournalRefreshesInventoryOnOpenAndClose() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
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

    private static void reportsTornTailEvidenceCountBytesAndOldestAge() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path root = Files.createTempDirectory("journal-torn-evidence-summary");
        Path wal = root.resolve("world.wal");
        Path oldest = writeBytes(root.resolve("world.wal.torn-100"), 7);
        Path newer = writeBytes(root.resolve("world.wal.torn-200-1"), 9);
        writeBytes(root.resolve("not-evidence.torn-invalid"), 50);
        Files.setLastModifiedTime(oldest, FileTime.fromMillis(1_000_000L));
        Files.setLastModifiedTime(newer, FileTime.fromMillis(2_000_000L));

        try (PlacementJournal journal = new PlacementJournal(wal)) {
            PlacementJournal.TornTailEvidenceSummary summary = journal.tornTailEvidenceSummary();
            require(summary.fileCount() == 2L,
                    "torn-tail evidence inventory returned the wrong file count: " + summary.fileCount());
            require(summary.totalBytes() == 16L,
                    "torn-tail evidence inventory returned the wrong byte total: " + summary.totalBytes());
            require(summary.oldestModifiedEpochMillis() == 1_000_000L,
                    "torn-tail evidence inventory returned the wrong oldest timestamp");
            require(summary.oldestAgeMillis() > 0L,
                    "torn-tail evidence inventory did not expose the oldest evidence age");
        }
    }

    private static void reportsAnEmptyTornTailEvidenceInventory() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path root = Files.createTempDirectory("journal-torn-evidence-empty-summary");
        Path wal = root.resolve("empty-world.wal");

        try (PlacementJournal journal = new PlacementJournal(wal)) {
            PlacementJournal.TornTailEvidenceSummary summary = journal.tornTailEvidenceSummary();
            require(summary.fileCount() == 0L,
                    "empty torn-tail evidence inventory returned a non-zero file count");
            require(summary.totalBytes() == 0L,
                    "empty torn-tail evidence inventory returned a non-zero byte total");
            require(summary.oldestModifiedEpochMillis() == 0L,
                    "empty torn-tail evidence inventory returned an oldest timestamp without evidence");
            require(summary.oldestAgeMillis() == 0L,
                    "empty torn-tail evidence inventory returned a non-zero age without evidence");
        }
    }

    private static void resolvesLinuxDeviceIdentityAndFailsClosedWhenUnsupported() throws Exception {
        Path root = Files.createTempDirectory("journal-linux-device-identity");
        String osName = System.getProperty("os.name", "").toLowerCase(java.util.Locale.ROOT);
        if (!osName.contains("linux")) {
            try {
                JournalCommittedDiskUsage.storeKey(root);
                throw new AssertionError("non-Linux provider unexpectedly supplied the supported identity");
            } catch (java.io.IOException expected) {
                // Unsupported platforms must fail closed instead of reverting to name/type.
            }
            return;
        }

        Object device = Files.getAttribute(root, "unix:dev");
        require(device instanceof Number, "Linux unix:dev was not exposed as a numeric attribute");
        String expected = JournalCommittedDiskUsage.deviceKey(((Number) device).longValue());
        require(JournalCommittedDiskUsage.storeKey(root).equals(expected),
                "journal store key did not use the Linux device identifier");

        Path nestedAlias = Files.createDirectories(root.resolve("nested-alias"));
        require(JournalCommittedDiskUsage.storeKey(nestedAlias).equals(expected),
                "paths on the same Linux device did not share one identity");
        require(JournalCommittedDiskUsage.storeKey(root.resolve("missing/subdirectory/wal"))
                        .equals(expected),
                "a missing journal descendant did not resolve identity from its existing ancestor");

        require(JournalCommittedDiskUsage.deviceKey(1234L)
                        .equals(JournalCommittedDiskUsage.deviceKey(1234L)),
                "equal Linux device identifiers produced different reservation keys");
        require(!JournalCommittedDiskUsage.deviceKey(1234L)
                        .equals(JournalCommittedDiskUsage.deviceKey(1235L)),
                "different Linux device identifiers were merged");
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
