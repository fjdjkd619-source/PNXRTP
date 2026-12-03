package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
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

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
