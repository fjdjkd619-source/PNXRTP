package ru.leshaxarisha.pnxrtp;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.concurrent.CancellationException;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.function.Supplier;

/**
 * Bounded ownership of explicit COMPLETE requests. Only the scheduler polls and applies results;
 * generation threads complete futures without touching plugin/world state.
 */
final class GenerationQueue {
    record Completion(long chunk, GenerationCursor checkpoint, Throwable failure) { }
    private record Pending(GenerationCursor checkpoint, CompletableFuture<?> future) { }
    private final Map<Long, Pending> pending = new LinkedHashMap<>();

    synchronized boolean submit(long chunk, GenerationCursor checkpoint, int limit,
                                Supplier<? extends CompletableFuture<?>> request) {
        if (pending.containsKey(chunk) || pending.size() >= limit) return false;
        CompletableFuture<?> future = Objects.requireNonNull(request.get(), "COMPLETE request future");
        pending.put(chunk, new Pending(checkpoint, future));
        return true;
    }

    synchronized List<Completion> poll() {
        List<Completion> results = new ArrayList<>();
        var iterator = pending.entrySet().iterator();
        while (iterator.hasNext()) {
            var entry = iterator.next();
            Pending value = entry.getValue();
            if (!value.future().isDone()) continue;
            Throwable failure = null;
            try {
                // A successful COMPLETE request must return its chunk, never an absent result.
                Objects.requireNonNull(value.future().join(), "COMPLETE request returned no chunk");
            } catch (CompletionException error) {
                failure = error.getCause() == null ? error : error.getCause();
            } catch (CancellationException | NullPointerException error) {
                failure = error;
            }
            results.add(new Completion(entry.getKey(), value.checkpoint(), failure));
            iterator.remove();
        }
        return results;
    }

    synchronized GenerationCursor checkpoint(GenerationCursor cursor) {
        for (Pending value : pending.values()) {
            if (value.checkpoint().compareTo(cursor) < 0) cursor = value.checkpoint();
        }
        return cursor;
    }

    synchronized int size() { return pending.size(); }
    synchronized boolean contains(long chunk) { return pending.containsKey(chunk); }
    synchronized Set<Long> chunks() { return Set.copyOf(pending.keySet()); }
}
