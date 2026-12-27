package org.powernukkitx.terra.crosschunk.journal;

public final class HeapBudgetBenchCheck {
    public static void main(String[] args) throws Exception {
        if (args.length == 0) {
            try {
                JournalHeapBudget.availableBytesForTest();
                throw new AssertionError("Expected fail-closed on missing cgroup accounting");
            } catch (java.io.IOException expected) {
                if (!expected.getMessage().equals("Missing cgroup v2 memory accounting")) throw expected;
                System.out.println("PASS no opt-in: original fail-closed behaviour");
            }
            return;
        }
        long before = JournalHeapBudget.availableBytesForTest();
        if (before <= 0) throw new AssertionError("No budget");
        try (var lease = JournalHeapBudget.reserve(1024)) {
            if (JournalHeapBudget.reservedBytesForTest() != 1024) throw new AssertionError("Reservation missing");
        }
        if (JournalHeapBudget.reservedBytesForTest() != 0) throw new AssertionError("Reservation leaked");
        try {
            JournalHeapBudget.reserve(Long.MAX_VALUE);
            throw new AssertionError("Oversized reservation accepted");
        } catch (java.io.IOException expected) {
            if (!expected.getMessage().startsWith("Process-wide journal heap admission denied")) throw expected;
        }
        System.out.println("PASS explicit opt-in: heap admission, release and oversized denial; available=" + before);
    }
}
