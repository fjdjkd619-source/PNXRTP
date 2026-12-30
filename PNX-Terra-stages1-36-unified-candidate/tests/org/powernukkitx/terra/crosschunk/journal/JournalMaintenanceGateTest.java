package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;

public final class JournalMaintenanceGateTest {
    private JournalMaintenanceGateTest() { }

    public static void main(String[] args) throws Exception {
        serializesConcurrentMaintenanceAcrossThreads();
        interruptedWaiterFailsClosedAndRestoresInterrupt();
        nestedAdmissionNeverWaitsForAnotherMaintenanceOwner();
        Path sharedRoot = Files.createTempDirectory("journal-maintenance-gate-test");
        try {
            checkpointPublicationWaitsForGlobalMaintenanceAdmission(sharedRoot);
            startupRecoveryWaitsForGlobalMaintenanceAdmission(sharedRoot);
            onlyEmptyOpenUsesSmallReservation(sharedRoot);
        } finally {
            deleteTree(sharedRoot);
        }
        System.out.println("JournalMaintenanceGateTest: PASS");
    }

    private static void onlyEmptyOpenUsesSmallReservation(Path directory) throws Exception {
        long available = JournalHeapBudget.availableBytesForTest();
        long held = Math.max(0L, available - 256L * 1024 * 1024);
        JournalHeapBudget.Lease pressure = JournalHeapBudget.reserve(held);
        Path wal = directory.resolve("empty.wal");
        try {
            try (PlacementJournal journal = new PlacementJournal(wal)) {
                require(journal.checkpointSnapshot().events().isEmpty(), "new WAL had events");
            }
            for (String suffix : new String[]{".checkpoint", ".compact", ""}) {
                Path input = directory.resolve("empty.wal" + suffix);
                Files.write(input, new byte[]{1});
                try {
                    try (PlacementJournal journal = new PlacementJournal(wal)) {
                        throw new AssertionError("recovery bypassed full admission: " + journal);
                    }
                } catch (IOException expected) {
                    require(expected.getMessage().contains("journal heap admission denied"),
                            "recovery started without full admission: " + expected);
                    require(Files.size(input) == 1, "denied recovery modified input");
                } finally {
                    Files.delete(input);
                }
            }
        } finally {
            pressure.close();
        }
        require(JournalHeapBudget.reservedBytesForTest() == 0, "leaked startup reservation");
    }

    private static void serializesConcurrentMaintenanceAcrossThreads() throws Exception {
        JournalMaintenanceGate.Lease first = JournalMaintenanceGate.acquire();
        CountDownLatch attempting = new CountDownLatch(1);
        CountDownLatch entered = new CountDownLatch(1);
        AtomicReference<Throwable> failure = new AtomicReference<>();
        Thread waiter = new Thread(() -> {
            attempting.countDown();
            JournalMaintenanceGate.Lease lease = null;
            try {
                lease = JournalMaintenanceGate.acquire();
                entered.countDown();
            } catch (Throwable problem) {
                failure.set(problem);
            } finally {
                if (lease != null) lease.close();
            }
        }, "journal-maintenance-waiter");
        waiter.start();
        try {
            require(attempting.await(5, TimeUnit.SECONDS), "second maintenance task did not start");
            require(!entered.await(100, TimeUnit.MILLISECONDS),
                    "second maintenance task entered while first lease was held");
        } finally {
            first.close();
        }
        require(entered.await(5, TimeUnit.SECONDS), "waiting maintenance task did not enter after release");
        waiter.join(5_000);
        require(!waiter.isAlive(), "maintenance waiter did not terminate");
        if (failure.get() != null) throw new AssertionError("maintenance waiter failed", failure.get());
    }

    private static void interruptedWaiterFailsClosedAndRestoresInterrupt() throws Exception {
        JournalMaintenanceGate.Lease first = JournalMaintenanceGate.acquire();
        CountDownLatch attempting = new CountDownLatch(1);
        AtomicBoolean interruptedFlag = new AtomicBoolean();
        AtomicBoolean rejected = new AtomicBoolean();
        Thread waiter = new Thread(() -> {
            attempting.countDown();
            try {
                JournalMaintenanceGate.Lease lease = JournalMaintenanceGate.acquire();
                lease.close();
            } catch (IOException expected) {
                rejected.set(true);
                interruptedFlag.set(Thread.currentThread().isInterrupted());
            }
        }, "journal-maintenance-interrupted-waiter");
        waiter.start();
        try {
            require(attempting.await(5, TimeUnit.SECONDS), "interrupted waiter did not start");
            waiter.interrupt();
            waiter.join(5_000);
            require(!waiter.isAlive(), "interrupted waiter did not terminate");
        } finally {
            first.close();
        }
        require(rejected.get(), "interrupted maintenance waiter was not rejected");
        require(interruptedFlag.get(), "interrupted status was not restored");
    }

