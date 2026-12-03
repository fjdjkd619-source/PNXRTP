package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.FileStore;
import java.nio.file.Files;
import java.nio.file.Path;

public final class JournalDiskBudgetTest {
    private static final long GIB = 1024L * 1024L * 1024L;

    private JournalDiskBudgetTest() { }

    public static void main(String[] args) throws Exception {
        rejectsInvalidAndImpossibleReservations();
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
        FileStore store = Files.getFileStore(directory);
        long safetyReserve = Math.max(2L * GIB, store.getTotalSpace() / 5L);
        long available = store.getUsableSpace() - safetyReserve;
        if (available <= 2) {
            expectIOException(() -> JournalDiskBudget.reserve(directory, 1));
            return;
        }

        JournalDiskBudget.Lease retained = JournalDiskBudget.reserve(directory, available - 1);
        retained.retain();
        retained.close();
        expectIOException(() -> JournalDiskBudget.reserve(alias, 1));

        retained.releaseRetained();
        JournalDiskBudget.Lease afterVerifiedCleanup = JournalDiskBudget.reserve(alias, 1);
        afterVerifiedCleanup.close();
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
