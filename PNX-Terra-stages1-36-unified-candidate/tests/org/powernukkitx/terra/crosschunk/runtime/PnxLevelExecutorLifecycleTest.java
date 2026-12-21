package org.powernukkitx.terra.crosschunk.runtime;

import org.powernukkitx.level.Level;

import java.util.concurrent.Executor;
import java.util.concurrent.atomic.AtomicInteger;

public final class PnxLevelExecutorLifecycleTest {
    public static void main(String[] args) {
        testBatchingAndWakeups();
        Level level = new Level();
        AtomicInteger executions = new AtomicInteger();
        Executor executor = PnxLevelExecutor.forLevel(level);
        executor.execute(executions::incrementAndGet);
        if (executions.get() != 0 || level.getScheduler().queuedTasks() != 1) {
            throw new AssertionError("level mutation did not wait for its scheduled owner context");
        }

        level.beginClosing();
        PnxLevelExecutor.drainForClosing(level);
        if (executions.get() != 1) {
            throw new AssertionError("close did not drain a mutation queued before Level teardown");
        }
        executor.execute(executions::incrementAndGet);
        if (level.getScheduler().queuedTasks() != 1) {
            throw new AssertionError("closing Level queued new work on a scheduler that is stopping");
        }
        PnxLevelExecutor.drainForClosing(level);
        if (executions.get() != 2) throw new AssertionError("close did not drain a late mutation");
        PnxLevelExecutor.release(level);
        System.out.println("PnxLevelExecutorLifecycleTest: PASS");
    }

    private static void testBatchingAndWakeups() {
        Level level = new Level();
        var scheduler = level.getScheduler();
        Executor executor = PnxLevelExecutor.forLevel(level);
        AtomicInteger executions = new AtomicInteger();
        scheduler.reject(true);
        try {
            executor.execute(() -> { throw new AssertionError("rejected command was executed"); });
            throw new AssertionError("scheduler rejection suppressed");
        } catch (java.util.concurrent.RejectedExecutionException expected) {
            scheduler.reject(false);
        }
        executor.execute(() -> { throw new IllegalStateException("deliberate"); });
        for (int i = 0; i < 11; i++) {
            int index = i;
            executor.execute(() -> {
                if (executions.getAndIncrement() != index) throw new AssertionError("order changed");
            });
        }
        try {
            scheduler.runScheduledTasks();
            throw new AssertionError("command exception suppressed");
        } catch (IllegalStateException expected) {
            if (!"deliberate".equals(expected.getMessage())) throw expected;
        }
        if (scheduler.queuedTasks() != 1) throw new AssertionError("lost continuation after failure");
        scheduler.runScheduledTasks();
        if (executions.get() > 4 || scheduler.queuedTasks() != 1) throw new AssertionError("unbounded tick");
        level.beginClosing();
        int before = executions.get();
        if (!PnxLevelExecutor.drainClosingBatch(level, System.nanoTime() - 1) || executions.get() != before)
            throw new AssertionError("expired closing batch executed or lost work");
        PnxLevelExecutor.drainForClosing(level);
        scheduler.runScheduledTasks();
        if (executions.get() != 11) throw new AssertionError("lost or replayed work");
        PnxLevelExecutor.release(level);
    }
}
