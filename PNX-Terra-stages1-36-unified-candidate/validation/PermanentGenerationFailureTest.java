package org.powernukkitx.level.generator;

import org.powernukkitx.Server;
import org.powernukkitx.config.ServerSettings;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import java.io.IOException;
import java.util.List;
import java.util.Map;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import static org.mockito.Mockito.*;
import static org.powernukkitx.level.generator.ChunkGenerationState.*;

/** Actual manager/worker regression: no server, storage or live-world writes. */
public final class PermanentGenerationFailureTest {
    public static void main(String[] args) throws Exception {
        try (ForkJoinPool pool = new ForkJoinPool(1)) {
            Fixture failed = new Fixture(pool);
            CompletableFuture<Void> firstTask = new CompletableFuture<>(), secondTask = new CompletableFuture<>();
            failed.tasks.put(0L, firstTask);
            failed.tasks.put(Level.chunkHash(2, 0), secondTask);
            var first = failed.manager.requestToState(0, 0, NEEDS_LIGHTING, false);
            var second = failed.manager.requestToState(2, 0, NEEDS_LIGHTING, false);
            check(pool.awaitQuiescence(5, TimeUnit.SECONDS), "workers did not suspend");
            check(failed.runs.get() == 2, "tasks did not reach controlled barriers");
            IOException quota = new IOException("test fixed durable quota");
            PermanentGenerationException marker = new PermanentGenerationException("durability unavailable", quota);
            firstTask.completeExceptionally(new CompletionException(marker));
            check(failure(first) == marker && failure(second) == marker, "pending demand lost first permanent cause");
            secondTask.complete(null); // A concurrent success cannot publish COMPLETE after the permanent failure.
            check(pool.awaitQuiescence(5, TimeUnit.SECONDS), "permanent failure did not drain");
            check(failed.manager.getPermanentFailure() == marker, "manager did not preserve the marker");
            for (int i = 0; i < 500; i++) {
                check(failure(failed.manager.requestToState(10 + i, 0, NEEDS_LIGHTING, false)) == marker,
                        "repeat accepted or replaced first failure");
                failed.manager.requestView(10 + i, 0);
            }
            check(failed.runs.get() == 2, "halted manager regenerated");
            check(failed.manager.getPendingCount() == 0 && failed.manager.getInFlightCount() == 0,
                    "halted manager retained queued/in-flight work");
            check(failed.manager.getSuppressedPermanentFailureCount() >= 1000, "repeats were not aggregated");
            for (Chunk chunk : failed.chunks.values())
                check(chunk.getGenerationState() == NEEDS_POPULATION, "failure fabricated chunk completion");
            for (AtomicInteger held : failed.references.values()) check(held.get() == 0, "failure leaked ownership");

            Fixture neighbour = new Fixture(pool);
            check(neighbour.manager.requestToState(40, 0, NEEDS_LIGHTING, false).get(5, TimeUnit.SECONDS) != null,
                    "another world's generation was halted");
            // New manager is the Level-unload/reopen boundary. Same Level object must not inherit a static latch.
            ChunkGenerationManager reopened = new ChunkGenerationManager(failed.level, failed.generator);
            check(reopened.getPermanentFailure() == null, "reopened manager retained another lifecycle's failure");
            reopened.requestToState(99, 0, NEEDS_LIGHTING, false).get(5, TimeUnit.SECONDS);

            // Post-COMPLETE journal acknowledgement uses the explicit Level bridge, not a task result.
            Fixture late = new Fixture(pool);
            CompletableFuture<Void> lateTask = new CompletableFuture<>();
            late.tasks.put(0L, lateTask);
            var lateDemand = late.manager.requestToState(0, 0, NEEDS_LIGHTING, false);
            check(pool.awaitQuiescence(5, TimeUnit.SECONDS), "late bridge task did not suspend");
            var managerField = Level.class.getDeclaredField("chunkGenerationManager");
            managerField.setAccessible(true);
            managerField.set(late.level, late.manager);
            doCallRealMethod().when(late.level).haltChunkGeneration(any());
            late.level.haltChunkGeneration(marker);
            check(failure(lateDemand) == marker, "Level bridge did not fail pending demand");
            lateTask.complete(null);
            check(pool.awaitQuiescence(5, TimeUnit.SECONDS), "Level bridge did not drain");
            for (AtomicInteger held : late.references.values()) check(held.get() == 0, "late bridge leaked ownership");
            when(late.level.isClosing()).thenReturn(true);
            check(failure(late.manager.requestToState(8, 8, NEEDS_LIGHTING, false)) == marker,
                    "closing changed the permanent failure to success");

            Fixture retryable = new Fixture(pool);
            retryable.tasks.put(0L, CompletableFuture.failedFuture(new IOException("temporary pre-WAL admission")));
            var retry = retryable.manager.requestToState(0, 0, NEEDS_LIGHTING, false);
            check(failure(retry) instanceof IOException, "ordinary failure was hidden");
            check(pool.awaitQuiescence(5, TimeUnit.SECONDS), "ordinary failure did not drain");
            check(retryable.manager.getPermanentFailure() == null, "old adapter/ordinary failure poisoned manager");
            retryable.tasks.remove(0L);
            retryable.manager.requestToState(0, 0, NEEDS_LIGHTING, false).get(5, TimeUnit.SECONDS);
            check(pool.awaitQuiescence(5, TimeUnit.SECONDS), "retry did not drain");
            for (AtomicInteger held : retryable.references.values()) check(held.get() == 0, "retry leaked ownership");
        }
        System.out.println("PermanentGenerationFailureTest: PASS");
    }

