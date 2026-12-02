package org.powernukkitx.level;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.WeakHashMap;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * Narrow lifecycle bridge for integrations that own resources scoped to a Level.
 * Hooks run before Level releases its provider and scheduler.
 */
public final class LevelLifecycleHooks {
    private static final Map<Level, Holder> HOLDERS = Collections.synchronizedMap(new WeakHashMap<>());

    private LevelLifecycleHooks() { }

    private static Holder holderFor(Level level) {
        synchronized (HOLDERS) {
            return HOLDERS.computeIfAbsent(level, ignored -> new Holder());
        }
    }

    public static AutoCloseable register(Level level, CloseHook hook) {
        Objects.requireNonNull(level, "level");
        Objects.requireNonNull(hook, "hook");
        Holder holder = holderFor(level);
        synchronized (holder) {
            if (holder.closedForRegistration) {
                throw new IllegalStateException("Cannot register a lifecycle hook after Level close has begun");
            }
            holder.hooks.add(hook);
        }
        return () -> {
            synchronized (holder) {
                holder.hooks.remove(hook);
                if (holder.hooks.isEmpty() && !holder.closing && !holder.closedForRegistration) {
                    synchronized (HOLDERS) {
                        HOLDERS.remove(level, holder);
                    }
                }
            }
        };
    }

    /** Invoked by Level.close(); a failed hook remains registered so a later close can retry it. */
    public static void fire(Level level) {
        Objects.requireNonNull(level, "level");
        Holder holder = holderFor(level);
        List<CloseHook> snapshot;
        synchronized (holder) {
            while (holder.closing) {
                try { holder.wait(); }
                catch (InterruptedException interrupted) {
                    Thread.currentThread().interrupt();
                    throw new IllegalStateException("Interrupted waiting for concurrent Level close hooks", interrupted);
                }
            }
            if (holder.closedForRegistration && holder.hooks.isEmpty()) return;
            holder.closing = true;
            holder.closedForRegistration = true;
            snapshot = new ArrayList<>(holder.hooks);
        }

        Throwable aggregate = null;
        for (CloseHook hook : snapshot) {
            try {
                hook.onLevelClose(level);
            } catch (Throwable failure) {
                if (aggregate == null) aggregate = failure;
                else aggregate.addSuppressed(failure);
            }
        }

        synchronized (holder) {
            if (aggregate == null) holder.hooks.clear();
            holder.closing = false;
            holder.notifyAll();
        }
        if (aggregate instanceof Error error) throw error;
        if (aggregate != null) {
            throw new IllegalStateException("Level close aborted because an owned lifecycle resource did not drain",
                    aggregate);
        }
    }

    @FunctionalInterface
    public interface CloseHook {
        void onLevelClose(Level level) throws Exception;
    }

    private static final class Holder {
        private final CopyOnWriteArrayList<CloseHook> hooks = new CopyOnWriteArrayList<>();
        private boolean closing;
        private boolean closedForRegistration;
    }
}
