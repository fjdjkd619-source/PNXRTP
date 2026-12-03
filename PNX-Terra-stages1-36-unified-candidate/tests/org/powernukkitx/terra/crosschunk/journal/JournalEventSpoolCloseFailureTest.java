package org.powernukkitx.terra.crosschunk.journal;

import java.util.ArrayList;
import java.util.List;

public final class JournalEventSpoolCloseFailureTest {
    private JournalEventSpoolCloseFailureTest() { }

    public static void main(String[] args) throws Exception {
        attemptsScratchDeletionAndReservationReleaseAfterUncheckedCloseFailure();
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

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
