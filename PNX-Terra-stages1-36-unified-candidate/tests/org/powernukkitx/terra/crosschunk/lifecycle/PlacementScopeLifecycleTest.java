package org.powernukkitx.terra.crosschunk.lifecycle;

import java.io.IOException;
import java.util.concurrent.atomic.AtomicReference;

public final class PlacementScopeLifecycleTest {
    public static void main(String[] args) throws Exception {
        Object[] top = new Object[1];
        Object parent = new Object(), child = new Object(), fresh = new Object();
        top[0] = parent;
        PlacementScopeLifecycle outer = new PlacementScopeLifecycle(Thread.currentThread(), () -> top[0] == parent);
        top[0] = child;
        PlacementScopeLifecycle inner = new PlacementScopeLifecycle(Thread.currentThread(), () -> top[0] == child);
        expectRejected(outer::beginCompletion, "LIFO");
        inner.finish();
        top[0] = parent;
        check(!inner.beginCompletion(), "finished child rechecked parent-active LIFO");
        inner.finish();
        check(outer.beginCompletion(), "finished child released the active parent");
        outer.finish();
        top[0] = fresh;
        check(!outer.beginCompletion() && !inner.beginCompletion(), "finished scope interfered with fresh root");
        PlacementScopeLifecycle next = new PlacementScopeLifecycle(Thread.currentThread(), () -> top[0] == fresh);
        check(next.beginCompletion(), "next root scope was poisoned");
        next.finish();
        AtomicReference<Throwable> threadFailure = new AtomicReference<>();
        Thread wrongThread = new Thread(() -> {
            try { inner.beginCompletion(); }
            catch (Throwable failure) { threadFailure.set(failure); }
        });
        wrongThread.start();
        wrongThread.join(2000);
        check(threadFailure.get() instanceof IllegalStateException
                        && threadFailure.get().getMessage().contains("thread-confined"),
                "finished scope lost thread confinement");
        // Real failing commit path: abort finishes before caller's catch/finally abort/close runs.
        Object failing = new Object();
        top[0] = failing;
        PlacementScopeLifecycle failureScope = new PlacementScopeLifecycle(Thread.currentThread(), () -> top[0] == failing);
        IOException first = new IOException("WAL quota");
        try {
            try { throw first; }
            catch (IOException expected) {
                failureScope.finish();
                top[0] = null;
                throw expected;
            } finally {
                if (failureScope.beginCompletion()) throw new AssertionError("finished close unexpectedly active");
            }
        } catch (IOException expected) {
            check(expected == first && expected.getSuppressed().length == 0,
                    "cleanup replaced or suppressed the first quota failure");
        }
        System.out.println("PlacementScopeLifecycleTest: PASS");
    }
    private static void expectRejected(Runnable action, String text) {
        try { action.run(); }
        catch (IllegalStateException expected) {
            check(expected.getMessage().contains(text), "wrong rejection");
            return;
        }
        throw new AssertionError("live out-of-order scope was accepted");
    }
    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
