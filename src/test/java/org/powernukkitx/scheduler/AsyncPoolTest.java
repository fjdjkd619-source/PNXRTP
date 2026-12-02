package org.powernukkitx.scheduler;

import org.junit.jupiter.api.Test;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class AsyncPoolTest {

    @Test
    void workerCountRemainsBoundedUnderConcurrentSubmission() throws InterruptedException {
        AsyncPool pool = new AsyncPool(1);
        int taskCount = 32;
        CountDownLatch completed = new CountDownLatch(taskCount);
        AtomicInteger active = new AtomicInteger();
        AtomicInteger maximumActive = new AtomicInteger();

        try {
            for (int i = 0; i < taskCount; i++) {
                pool.execute(() -> {
                    int current = active.incrementAndGet();
                    maximumActive.accumulateAndGet(current, Math::max);
                    try {
                        Thread.sleep(5);
                    } catch (InterruptedException exception) {
                        Thread.currentThread().interrupt();
                    } finally {
                        active.decrementAndGet();
                        completed.countDown();
                    }
                });
            }

            assertTrue(completed.await(5, TimeUnit.SECONDS));
            assertEquals(1, maximumActive.get());
            assertEquals(1, pool.getMaximumPoolSize());
            assertEquals(256, pool.getQueue().remainingCapacity());
        } finally {
            pool.shutdownNow();
        }
    }

    @Test
    void saturatedQueueAppliesBackpressureWithoutGrowingOrDroppingTasks() throws InterruptedException {
        AsyncPool pool = new AsyncPool(1);
        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        CountDownLatch queuedTasksCompleted = new CountDownLatch(256);
        AtomicBoolean overflowRanOnSubmittingThread = new AtomicBoolean();
        Thread submittingThread = Thread.currentThread();

        try {
            pool.execute(() -> {
                workerStarted.countDown();
                try {
                    releaseWorker.await();
                } catch (InterruptedException exception) {
                    Thread.currentThread().interrupt();
                }
            });
            assertTrue(workerStarted.await(5, TimeUnit.SECONDS));

            for (int i = 0; i < 256; i++) {
                pool.execute(queuedTasksCompleted::countDown);
            }

            assertEquals(256, pool.getQueue().size());
            pool.execute(() -> overflowRanOnSubmittingThread.set(Thread.currentThread() == submittingThread));

            assertTrue(overflowRanOnSubmittingThread.get());
            assertEquals(256, pool.getQueue().size());

            // A plugin task that fails during caller-runs backpressure must not throw
            // through ServerScheduler.runTasks() and abort the server heartbeat.
            assertDoesNotThrow(() -> pool.execute(() -> {
                throw new IllegalStateException("simulated plugin task failure");
            }));
            assertEquals(256, pool.getQueue().size());

            releaseWorker.countDown();
            assertTrue(queuedTasksCompleted.await(5, TimeUnit.SECONDS));
        } finally {
            releaseWorker.countDown();
            pool.shutdownNow();
        }
    }
}
