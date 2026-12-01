package org.powernukkitx.level;

import java.util.concurrent.atomic.AtomicInteger;

public final class LevelLifecycleHooksTest {
    public static void main(String[] args) {
        Level level = new Level();
        AtomicInteger calls = new AtomicInteger();
        LevelLifecycleHooks.register(level, ignored -> calls.incrementAndGet());
        LevelLifecycleHooks.register(level, ignored -> calls.addAndGet(10));
        LevelLifecycleHooks.fire(level);
        LevelLifecycleHooks.fire(level);
        if (calls.get() != 11) throw new AssertionError("hooks were not exactly-once: " + calls.get());
        boolean registrationAfterCloseRejected = false;
        try { LevelLifecycleHooks.register(level, ignored -> { }); }
        catch (IllegalStateException expected) { registrationAfterCloseRejected = true; }
        if (!registrationAfterCloseRejected) throw new AssertionError("closed Level accepted a new lifecycle hook");

        Level retryLevel = new Level();
        AtomicInteger retries = new AtomicInteger();
        LevelLifecycleHooks.register(retryLevel, ignored -> {
            if (retries.incrementAndGet() == 1) throw new IllegalStateException("simulated close failure");
        });
        try {
            LevelLifecycleHooks.fire(retryLevel);
            throw new AssertionError("failed hook did not abort Level close");
        } catch (IllegalStateException expected) {
            // The failed hook must remain registered for a later close attempt.
        }
        LevelLifecycleHooks.fire(retryLevel);
        if (retries.get() != 2) throw new AssertionError("failed hook was not retried");
        System.out.println("LevelLifecycleHooksTest: PASS");
    }
}
