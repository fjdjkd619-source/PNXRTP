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
        checkpointPublicationWaitsForGlobalMaintenanceAdmission();
        startupRecoveryWaitsForGlobalMaintenanceAdmission();
        System.out.println("JournalMaintenanceGateTest: PASS");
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


    private static void checkpointPublicationWaitsForGlobalMaintenanceAdmission() throws Exception {
        Path directory = Files.createTempDirectory("journal-checkpoint-gate-test");
        PlacementJournal journal = new PlacementJournal(directory.resolve("world.wal"));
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
        }
        try {
            require(completed.await(5, TimeUnit.SECONDS), "checkpoint writer did not proceed after gate release");
            writer.join(5_000);
            require(!writer.isAlive(), "checkpoint writer did not terminate");
            if (failure.get() != null) throw new AssertionError("checkpoint writer failed", failure.get());
        } finally {
            journal.close();
            deleteTree(directory);
        }
    }

    private static void startupRecoveryWaitsForGlobalMaintenanceAdmission() throws Exception {
        Path directory = Files.createTempDirectory("journal-recovery-gate-test");
        Path wal = directory.resolve("world.wal");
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
        }
        try {
            require(completed.await(5, TimeUnit.SECONDS), "journal recovery did not proceed after gate release");
            opener.join(5_000);
            require(!opener.isAlive(), "journal opener did not terminate");
            if (failure.get() != null) throw new AssertionError("journal recovery failed", failure.get());
        } finally {
            deleteTree(directory);
        }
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
