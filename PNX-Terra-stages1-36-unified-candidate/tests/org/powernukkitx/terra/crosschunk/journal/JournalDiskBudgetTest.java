package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.AccessDeniedException;
import java.nio.file.FileStore;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.List;

public final class JournalDiskBudgetTest {
    private static final long GIB = 1024L * 1024L * 1024L;

    private JournalDiskBudgetTest() { }

    public static void main(String[] args) throws Exception {
        rejectsInvalidAndImpossibleReservations();
        stableTotalQuotaDoesNotShrinkAsBytesCommit();
        committedAdmissionIncludesUnopenedSiblingWorlds();
        ordinaryTransientWritesPreserveMaintenanceHeadroom();
        doesNotWalkPastAnUnverifiablePath();
        reservationsAreSharedAcrossPathsToOneFileStore();
        retainedReservationsSurviveCloseUntilVerifiedRelease();
        tornTailEvidenceReservationIsReleasedAfterRecovery();
        System.out.println("JournalDiskBudgetTest: PASS");
    }

    private static void rejectsInvalidAndImpossibleReservations() throws Exception {
        Path directory = Files.createTempDirectory("journal-disk-budget-invalid");
        expectIOException(() -> JournalDiskBudget.reserve(directory, -1));
        expectIOException(() -> JournalDiskBudget.reserve(directory, Long.MAX_VALUE));
        JournalDiskBudget.Lease nearestExisting = JournalDiskBudget.reserve(
                directory.resolve("missing-parent/file"), 1);
        nearestExisting.close();
    }


    private static void stableTotalQuotaDoesNotShrinkAsBytesCommit() throws Exception {
        long first = JournalDiskBudget.calculateMaximumCommittedBytes(1_000L, 700L, 100L, 200L, 100L);
        long afterCommit = JournalDiskBudget.calculateMaximumCommittedBytes(1_000L, 650L, 150L, 200L, 100L);
        require(first == 200L && afterCommit == 200L,
                "total J ceiling changed when committed bytes moved from free to allocated space");
        require(JournalDiskBudget.calculateMaximumCommittedBytes(1_000L, 1_000L, 0L, 100L, 100L) == 200L,
                "20-percent total journal ceiling was not applied");
        require(JournalDiskBudget.calculateMaximumCommittedBytes(1_000L, 100L, 100L, 200L, 100L) == 0L,
                "quota did not fail closed when protected physical headroom was exhausted");
        expectIOException(() -> JournalDiskBudget.calculateMaximumCommittedBytes(
                Long.MAX_VALUE, Long.MAX_VALUE, Long.MAX_VALUE, 0L, 0L));
    }

    private static void committedAdmissionIncludesUnopenedSiblingWorlds() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path root = Files.createTempDirectory("journal-global-committed-admission");
        Path unopenedWorldWal = root.resolve("unopened-world-dimension-2.pnxterra.wal");
        Files.write(unopenedWorldWal, new byte[17]);
        JournalCommittedDiskUsage.registerRoot(root);
        JournalCommittedDiskUsage.Snapshot inventory = JournalCommittedDiskUsage.reconcileRoot();
        FileStore store = Files.getFileStore(root);
        long committed = inventory.bytesByStore().getOrDefault(JournalCommittedDiskUsage.storeKey(store), 0L);
        require(committed == 17L,
                "global root inventory omitted a WAL belonging to a world that is not open");

        long maximum = JournalDiskBudget.calculateMaximumCommittedBytes(
                store.getTotalSpace(), store.getUsableSpace(), committed,
                Math.max(2L * GIB, store.getTotalSpace() / 5L), 1536L * 1024L * 1024L);
        Path nextWorldWal = root.resolve("next-world.pnxterra.wal");
        if (maximum <= committed) {
            expectIOException(() -> JournalDiskBudget.reserveCommitted(nextWorldWal, 1L));
            return;
        }

