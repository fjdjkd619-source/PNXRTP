package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

public final class JournalEventSpoolCloseFailureTest {
    private JournalEventSpoolCloseFailureTest() { }

    public static void main(String[] args) throws Exception {
        attemptsScratchDeletionAndReservationReleaseAfterUncheckedCloseFailure();
        retainsReservationWhenScratchDeletionFails();
        System.out.println("JournalEventSpoolCloseFailureTest: PASS");
    }

    private static void attemptsScratchDeletionAndReservationReleaseAfterUncheckedCloseFailure()
            throws Exception {
        List<Integer> order = new ArrayList<>();
        boolean[] outputReferenceCleared = {false};
        boolean[] scratchDeleted = {false};
        boolean[] reservationReleased = {false};
        AssertionError primary = new AssertionError("spool output close failed");

        try {
            JournalEventSpool.closeActions(
                    () -> {
                        order.add(1);
                        outputReferenceCleared[0] = true;
                        throw primary;
                    },
                    () -> {
                        require(outputReferenceCleared[0],
                                "scratch deletion ran before output reference was cleared");
                        order.add(2);
                        scratchDeleted[0] = true;
                    },
                    () -> {
                        require(scratchDeleted[0],
                                "reservation release ran before scratch deletion");
                        order.add(3);
                        reservationReleased[0] = true;
                    });
            throw new AssertionError("close failure was swallowed");
        } catch (AssertionError expected) {
            require(expected == primary, "first Error was not preserved as primary failure");
            require(expected.getSuppressed().length == 0,
                    "unexpected suppressed failures were attached");
        }

        require(order.equals(List.of(1, 2, 3)),
                "spool cleanup stopped before all actions: " + order);
        require(outputReferenceCleared[0], "output reference was not cleared");
        require(scratchDeleted[0], "scratch deletion action was skipped");
        require(reservationReleased[0], "retained reservation release action was skipped");
    }

    private static void retainsReservationWhenScratchDeletionFails() throws Exception {
        Path parent = Files.createTempDirectory("journal-spool-delete-failure");
        Path scratch = Files.createDirectory(parent.resolve("scratch"));
        Files.writeString(scratch.resolve("child"), "keep directory non-empty");
        boolean[] deletionVerified = {false};
        boolean[] reservationReleased = {false};

        try {
            JournalEventSpool.closeActions(
                    () -> deletionVerified[0] = JournalEventSpool.deleteScratchFile(scratch),
                    () -> {
                        if (deletionVerified[0]) reservationReleased[0] = true;
                    });
            throw new AssertionError("non-empty scratch directory deletion unexpectedly succeeded");
        } catch (IOException expected) {
            require(Files.exists(scratch), "scratch directory unexpectedly disappeared");
            require(!deletionVerified[0], "failed deletion was marked as verified");
            require(!reservationReleased[0],
                    "retained disk reservation was released after failed deletion");
        } finally {
            Files.deleteIfExists(scratch.resolve("child"));
            Files.deleteIfExists(scratch);
            Files.deleteIfExists(parent);
        }
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
