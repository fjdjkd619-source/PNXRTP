package ru.leshaxarisha.pnxrtp;

import java.util.HashSet;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicInteger;

/** Dependency-free executable regression suite; assertions are always enabled explicitly below. */
public final class GenerationTest {
    private static final GenerationCursor ORIGIN = new GenerationCursor(0, 0, 0);
    private static int tests;

    public static void main(String[] args) {
        radiusCoverage();
        delayedRadiusCompletion();
        queueCapacityAndDuplicates();
        completionFailures();
        safeCheckpoints();
        synchronousFailure();
        System.out.println("PASS: " + tests + " generator checks");
    }

    private static void check(boolean condition, String message) {
        tests++;
        if (!condition) throw new AssertionError(message);
    }

    private static long pack(int x, int z) { return ((long) x << 32) | (z & 0xffffffffL); }

    private static Set<Long> scan(int radius, boolean circle) {
        Set<Long> result = new HashSet<>();
        GenerationCursor cursor = ORIGIN;
        GenerationCursor.Step step;
        while ((step = cursor.next((radius + 15) / 16)) != null) {
            cursor = step.next();
            int x = step.x() * 16 + 8;
            int z = step.z() * 16 + 8;
            if (circle && (long) x * x + (long) z * z > (long) radius * radius) continue;
            check(result.add(pack(step.x(), step.z())), "spiral candidate duplicated");
        }
        check(cursor.next((radius + 15) / 16) == null, "exhaustion must be stable");
        return result;
    }

    private static void radiusCoverage() {
        for (int radius : new int[]{100, 101, 128, 1000}) {
            for (boolean circle : new boolean[]{true, false}) {
                Set<Long> actual = scan(radius, circle);
                Set<Long> expected = new HashSet<>();
                int max = (radius + 15) / 16;
                for (int x = -max; x <= max; x++) {
                    for (int z = -max; z <= max; z++) {
                        long bx = x * 16L + 8;
                        long bz = z * 16L + 8;
                        if (!circle || bx * bx + bz * bz <= (long) radius * radius) expected.add(pack(x, z));
                    }
                }
                check(actual.equals(expected), "radius coverage " + radius + " circle=" + circle);
                if (radius == 100) check(actual.size() == (circle ? 120 : 225), "r100 target count");
            }
        }
    }

    private static void delayedRadiusCompletion() {
        Set<Long> targets = scan(100, true);
        GenerationQueue queue = new GenerationQueue();
        AtomicInteger submitted = new AtomicInteger();
        Set<Long> complete = new HashSet<>();
        for (long chunk : targets) {
            CompletableFuture<Object> dependencyOnly = new CompletableFuture<>();
            check(queue.submit(chunk, ORIGIN, 1, () -> {
                submitted.incrementAndGet(); // even if a terrain/dependency request already exists
                return dependencyOnly;
            }), "dependency must receive explicit COMPLETE demand");
            check(queue.size() == 1 && queue.poll().isEmpty(), "unfinished dependency cannot count as complete");
            dependencyOnly.complete(new Object());
            var result = queue.poll();
            check(result.size() == 1 && result.getFirst().failure() == null, "COMPLETE future succeeds");
            complete.add(result.getFirst().chunk());
        }
        check(submitted.get() == 120 && complete.equals(targets), "all 120 targets, not only first 10");
        CompletableFuture<Object> tail = new CompletableFuture<>();
        queue.submit(0L, ORIGIN, 1, () -> tail);
        GenerationCursor exhausted = new GenerationCursor(8, 0, 0);
        check(exhausted.next(7) == null && queue.size() != 0, "radius exhausted but must keep draining");
        check(queue.poll().isEmpty(), "must not rotate profile while tail pending");
        tail.complete(new Object());
        check(queue.poll().size() == 1 && queue.size() == 0, "only drained radius can finish");
    }

    private static void queueCapacityAndDuplicates() {
        GenerationQueue queue = new GenerationQueue();
        AtomicInteger calls = new AtomicInteger();
        for (int i = 0; i < 8; i++) {
            check(queue.submit(i, ORIGIN, 8, () -> { calls.incrementAndGet(); return new CompletableFuture<>(); }),
                    "submit within configured capacity");
        }
        for (int i = 0; i < 1000; i++) {
            check(!queue.submit(i, ORIGIN, 8, () -> { calls.incrementAndGet(); return new CompletableFuture<>(); }),
                    "full/duplicate submit must not reach core");
        }
        check(calls.get() == 8 && queue.size() == 8, "queue has a hard bound");
        check(!queue.submit(20L, ORIGIN, 1, CompletableFuture::new), "lowered limit also blocks");
    }

    private static void completionFailures() {
        GenerationQueue queue = new GenerationQueue();
        CompletableFuture<Object> failed = new CompletableFuture<>();
        CompletableFuture<Object> cancelled = new CompletableFuture<>();
        queue.submit(1L, ORIGIN, 3, () -> failed);
        queue.submit(2L, ORIGIN, 3, () -> cancelled);
        queue.submit(3L, ORIGIN, 3, () -> CompletableFuture.completedFuture(null));
        failed.completeExceptionally(new IllegalStateException("generation failed"));
        cancelled.cancel(false);
        var result = queue.poll();
        check(result.size() == 3 && result.stream().allMatch(value -> value.failure() != null),
                "exception/cancellation/null must never count as completed chunks");
        check(result.getFirst().checkpoint().equals(ORIGIN), "failure retains retry coordinate");
    }

    private static void safeCheckpoints() {
        GenerationQueue queue = new GenerationQueue();
        GenerationCursor first = new GenerationCursor(1, 2, 0);
        GenerationCursor second = new GenerationCursor(2, 0, 0);
        GenerationCursor current = new GenerationCursor(5, 0, 0);
        CompletableFuture<Object> a = new CompletableFuture<>();
        CompletableFuture<Object> b = new CompletableFuture<>();
        queue.submit(1L, first, 2, () -> a);
        queue.submit(2L, second, 2, () -> b);
        b.complete(new Object()); // completion order is not traversal order
        queue.poll();
        check(queue.checkpoint(current).equals(first), "restart must revisit oldest pending coordinate");
        check(queue.checkpoint(ORIGIN).equals(ORIGIN), "rewound cursor remains earliest checkpoint");
        a.complete(new Object());
        queue.poll();
        check(queue.checkpoint(current).equals(current), "drained checkpoint can advance");
    }

    private static void synchronousFailure() {
        GenerationQueue queue = new GenerationQueue();
        try {
            queue.submit(0L, ORIGIN, 1, () -> { throw new IllegalStateException("request rejected"); });
            throw new AssertionError("expected request exception");
        } catch (IllegalStateException expected) {
            check(queue.size() == 0, "synchronous rejection must not consume queue capacity");
        }
    }
}