    private static void nestedAdmissionNeverWaitsForAnotherMaintenanceOwner() throws Exception {
        JournalMaintenanceGate.Lease first = JournalMaintenanceGate.acquire();
        try {
            require(JournalMaintenanceGate.tryAcquire() == null,
                    "nested journal admission waited or entered while another maintenance task was active");
        } finally {
            first.close();
        }
        JournalMaintenanceGate.Lease afterRelease = JournalMaintenanceGate.tryAcquire();
        require(afterRelease != null, "nonblocking admission did not succeed after release");
        afterRelease.close();
    }


    private static void checkpointPublicationWaitsForGlobalMaintenanceAdmission(Path directory)
            throws Exception {
        PlacementJournal journal = new PlacementJournal(directory.resolve("checkpoint-world.wal"));
        JournalMaintenanceGate.Lease held = JournalMaintenanceGate.acquire();
        CountDownLatch attempting = new CountDownLatch(1);
        CountDownLatch completed = new CountDownLatch(1);
        AtomicReference<Throwable> failure = new AtomicReference<>();
        Thread writer = new Thread(() -> {
            attempting.countDown();
            try {
                journal.writeCheckpoint(directory.resolve("standalone.checkpoint"));
                completed.countDown();
            } catch (Throwable problem) {
                failure.set(problem);
            }
        }, "journal-checkpoint-admission-waiter");
        try {
            writer.start();
            require(attempting.await(5, TimeUnit.SECONDS), "checkpoint writer did not start");
            require(!completed.await(100, TimeUnit.MILLISECONDS),
                    "standalone checkpoint bypassed the process-wide maintenance gate");
        } finally {
            held.close();
            writer.join(5_000);
            journal.close();
        }
        require(!writer.isAlive(), "checkpoint writer did not terminate");
        require(completed.getCount() == 0, "checkpoint writer did not proceed after gate release");
        if (failure.get() != null) throw new AssertionError("checkpoint writer failed", failure.get());
    }

    private static void startupRecoveryWaitsForGlobalMaintenanceAdmission(Path directory)
            throws Exception {
        Path wal = directory.resolve("recovery-world.wal");
        PlacementJournal initial = new PlacementJournal(wal);
        initial.close();

        JournalMaintenanceGate.Lease held = JournalMaintenanceGate.acquire();
        CountDownLatch attempting = new CountDownLatch(1);
        CountDownLatch completed = new CountDownLatch(1);
        AtomicReference<Throwable> failure = new AtomicReference<>();
        Thread opener = new Thread(() -> {
            attempting.countDown();
            PlacementJournal reopened = null;
            try {
                reopened = new PlacementJournal(wal);
                completed.countDown();
            } catch (Throwable problem) {
                failure.set(problem);
            } finally {
                if (reopened != null) {
                    try { reopened.close(); } catch (Throwable problem) { failure.set(problem); }
                }
            }
        }, "journal-recovery-admission-waiter");
        try {
            opener.start();
            require(attempting.await(5, TimeUnit.SECONDS), "journal opener did not start");
            require(!completed.await(100, TimeUnit.MILLISECONDS),
                    "startup recovery bypassed the process-wide maintenance gate");
        } finally {
            held.close();
            opener.join(5_000);
        }
        require(!opener.isAlive(), "journal opener did not terminate");
        require(completed.getCount() == 0, "journal recovery did not proceed after gate release");
        if (failure.get() != null) throw new AssertionError("journal recovery failed", failure.get());
    }

    private static void deleteTree(Path root) throws IOException {
        if (!Files.exists(root)) return;
        try (var paths = Files.walk(root)) {
            for (Path path : paths.sorted(Comparator.reverseOrder()).toList())
                Files.deleteIfExists(path);
        }
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