    private static Throwable failure(CompletableFuture<?> future) throws Exception {
        try { future.get(5, TimeUnit.SECONDS); }
        catch (ExecutionException expected) {
            Throwable cause = expected.getCause();
            while (cause instanceof CompletionException && cause.getCause() != null) cause = cause.getCause();
            return cause;
        }
        throw new AssertionError("expected failed demand");
    }
    private static void check(boolean condition, String text) { if (!condition) throw new AssertionError(text); }

    private static final class Fixture {
        final Level level = mock(Level.class);
        final Generator generator = mock(Generator.class);
        final Map<Long, Chunk> chunks = new ConcurrentHashMap<>();
        final Map<Long, AtomicInteger> references = new ConcurrentHashMap<>();
        final Map<Long, CompletableFuture<Void>> tasks = new ConcurrentHashMap<>();
        final AtomicInteger runs = new AtomicInteger();
        final ChunkGenerationManager manager;
        Fixture(ForkJoinPool pool) {
            Server server = mock(Server.class);
            ServerSettings settings = mock(ServerSettings.class, RETURNS_DEEP_STUBS);
            when(level.getServer()).thenReturn(server);
            when(level.getPlayers()).thenReturn(Map.of());
            when(server.getSettings()).thenReturn(settings);
            when(settings.chunkSettings().generationQueueSize()).thenReturn(1);
            when(server.getComputeThreadPool()).thenReturn(pool);
            when(server.isRunning()).thenReturn(true);
            when(level.getPhysicalChunkIfLoaded(anyInt(), anyInt())).thenAnswer(call ->
                    chunks.get(Level.chunkHash(call.getArgument(0), call.getArgument(1))));
            when(level.acquireGenerationChunk(anyInt(), anyInt())).thenAnswer(call ->
                    chunk(call.getArgument(0), call.getArgument(1)));
            doAnswer(call -> { references.computeIfAbsent(call.getArgument(0), key -> new AtomicInteger()).incrementAndGet(); return null; })
                    .when(level).retainGenerationTask(anyLong());
            doAnswer(call -> {
                check(references.get((long) call.getArgument(0)).decrementAndGet() >= 0, "reference underflow");
                return null;
            }).when(level).releaseGenerationTask(anyLong());
            when(generator.usesBoundedGenerationDemand()).thenReturn(true);
            when(generator.getGenerationTasks()).thenReturn(List.of(
                    task(NEEDS_GENERATION, GENERATING, NEEDS_POPULATION),
                    task(NEEDS_POPULATION, POPULATING, NEEDS_LIGHTING)));
            when(generator.runGenerationTaskAsync(any(), any())).thenAnswer(call -> {
                runs.incrementAndGet();
                return tasks.getOrDefault(((Chunk) call.getArgument(0)).getIndex(), CompletableFuture.completedFuture(null));
            });
            manager = new ChunkGenerationManager(level, generator);
        }
        Chunk chunk(int x, int z) {
            return chunks.computeIfAbsent(Level.chunkHash(x, z), key -> {
                Chunk chunk = mock(Chunk.class);
                AtomicReference<ChunkGenerationState> state = new AtomicReference<>(NEEDS_POPULATION);
                when(chunk.getX()).thenReturn(x); when(chunk.getZ()).thenReturn(z); when(chunk.getIndex()).thenReturn(key);
                when(chunk.getGenerationState()).thenAnswer(call -> state.get());
                when(chunk.isStorageResolved()).thenReturn(true); when(chunk.isInitiated()).thenReturn(true);
                when(chunk.compareAndSetGenerationState(any(), any())).thenAnswer(call ->
                        state.compareAndSet(call.getArgument(0), call.getArgument(1)));
                return chunk;
            });
        }
        private static ChunkGenerationTask task(ChunkGenerationState stable, ChunkGenerationState active, ChunkGenerationState to) {
            return new ChunkGenerationTask(stable.name(), stable, active, to, stable, "first", "last", ChunkGenerationDependency.NONE);
        }
    }
}
