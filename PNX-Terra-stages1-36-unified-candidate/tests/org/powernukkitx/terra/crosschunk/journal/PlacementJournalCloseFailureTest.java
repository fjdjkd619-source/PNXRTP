package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

public final class PlacementJournalCloseFailureTest {
    private PlacementJournalCloseFailureTest() { }

    public static void main(String[] args) throws Exception {
        attemptsEveryCloseActionAfterUncheckedFailure();
        System.out.println("PlacementJournalCloseFailureTest: PASS");
    }

    private static void attemptsEveryCloseActionAfterUncheckedFailure() throws Exception {
        List<Integer> order = new ArrayList<>();
        AssertionError primary = new AssertionError("channel force failed");
        try {
            PlacementJournal.closeResources(
                    () -> {
                        order.add(1);
                        throw primary;
                    },
                    () -> {
                        order.add(2);
                        throw new IOException("history close failed");
                    },
                    () -> {
                        order.add(3);
                        throw new IllegalStateException("index close failed");
                    },
                    () -> order.add(4),
                    () -> order.add(5),
                    () -> order.add(6));
            throw new AssertionError("close failure was swallowed");
        } catch (AssertionError expected) {
            require(expected == primary, "first Error was not preserved as the primary failure");
            require(expected.getSuppressed().length == 2,
                    "later IOException/runtime failures were not attached as suppressed");
            require(expected.getSuppressed()[0] instanceof IOException,
                    "later IOException was not preserved");
            require(expected.getSuppressed()[1] instanceof IllegalStateException,
                    "later RuntimeException was not preserved");
        }
        require(order.equals(List.of(1, 2, 3, 4, 5, 6)),
                "close sequence stopped before attempting every owned resource: " + order);
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