        long firstReservationBytes = maximum - committed;
        JournalDiskBudget.Lease first = JournalDiskBudget.reserveCommitted(nextWorldWal, firstReservationBytes);
        try {
            require(JournalDiskBudget.committedReservedBytesForTest(root) == firstReservationBytes,
                    "active committed reservations were not tracked process-wide");
            expectIOException(() -> JournalDiskBudget.reserveCommitted(nextWorldWal, 1L));
        } finally {
            first.close();
        }
        require(JournalDiskBudget.committedReservedBytesForTest(root) == 0L,
                "committed quota reservation was not released after the lease closed");
    }

    private static void ordinaryTransientWritesPreserveMaintenanceHeadroom() throws Exception {
        Path directory = Files.createTempDirectory("journal-disk-budget-maintenance-headroom");
        FileStore store = Files.getFileStore(directory);
        long safetyReserve = Math.max(2L * GIB, store.getTotalSpace() / 5L);
        long available = store.getUsableSpace() - safetyReserve - 1536L * 1024L * 1024L;
        if (available <= 1L) {
            expectIOException(() -> JournalDiskBudget.reserveTransient(directory, 1L));
            return;
        }
        JournalDiskBudget.Lease ordinary = JournalDiskBudget.reserveTransient(directory, available);
        try {
            expectIOException(() -> JournalDiskBudget.reserveTransient(directory, 1L));
        } finally {
            ordinary.close();
        }
        JournalDiskBudget.Lease maintenance =
                JournalDiskBudget.reserveMaintenance(directory, 1536L * 1024L * 1024L);
        try {
            long remaining = store.getUsableSpace() - safetyReserve - 1536L * 1024L * 1024L;
            if (remaining > 0L) {
                JournalDiskBudget.Lease small = JournalDiskBudget.reserveTransient(directory, 1L);
                small.close();
            }
        } finally {
            maintenance.close();
        }
    }

    private static void doesNotWalkPastAnUnverifiablePath() throws Exception {
        Path directory = Files.createTempDirectory("journal-disk-budget-unverifiable");
        Path requested = directory.resolve("restricted").resolve("journal.wal");
        List<Path> lookups = new ArrayList<>();
        try {
            JournalDiskBudget.findFileStore(requested, candidate -> {
                lookups.add(candidate);
                throw new AccessDeniedException(candidate.toString());
            });
            throw new AssertionError("unverifiable FileStore path unexpectedly resolved");
        } catch (AccessDeniedException expected) {
            require(lookups.equals(List.of(requested.toAbsolutePath().normalize())),
                    "FileStore lookup walked to a parent after an access-denied result: " + lookups);
        }
    }

    private static void reservationsAreSharedAcrossPathsToOneFileStore() throws Exception {
        Path directory = Files.createTempDirectory("journal-disk-budget-alias");
        Path alias = Files.createDirectories(directory.resolve("alias"));
        FileStore store = Files.getFileStore(directory);
        long safetyReserve = Math.max(2L * GIB, store.getTotalSpace() / 5L);
        long available = store.getUsableSpace() - safetyReserve - 1536L * 1024L * 1024L;
        if (available <= 2) {
            expectIOException(() -> JournalDiskBudget.reserve(directory, 1));
            return;
        }

        JournalDiskBudget.Lease first = JournalDiskBudget.reserve(directory, available - 1);
        try {
            expectIOException(() -> JournalDiskBudget.reserve(alias, 2));
        } finally {
            first.close();
        }

        JournalDiskBudget.Lease afterRelease = JournalDiskBudget.reserve(alias, 1);
        afterRelease.close();
    }


    private static void tornTailEvidenceReservationIsReleasedAfterRecovery() throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path directory = Files.createTempDirectory("journal-disk-budget-torn-tail");
        Path wal = directory.resolve("torn.wal");
        try (PlacementJournal journal = new PlacementJournal(wal)) {
            journal.appendAnchorStarted("world", new ChunkPos(0, 0));
        }

        long validSize = Files.size(wal);
        byte[] partialFrame = ByteBuffer.allocate(10)
                .putInt(0x50584A31).putInt(128).put((byte) 0x01).put((byte) 0x04).array();
        Files.write(wal, partialFrame, StandardOpenOption.APPEND);

        try (PlacementJournal recovered = new PlacementJournal(wal)) {
            require(recovered.stats().recoveredTailBytes() == partialFrame.length,
                    "recovery did not report the reserved torn-tail evidence length");
        }

        Path evidence = directory.resolve("torn.wal.torn-" + validSize);
        require(Files.size(evidence) == partialFrame.length,
                "torn-tail evidence was not preserved at its exact length");
        require(JournalDiskBudget.reservedBytesForTest(wal) == 0L,
                "successful torn-tail preservation left its disk reservation charged");
    }

    private static void retainedReservationsSurviveCloseUntilVerifiedRelease() throws Exception {
        Path directory = Files.createTempDirectory("journal-disk-budget-retained");
        Path alias = Files.createDirectories(directory.resolve("alias"));
        JournalDiskBudget.Lease retained = JournalDiskBudget.reserve(directory, 1);
        retained.retain();
        retained.close();
        require(JournalDiskBudget.reservedBytesForTest(alias) == 1,
                "close released a reservation that had been retained");

        retained.releaseRetained();
        require(JournalDiskBudget.reservedBytesForTest(directory) == 0,
                "verified cleanup did not release the retained reservation");
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("expected IOException");
        } catch (IOException expected) {
            // Expected fail-closed admission.
        }
    }

    @FunctionalInterface
    private interface IoAction {
        void run() throws Exception;
    }
}
