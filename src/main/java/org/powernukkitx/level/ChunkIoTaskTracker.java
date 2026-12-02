package org.powernukkitx.level;

import java.util.Objects;
import java.util.concurrent.Executor;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.TimeUnit;

/**
 * Tracks level-scoped work submitted to the server-wide chunk I/O executor.
 *
 * <p>Stopping submissions and draining accepted work are separate operations:
 * callers first close the submission gate, then wait for all accepted tasks
 * before releasing resources those tasks may access.</p>
 */
final class ChunkIoTaskTracker {
    private boolean accepting = true;
    private int inFlight;

    /**
     * Submits a task while atomically registering it with this tracker.
     *
     * @throws RejectedExecutionException if this tracker has stopped accepting work
     *                                    or the supplied executor rejects the task
     */
    synchronized void submit(Executor executor, Runnable task) {
        Objects.requireNonNull(executor, "executor");
        Objects.requireNonNull(task, "task");
        if (!accepting) {
            throw new RejectedExecutionException("Level no longer accepts chunk I/O work");
        }

        inFlight++;
        try {
            executor.execute(() -> {
                try {
                    task.run();
                } finally {
                    complete();
                }
            });
        } catch (RuntimeException | Error exception) {
            complete();
            throw exception;
        }
    }

    synchronized void stopAccepting() {
        accepting = false;
        notifyAll();
    }

    /**
     * Waits for every accepted task to finish.
     *
     * @return true when drained, false when the timeout expires
     */
    synchronized boolean awaitDrained(long timeout, TimeUnit unit) throws InterruptedException {
        Objects.requireNonNull(unit, "unit");
        long remaining = unit.toNanos(timeout);
        long deadline = System.nanoTime() + remaining;
        while (inFlight != 0) {
            if (remaining <= 0) {
                return false;
            }
            TimeUnit.NANOSECONDS.timedWait(this, remaining);
            remaining = deadline - System.nanoTime();
        }
        return true;
    }

    synchronized int getInFlightCount() {
        return inFlight;
    }

    private synchronized void complete() {
        inFlight--;
        if (inFlight == 0) {
            notifyAll();
        }
    }
}
