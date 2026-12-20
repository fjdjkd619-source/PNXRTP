package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.concurrent.atomic.AtomicReference;

/** Deterministic checks for weighted process-wide heap admission. */
public final class JournalHeapBudgetTest {
    private static final String FLOOR_PROPERTY = "pnxterra.journal.heap.nonJournalFloorBytes";

    private JournalHeapBudgetTest() { }

    public static void main(String[] args) throws Exception {
        estimatesConservativeWeightsWithoutOverflow();
        respectsNestedMemoryLimits();
        tracksAndReleasesProcessWideReservations();
        configuredNonJournalFloorFailsClosed();
        heapSnapshotRemainsValidDuringConcurrentAllocation();
        System.out.println("JournalHeapBudgetTest: PASS");
    }

    private static void respectsNestedMemoryLimits() throws Exception {
        Path root = Files.createTempDirectory("journal-cgroup");
        Path child = Files.createDirectory(root.resolve("child"));
        try {
            Files.writeString(root.resolve("memory.max"), "max");
            Files.writeString(root.resolve("memory.current"), "500");
            Files.writeString(child.resolve("memory.max"), "400");
            Files.writeString(child.resolve("memory.current"), "100");
            require(JournalHeapBudget.v2AvailableBytes(root, "child") == 300L, "child quota ignored");
            require(JournalHeapBudget.v2AvailableBytes(root, "") == null, "unlimited root misread");
            Files.writeString(root.resolve("memory.max"), "600");
            require(JournalHeapBudget.v2AvailableBytes(root, "child") == 100L, "parent usage ignored");
            Files.writeString(child.resolve("memory.current"), " ".repeat(128) + "390");
            require(JournalHeapBudget.v2AvailableBytes(root, "child") == 10L, "short control read");
            Files.writeString(child.resolve("memory.current"), "390" + " ".repeat(128) + "x");
            expectIOException(() -> JournalHeapBudget.v2AvailableBytes(root, "child"));
            Files.write(child.resolve("memory.current"), new byte[]{'1', (byte) 0xff});
            expectIOException(() -> JournalHeapBudget.v2AvailableBytes(root, "child"));
            Files.delete(child.resolve("memory.current"));
            expectIOException(() -> JournalHeapBudget.v2AvailableBytes(root, "child"));
            expectIOException(() -> JournalHeapBudget.v2AvailableBytes(root, "../other"));
        } finally {
            for (Path dir : new Path[]{child, root}) {
                Files.deleteIfExists(dir.resolve("memory.current"));
                Files.deleteIfExists(dir.resolve("memory.max"));
                Files.delete(dir);
            }
        }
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
