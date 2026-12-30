package org.powernukkitx.scheduler;

import org.junit.jupiter.api.Test;
import org.powernukkitx.plugin.Plugin;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.lang.reflect.Proxy;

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

    @Test
    void asynchronousTaskReceivesActualScheduledTick() throws InterruptedException {
        AsyncPool pool = new AsyncPool(1);
        ServerScheduler scheduler = new ServerScheduler(pool);
        CountDownLatch completed = new CountDownLatch(1);
        AtomicInteger observedTick = new AtomicInteger(-1);
        try {
            Task task = new Task() {
                @Override
                public void onRun(int currentTick) {
                    observedTick.set(currentTick);
                    completed.countDown();
                }
            };
            scheduler.scheduleDelayedTask(task, 0, true);
            scheduler.mainThreadHeartbeat(42);

            assertTrue(completed.await(5, TimeUnit.SECONDS));
            assertEquals(42, observedTick.get());
        } finally {
            scheduler.close();
            pool.shutdownNow();
        }
    }

    @Test
    void concurrentCancellationInvokesOnCancelOnlyOnce() throws InterruptedException {
        AsyncPool pool = new AsyncPool(1);
        ServerScheduler scheduler = new ServerScheduler(pool);
        CountDownLatch ready = new CountDownLatch(2);
        CountDownLatch start = new CountDownLatch(1);
        AtomicInteger cancelCalls = new AtomicInteger();
        try {
            Task task = new Task() {
                @Override
                public void onRun(int currentTick) {
                }

                @Override
                public void onCancel() {
                    cancelCalls.incrementAndGet();
                }
            };
            TaskHandler handler = scheduler.scheduleDelayedTask(task, 100);
            Runnable directCancel = () -> {
                ready.countDown();
                try {
                    start.await();
                } catch (InterruptedException exception) {
                    Thread.currentThread().interrupt();
                }
                handler.cancel();
            };
            Runnable schedulerCancel = () -> {
                ready.countDown();
                try {
                    start.await();
                } catch (InterruptedException exception) {
                    Thread.currentThread().interrupt();
                }
                scheduler.cancelTask(handler.getTaskId());
            };
            Thread first = new Thread(directCancel);
            Thread second = new Thread(schedulerCancel);
            first.start();
            second.start();
            assertTrue(ready.await(5, TimeUnit.SECONDS));
            start.countDown();
            first.join(5000);
            second.join(5000);

            assertFalse(first.isAlive());
            assertFalse(second.isAlive());
            assertEquals(1, cancelCalls.get());
            assertTrue(handler.isCancelled());
        } finally {
            scheduler.close();
            pool.shutdownNow();
        }
    }

    @Test
    void closeCancelsQueuedTasksAndRejectsNewRegistrations() {
        AsyncPool pool = new AsyncPool(1);
        ServerScheduler scheduler = new ServerScheduler(pool);
        AtomicInteger cancelCalls = new AtomicInteger();
        Task queuedTask = new Task() {
            @Override
            public void onRun(int currentTick) {
            }

            @Override
            public void onCancel() {
                cancelCalls.incrementAndGet();
            }
        };
        TaskHandler handler = scheduler.scheduleDelayedTask(queuedTask, 100);
        try {
            scheduler.close();

            assertTrue(handler.isCancelled());
            assertEquals(1, cancelCalls.get());
            assertEquals(0, scheduler.getQueueSize());
            assertFalse(scheduler.isQueued(handler.getTaskId()));
            assertThrows(java.util.concurrent.RejectedExecutionException.class,
                    () -> scheduler.scheduleTask(() -> { }));
        } finally {
            pool.shutdownNow();
        }
    }

    @Test
    void naturallyCompletedSynchronousTaskDoesNotInvokeOnCancel() {
        AsyncPool pool = new AsyncPool(1);
        ServerScheduler scheduler = new ServerScheduler(pool);
        AtomicInteger runCalls = new AtomicInteger();
        AtomicInteger cancelCalls = new AtomicInteger();
        Task task = new Task() {
            @Override
            public void onRun(int currentTick) {
                runCalls.incrementAndGet();
            }

            @Override
            public void onCancel() {
                cancelCalls.incrementAndGet();
            }
        };
        try {
            TaskHandler handler = scheduler.scheduleTask(task);
            scheduler.mainThreadHeartbeat(0);

            assertEquals(1, runCalls.get());
            assertEquals(0, cancelCalls.get());
            assertFalse(scheduler.isQueued(handler.getTaskId()));
        } finally {
            scheduler.close();
            pool.shutdownNow();
        }
    }

    @Test
    void naturallyCompletedAsynchronousTaskDoesNotInvokeOnCancel() throws InterruptedException {
        AsyncPool pool = new AsyncPool(1);
        ServerScheduler scheduler = new ServerScheduler(pool);
        CountDownLatch completed = new CountDownLatch(1);
        AtomicInteger cancelCalls = new AtomicInteger();
        Task task = new Task() {
            @Override
            public void onRun(int currentTick) {
                completed.countDown();
            }

            @Override
            public void onCancel() {
                cancelCalls.incrementAndGet();
            }
        };
        try {
            TaskHandler handler = scheduler.scheduleTask(task, true);
            scheduler.mainThreadHeartbeat(0);

            assertTrue(completed.await(5, TimeUnit.SECONDS));
            assertEquals(0, cancelCalls.get());
            assertFalse(scheduler.isQueued(handler.getTaskId()));
        } finally {
            scheduler.close();
            pool.shutdownNow();
        }
    }

    @Test
    void cancellingPluginImmediatelyRemovesItsScheduledHandlers() {
        AsyncPool pool = new AsyncPool(1);
        ServerScheduler scheduler = new ServerScheduler(pool);
        AtomicInteger cancelCalls = new AtomicInteger();
        Plugin plugin = (Plugin) Proxy.newProxyInstance(
                Plugin.class.getClassLoader(),
                new Class<?>[]{Plugin.class},
                (proxy, method, args) -> switch (method.getName()) {
                    case "isDisabled" -> false;
                    case "isEnabled" -> true;
                    case "equals" -> proxy == args[0];
                    case "hashCode" -> System.identityHashCode(proxy);
                    case "toString" -> "SchedulerTestPlugin";
                    default -> null;
                });
        Task task = new Task() {
            @Override
            public void onRun(int currentTick) {
            }

            @Override
            public void onCancel() {
                cancelCalls.incrementAndGet();
            }
        };
        try {
            TaskHandler handler = scheduler.scheduleDelayedTask(plugin, task, 100, true);
            assertTrue(scheduler.isQueued(handler.getTaskId()));

            scheduler.cancelTask(plugin);

            assertFalse(scheduler.isQueued(handler.getTaskId()));
            assertTrue(handler.isCancelled());
            assertEquals(1, cancelCalls.get());
        } finally {
            scheduler.close();
            pool.shutdownNow();
        }
    }


    @Test
    void scheduledTasksSurviveMultiTickCounterRollover() {
        AsyncPool pool = new AsyncPool(1);
        ServerScheduler scheduler = new ServerScheduler(pool);
        AtomicInteger firstTaskRuns = new AtomicInteger();
        AtomicInteger secondTaskRuns = new AtomicInteger();
        AtomicInteger thirdTaskRuns = new AtomicInteger();
        try {
            scheduler.mainThreadHeartbeat(Integer.MAX_VALUE - 1);
            scheduler.scheduleDelayedTask(firstTaskRuns::incrementAndGet, 3);
            scheduler.scheduleDelayedTask(secondTaskRuns::incrementAndGet, 4);
            scheduler.scheduleDelayedTask(thirdTaskRuns::incrementAndGet, 5);

            // Three ticks elapse across the signed integer boundary while three
            // distinct due ticks are present in the timing queue.
            scheduler.mainThreadHeartbeat(Integer.MIN_VALUE + 1);
            assertEquals(1, firstTaskRuns.get());
            assertEquals(0, secondTaskRuns.get());
            assertEquals(0, thirdTaskRuns.get());

            scheduler.mainThreadHeartbeat(Integer.MIN_VALUE + 2);
            assertEquals(1, secondTaskRuns.get());
            assertEquals(0, thirdTaskRuns.get());

            scheduler.mainThreadHeartbeat(Integer.MIN_VALUE + 3);
            assertEquals(1, thirdTaskRuns.get());
        } finally {
            scheduler.close();
            pool.shutdownNow();
        }
    }

}
