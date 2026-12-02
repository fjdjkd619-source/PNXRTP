package org.powernukkitx.scheduler;

import org.junit.jupiter.api.Test;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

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
}
