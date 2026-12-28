package org.powernukkitx.terra.crosschunk.lifecycle;

import java.util.Objects;
import java.util.function.BooleanSupplier;

/** Thread-confined, idempotent scope completion without relaxing active-scope LIFO. */
public final class PlacementScopeLifecycle {
    private final Thread owner;
    private final BooleanSupplier active;
    private boolean finished;

    public PlacementScopeLifecycle(Thread owner, BooleanSupplier active) {
        this.owner = Objects.requireNonNull(owner, "owner");
        this.active = Objects.requireNonNull(active, "active");
    }

    /** Completed scopes are no-ops only on their owner thread; live scopes must be topmost. */
    public boolean beginCompletion() {
        if (Thread.currentThread() != owner) throw new IllegalStateException("Placement is thread-confined");
        if (finished) return false;
        if (!active.getAsBoolean()) throw new IllegalStateException("Placement scopes must close LIFO");
        return true;
    }

    /** Marks completion before the caller releases its active-scope pointer and root guard. */
    public void finish() {
        if (beginCompletion()) finished = true;
    }

    public boolean finished() { return finished; }
}
