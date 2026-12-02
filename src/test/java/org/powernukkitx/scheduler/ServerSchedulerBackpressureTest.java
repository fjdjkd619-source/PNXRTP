package org.powernukkitx.scheduler;

import org.junit.jupiter.api.Test;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.assertThrows;

class ServerSchedulerBackpressureTest {

    @Test
    void saturatedPoolDefersOneShotTaskUntilNextHeartbeatWithoutRunningOnTickThread()
            throws InterruptedException {
        AsyncPool pool = new AsyncPool(1);
        ServerScheduler scheduler = new ServerScheduler(pool);
        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        CountDownLatch queuedTasksCompleted = new CountDownLatch(256);
        CountDownLatch scheduledTaskCompleted = new CountDownLatch(1);
        AtomicBoolean taskRanOnTickThread = new AtomicBoolean();
        Thread tickThread = Thread.currentThread();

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

            scheduler.scheduleTask(() -> {
                taskRanOnTickThread.set(Thread.currentThread() == tickThread);
                scheduledTaskCompleted.countDown();
            }, true);

            scheduler.mainThreadHeartbeat(0);
            assertEquals(1, scheduler.getQueueSize());
            assertEquals(1L, scheduledTaskCompleted.getCount());
            assertFalse(taskRanOnTickThread.get());

            releaseWorker.countDown();
            assertTrue(queuedTasksCompleted.await(5, TimeUnit.SECONDS));
            long drainDeadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(5);
            while ((pool.getActiveCount() != 0 || !pool.getQueue().isEmpty())
                    && System.nanoTime() < drainDeadline) {
                Thread.sleep(1);
            }
            assertEquals(0, pool.getActiveCount());
            assertTrue(pool.getQueue().isEmpty());

            scheduler.mainThreadHeartbeat(1);
            assertTrue(scheduledTaskCompleted.await(5, TimeUnit.SECONDS));
            assertFalse(taskRanOnTickThread.get());
            assertEquals(0, scheduler.getQueueSize());
        } finally {
            releaseWorker.countDown();
            scheduler.close();
            pool.shutdownNow();
        }
    }

    @Test
    void directSupplyAsyncReportsSaturationAndReleasesInFlightAccounting() throws InterruptedException {
        AsyncPool pool = new AsyncPool(1);
        ServerScheduler scheduler = new ServerScheduler(pool);
        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);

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
                pool.execute(() -> { });
            }

            assertThrows(java.util.concurrent.RejectedExecutionException.class,
                    () -> scheduler.supplyAsync(() -> "must be rejected"));
            assertFalse(scheduler.hasPendingAsyncTasks());
        } finally {
            releaseWorker.countDown();
            scheduler.close();
            pool.shutdownNow();
        }
    }

    @Test
    void saturatedRepeatingTaskRetriesOnItsConfiguredPeriod() throws InterruptedException {
        AsyncPool pool = new AsyncPool(1);
        ServerScheduler scheduler = new ServerScheduler(pool);
        CountDownLatch workerStarted = new CountDownLatch(1);
        CountDownLatch releaseWorker = new CountDownLatch(1);
        CountDownLatch queuedTasksCompleted = new CountDownLatch(256);
        CountDownLatch repeatingTaskCompleted = new CountDownLatch(1);
        AtomicBoolean taskRan = new AtomicBoolean();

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

            scheduler.scheduleRepeatingTask(() -> {
                taskRan.set(true);
                repeatingTaskCompleted.countDown();
            }, 5, true);
            scheduler.mainThreadHeartbeat(0);
            assertFalse(taskRan.get());

            releaseWorker.countDown();
            assertTrue(queuedTasksCompleted.await(5, TimeUnit.SECONDS));
            long drainDeadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(5);
            while ((pool.getActiveCount() != 0 || !pool.getQueue().isEmpty())
                    && System.nanoTime() < drainDeadline) {
                Thread.sleep(1);
            }
            assertEquals(0, pool.getActiveCount());
            assertTrue(pool.getQueue().isEmpty());

            for (int tick = 1; tick < 5; tick++) {
                scheduler.mainThreadHeartbeat(tick);
                assertFalse(taskRan.get());
            }
            scheduler.mainThreadHeartbeat(5);
            assertTrue(repeatingTaskCompleted.await(5, TimeUnit.SECONDS));
            assertTrue(taskRan.get());
        } finally {
            releaseWorker.countDown();
            scheduler.close();
            pool.shutdownNow();
        }
    }

    @Test
    void cancelAllTasksClearsPendingAndDeferredHandlers() {
        AsyncPool pool = new AsyncPool(1);
        ServerScheduler scheduler = new ServerScheduler(pool);
        try {
            TaskHandler pendingTask = scheduler.scheduleDelayedTask(() -> { }, 100, true);
            assertTrue(scheduler.isQueued(pendingTask.getTaskId()));
            assertEquals(1, scheduler.getQueueSize());

            scheduler.cancelAllTasks();

            assertFalse(scheduler.isQueued(pendingTask.getTaskId()));
            assertEquals(0, scheduler.getQueueSize());
        } finally {
            scheduler.close();
            pool.shutdownNow();
        }
    }

}
