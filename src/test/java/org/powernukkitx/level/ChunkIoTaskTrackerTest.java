package org.powernukkitx.level;

import org.junit.jupiter.api.Test;

import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ChunkIoTaskTrackerTest {

    @Test
    void waitsForAcceptedWorkBeforeReportingDrained() throws InterruptedException {
        ChunkIoTaskTracker tracker = new ChunkIoTaskTracker();
        ExecutorService executor = Executors.newSingleThreadExecutor();
        CountDownLatch started = new CountDownLatch(1);
        CountDownLatch release = new CountDownLatch(1);
        try {
            tracker.submit(executor, () -> {
                started.countDown();
                try {
                    release.await();
                } catch (InterruptedException exception) {
                    Thread.currentThread().interrupt();
                }
            });
            assertTrue(started.await(5, TimeUnit.SECONDS));
            tracker.stopAccepting();

            assertFalse(tracker.awaitDrained(10, TimeUnit.MILLISECONDS));
            assertEquals(1, tracker.getInFlightCount());

            release.countDown();
            assertTrue(tracker.awaitDrained(5, TimeUnit.SECONDS));
            assertEquals(0, tracker.getInFlightCount());
        } finally {
            release.countDown();
            executor.shutdownNow();
        }
    }

    @Test
    void rejectsNewWorkAfterSubmissionGateCloses() {
        ChunkIoTaskTracker tracker = new ChunkIoTaskTracker();
        tracker.stopAccepting();

        assertThrows(RejectedExecutionException.class,
                () -> tracker.submit(Runnable::run, () -> {
                }));
        assertEquals(0, tracker.getInFlightCount());
    }

    @Test
    void executorRejectionReleasesRegisteredWork() throws InterruptedException {
        ChunkIoTaskTracker tracker = new ChunkIoTaskTracker();
        ExecutorService executor = Executors.newSingleThreadExecutor();
        executor.shutdown();

        assertThrows(RejectedExecutionException.class,
                () -> tracker.submit(executor, () -> {
                }));
        assertEquals(0, tracker.getInFlightCount());
        assertTrue(tracker.awaitDrained(1, TimeUnit.SECONDS));
    }

    @Test
    void boundedQueueRejectsOverflowWithoutRunningItOnSubmitter() throws InterruptedException {
        ChunkIoTaskTracker tracker = new ChunkIoTaskTracker();
        ThreadPoolExecutor executor = new ThreadPoolExecutor(1, 1, 0, TimeUnit.MILLISECONDS,
                new ArrayBlockingQueue<>(1));
        CountDownLatch started = new CountDownLatch(1);
        CountDownLatch release = new CountDownLatch(1);
        AtomicBoolean overflowRan = new AtomicBoolean();
        try {
            tracker.submit(executor, () -> {
                started.countDown();
                try {
                    release.await();
                } catch (InterruptedException exception) {
                    Thread.currentThread().interrupt();
                }
            });
            assertTrue(started.await(5, TimeUnit.SECONDS));
            tracker.submit(executor, () -> { });
            assertThrows(RejectedExecutionException.class,
                    () -> tracker.submit(executor, () -> overflowRan.set(true)));
            assertFalse(overflowRan.get());
            assertEquals(2, tracker.getInFlightCount());

            tracker.stopAccepting();
            release.countDown();
            assertTrue(tracker.awaitDrained(5, TimeUnit.SECONDS));
            assertEquals(0, tracker.getInFlightCount());
        } finally {
            release.countDown();
            executor.shutdownNow();
        }
    }

    @Test
    void completionSignalsWaitingThread() throws InterruptedException {
        ChunkIoTaskTracker tracker = new ChunkIoTaskTracker();
        ExecutorService executor = Executors.newSingleThreadExecutor();
        CountDownLatch release = new CountDownLatch(1);
        AtomicBoolean drained = new AtomicBoolean();
        Thread waiter = new Thread(() -> {
            try {
                drained.set(tracker.awaitDrained(5, TimeUnit.SECONDS));
            } catch (InterruptedException exception) {
                Thread.currentThread().interrupt();
            }
        });
        try {
            tracker.submit(executor, () -> {
                try {
                    release.await();
                } catch (InterruptedException exception) {
                    Thread.currentThread().interrupt();
                }
            });
            tracker.stopAccepting();
            waiter.start();
            release.countDown();
            waiter.join(TimeUnit.SECONDS.toMillis(5));

            assertFalse(waiter.isAlive());
            assertTrue(drained.get());
        } finally {
            release.countDown();
            executor.shutdownNow();
        }
    }
}
