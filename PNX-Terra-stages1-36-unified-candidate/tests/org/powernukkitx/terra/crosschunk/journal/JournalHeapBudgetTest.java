package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.util.concurrent.atomic.AtomicReference;

/** Deterministic checks for weighted process-wide heap admission. */
public final class JournalHeapBudgetTest {
    private static final String FLOOR_PROPERTY = "pnxterra.journal.heap.nonJournalFloorBytes";

    private JournalHeapBudgetTest() { }

    public static void main(String[] args) throws Exception {
        estimatesConservativeWeightsWithoutOverflow();
        tracksAndReleasesProcessWideReservations();
        configuredNonJournalFloorFailsClosed();
        heapSnapshotRemainsValidDuringConcurrentAllocation();
        System.out.println("JournalHeapBudgetTest: PASS");
    }

    private static void estimatesConservativeWeightsWithoutOverflow() throws Exception {
        require(JournalHeapBudget.estimateWeight(1024L, 3L, 64L) == 3136L,
                "encoded expansion weight was not calculated correctly");
        expectIOException(() -> JournalHeapBudget.estimateWeight(Long.MAX_VALUE, 2L, 0L));
        expectIOException(() -> JournalHeapBudget.estimateWeight(-1L, 2L, 0L));
        expectIOException(() -> JournalHeapBudget.estimateWeight(1L, 0L, 0L));
    }

    private static void tracksAndReleasesProcessWideReservations() throws Exception {
        JournalHeapBudget.resetForTest();
        long available = JournalHeapBudget.availableBytesForTest();
        if (available < 4L) {
            expectIOException(() -> JournalHeapBudget.reserve(1L));
            return;
        }
        long firstBytes = Math.max(1L, available / 2L);
        JournalHeapBudget.Lease first = JournalHeapBudget.reserve(firstBytes);
        try {
            require(JournalHeapBudget.reservedBytesForTest() == firstBytes,
                    "process-wide heap reservation was not recorded");
            expectIOException(() -> JournalHeapBudget.reserve(available));
        } finally {
            first.close();
        }
        require(JournalHeapBudget.reservedBytesForTest() == 0L,
                "process-wide heap reservation was not released");
        first.close();
        require(JournalHeapBudget.reservedBytesForTest() == 0L,
                "heap lease close was not idempotent");
    }

    private static void configuredNonJournalFloorFailsClosed() throws Exception {
        JournalHeapBudget.resetForTest();
        String previous = System.getProperty(FLOOR_PROPERTY);
        try {
            System.setProperty(FLOOR_PROPERTY, Long.toString(Runtime.getRuntime().maxMemory()));
            expectIOException(() -> JournalHeapBudget.reserve(1L));
        } finally {
            if (previous == null) System.clearProperty(FLOOR_PROPERTY);
            else System.setProperty(FLOOR_PROPERTY, previous);
        }
    }

    private static void heapSnapshotRemainsValidDuringConcurrentAllocation() throws Exception {
        AtomicReference<Throwable> allocationFailure = new AtomicReference<>();
        java.util.concurrent.atomic.AtomicLong checksum = new java.util.concurrent.atomic.AtomicLong();
        Thread allocator = new Thread(() -> {
            try {
                for (int i = 0; i < 512; i++) {
                    byte[] pressure = new byte[64 * 1024];
                    pressure[0] = (byte) i;
                    checksum.addAndGet(pressure[0]);
                }
            } catch (Throwable failure) {
                allocationFailure.set(failure);
            }
        }, "journal-heap-snapshot-test");
        allocator.start();
        for (int i = 0; i < 256; i++) {
            require(JournalHeapBudget.availableBytesForTest() >= 0L,
                    "heap admission returned a negative available-byte count");
        }
        allocator.join();
        if (allocationFailure.get() != null) {
            throw new AssertionError("concurrent heap allocation failed", allocationFailure.get());
        }
        require(checksum.get() != 0L, "allocation pressure was not observed");
    }

    private static void expectIOException(IoAction action) throws Exception {
        try {
            action.run();
            throw new AssertionError("Expected IOException");
        } catch (IOException expected) {
            // Expected fail-closed admission.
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
