package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

/** Checks the real production scope, including zero-sized and foreign-thread leases. */
public final class RecoveryEnvelopeScopeTest {
    private static final long MIB = 1024L * 1024L;

    @SuppressWarnings("try") // Explicit double close verifies idempotence; not accidental resource cleanup.
    public static void main(String[] args) throws Exception {
        long initial = JournalHeapBudget.reservedBytesForTest();
        try (var gate = JournalMaintenanceGate.acquire();
             var parent = JournalHeapBudget.reserve(64 * MIB)) {
            try (var scope = JournalHeapBudget.borrowRecoveryEnvelope(parent)) {
                try (var child = JournalHeapBudget.reserve(40 * MIB);
                     var zero = JournalHeapBudget.reserve(0)) {
                    require(JournalHeapBudget.reservedBytesForTest() == initial + 64 * MIB, "double counted children");
                    try {
                        JournalHeapBudget.reserve(25 * MIB);
                        throw new AssertionError("borrow exceeded parent envelope");
                    } catch (IOException expected) { }
                    reject(scope::close, "scope closed with live children");
                    reject(parent::close, "parent closed mid-scope");
                    reject(() -> JournalHeapBudget.borrowRecoveryEnvelope(parent), "nested scope admitted");

                    var entered = new CountDownLatch(1);
                    var release = new CountDownLatch(1);
                    var foreign = new FutureTask<Void>(() -> {
                        reject(parent::close, "foreign thread closed parent");
                        reject(child::close, "foreign thread closed child");
                        reject(scope::close, "foreign thread closed scope");
                        try (var own = JournalHeapBudget.reserve(4 * MIB)) {
                            entered.countDown();
                            require(release.await(10, TimeUnit.SECONDS), "foreign waiter timeout");
                        }
                        return null;
                    });
                    var thread = new Thread(foreign, "foreign-recovery-budget-test");
                    thread.start();
                    try {
                        require(entered.await(10, TimeUnit.SECONDS), "foreign reservation not admitted");
                        require(JournalHeapBudget.reservedBytesForTest() == initial + 68 * MIB,
                                "foreign thread consumed recovery parent");
                    } finally {
                        release.countDown();
                        foreign.get(10, TimeUnit.SECONDS);
                    }
                    child.close();
                    child.close();
                    reject(scope::close, "zero-sized child was lost from lifecycle");
                }
                try (var reused = JournalHeapBudget.reserve(64 * MIB)) {
                    require(JournalHeapBudget.reservedBytesForTest() == initial + 64 * MIB, "parent not reusable");
                }
            }
        }
        require(JournalHeapBudget.reservedBytesForTest() == initial, "heap budget leaked");

        // Exercise the real gate's recovery lease rather than only the direct budget helper.
        var directory = Files.createTempDirectory("production-recovery-envelope");
        try (var maintenance = JournalMaintenanceGate.acquireForRecovery()) {
            maintenance.reserveForRecovery(directory.resolve("fixture.wal"), 64 * MIB);
            try (var scope = maintenance.borrowForRecovery()) {
                reject(maintenance::close, "gate released while its envelope was borrowed");
                require(JournalMaintenanceGate.isHeldByCurrentThread(), "gate owner disappeared");
                require(JournalMaintenanceGate.tryAcquire() == null, "gate became available during recovery");
                try (var child = JournalHeapBudget.reserve(4 * MIB)) {
                    require(JournalHeapBudget.reservedBytesForTest() == initial + 64 * MIB, "gate lost its envelope");
                }
            }
        } finally {
            Files.delete(directory);
        }
        require(JournalHeapBudget.reservedBytesForTest() == initial, "gate heap reservation leaked");
        try (var next = JournalMaintenanceGate.acquire()) {
            require(JournalMaintenanceGate.isHeldByCurrentThread(), "gate not reusable");
        }
        System.out.println("RecoveryEnvelopeScopeTest: PASS (owner, cap, zero-child, global visibility, gate lifecycle)");
    }

    private static void reject(Runnable action, String message) {
        try {
            action.run();
            throw new AssertionError(message);
        } catch (IllegalStateException expected) { }
    }

    private static void require(boolean good, String message) {
        if (!good) throw new AssertionError(message);
    }
}
