package org.powernukkitx.terra.crosschunk.runtime;

import org.powernukkitx.level.Level;

import java.util.concurrent.Executor;
import java.util.concurrent.atomic.AtomicInteger;

public final class PnxLevelExecutorLifecycleTest {
    public static void main(String[] args) {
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
}
