package org.powernukkitx.terra.crosschunk.runtime;

import org.powernukkitx.level.Level;

import java.lang.ref.WeakReference;
import java.util.Map;
import java.util.Objects;
import java.util.WeakHashMap;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.Executor;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Executor for mutations that must run on the owning PNX level scheduler context.
 * Level.doTick() drives this scheduler's main-thread heartbeat (including level-thread mode).
 */
public final class PnxLevelExecutor {
    private static final Map<Level, LevelExecutor> EXECUTORS = new WeakHashMap<>();

    private PnxLevelExecutor() { }

    public static Executor forLevel(Level level) {
        Objects.requireNonNull(level, "level");
        synchronized (EXECUTORS) {
            return EXECUTORS.computeIfAbsent(level, LevelExecutor::new);
        }
    }

    /** Drains adapter-owned level mutations after Level ticking has stopped and before storage closes. */
    public static void drainForClosing(Level level) {
        Objects.requireNonNull(level, "level");
        if (!level.isClosing()) return;
        LevelExecutor executor;
        synchronized (EXECUTORS) {
            executor = EXECUTORS.get(level);
        }
        if (executor != null) executor.drain();
    }

    /** Releases queued executor state after its owning journal runtime has closed successfully. */
    public static void release(Level level) {
        Objects.requireNonNull(level, "level");
        synchronized (EXECUTORS) {
            EXECUTORS.remove(level);
        }
    }

    private static final class LevelExecutor implements Executor {
        private final WeakReference<Level> level;
        private final ConcurrentLinkedQueue<Runnable> pending = new ConcurrentLinkedQueue<>();
        private final AtomicBoolean drainScheduled = new AtomicBoolean();

        private LevelExecutor(Level level) {
            this.level = new WeakReference<>(level);
        }

        @Override
        public void execute(Runnable command) {
            Objects.requireNonNull(command, "command");
            Level current = level.get();
            if (current == null) throw new IllegalStateException("Owning Level was released");
            pending.add(command);
            if (current.isClosing()) return;
            schedule(current, command);
        }

        private void schedule(Level current, Runnable command) {
            if (!drainScheduled.compareAndSet(false, true)) return;
            try {
                current.getScheduler().scheduleTask(this::drainScheduled);
            } catch (RuntimeException failure) {
                drainScheduled.set(false);
                if (!current.isClosing()) pending.remove(command);
                throw failure;
            }
        }

        private void drainScheduled() {
            drain();
            drainScheduled.set(false);
            Level current = level.get();
            if (current != null && !current.isClosing() && !pending.isEmpty()) {
                schedule(current, pending.peek());
            }
        }

        private void drain() {
            Runnable command;
            while ((command = pending.poll()) != null) command.run();
        }
    }
}
