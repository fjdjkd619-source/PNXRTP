package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.AccessDeniedException;
import java.nio.file.FileStore;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

public final class JournalDiskBudgetTest {
    private static final long GIB = 1024L * 1024L * 1024L;

    private JournalDiskBudgetTest() { }

    public static void main(String[] args) throws Exception {
        rejectsInvalidAndImpossibleReservations();
        doesNotWalkPastAnUnverifiablePath();
        reservationsAreSharedAcrossPathsToOneFileStore();
        retainedReservationsSurviveCloseUntilVerifiedRelease();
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
        long available = store.getUsableSpace() - safetyReserve;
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
