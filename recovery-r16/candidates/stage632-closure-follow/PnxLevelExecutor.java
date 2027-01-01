package org.powernukkitx.terra.crosschunk.runtime;

import org.powernukkitx.level.Level;

import java.lang.ref.WeakReference;
import java.util.ArrayDeque;
import java.util.Map;
import java.util.Objects;
import java.util.WeakHashMap;
import java.util.concurrent.Executor;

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
        if (executor != null) executor.drain(Integer.MAX_VALUE, Long.MAX_VALUE);
    }

    /** The runtime rechecks its close deadline between batches, including when work keeps arriving. */
    static boolean drainClosingBatch(Level level, long deadline) {
        if (!level.isClosing()) return false;
        LevelExecutor executor;
        synchronized (EXECUTORS) {
            executor = EXECUTORS.get(level);
        }
        if (executor == null) return false;
        executor.drain(LevelExecutor.BATCH, deadline);
        return executor.hasWork();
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
        private static final int BATCH = 4;
        private static final long TICK_NANOS = 2_000_000L;
        private final ArrayDeque<Runnable> pending = new ArrayDeque<>();
        private boolean scheduled;
        private boolean draining;
        private long sequence;
        private int logCount;
        private Runnable observed(Runnable task,long added,int depth,long seq){
            var diagnostic=org.powernukkitx.level.generator.ClosureFollowTrace.current();
            org.powernukkitx.level.generator.ClosureFollowTrace.mark(diagnostic,"queue");
            return ()->{
                long started=System.nanoTime();
                org.powernukkitx.level.generator.ClosureFollowTrace.mark(diagnostic,"run");
                try{task.run();}
                finally{
                    long end=System.nanoTime();
                    org.powernukkitx.level.generator.ClosureFollowTrace.mark(diagnostic,"done");
                    if((seq<=16||(seq&63L)==0||started-added>=250_000_000L)&&logCount++<512)
                        System.out.printf(java.util.Locale.ROOT,"P121_LEVEL_EXECUTION seq=%d depth=%d queueMs=%.3f runMs=%.3f%n",seq,depth,(started-added)/1e6,(end-started)/1e6);
                }
            };
        }

        private LevelExecutor(Level level) {
            this.level = new WeakReference<>(level);
        }

        @Override
        public synchronized void execute(Runnable command) {
            Objects.requireNonNull(command, "command");
            Level current = level.get();
            if (current == null) throw new IllegalStateException("Owning Level was released");
            // Publish only once the scheduler accepts the first wakeup. An exception cannot
            // strand a second producer behind a wakeup that was never actually submitted.
            if (!scheduled && !current.isClosing()) {
                current.getScheduler().scheduleTask(this::drainScheduled);
                scheduled = true;
            }
            pending.addLast(observed(command,System.nanoTime(),pending.size()+1,++sequence));
        }

        private void drainScheduled() {
            try {
                drain(BATCH, System.nanoTime() + TICK_NANOS);
            } finally {
                synchronized (this) {
                    scheduled = false;
                    Level current = level.get();
                    if (current != null && !current.isClosing() && !pending.isEmpty()) {
                        // A delay of one prevents another batch in the very same heartbeat.
                        current.getScheduler().scheduleDelayedTask(this::drainScheduled, 1);
                        scheduled = true;
                    }
                }
            }
        }

        private synchronized boolean hasWork() {
            return draining || !pending.isEmpty();
        }

        private void drain(int limit, long deadline) {
            synchronized (this) {
                if (draining) return;
                draining = true;
            }
            try {
                for (int i = 0; i < limit; i++) {
                    if (deadline != Long.MAX_VALUE && System.nanoTime() - deadline >= 0) return;
                    Runnable command;
                    synchronized (this) {
                        command = pending.pollFirst();
                    }
                    if (command == null) return;
                    command.run();
                }
            } finally {
                synchronized (this) {
                    draining = false;
                }
            }
        }
    }
}
