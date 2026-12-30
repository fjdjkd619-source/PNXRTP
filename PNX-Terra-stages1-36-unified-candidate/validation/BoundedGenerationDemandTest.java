package org.powernukkitx.level.generator;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;

import org.powernukkitx.Server;
import org.powernukkitx.config.ServerSettings;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.lighting.InitialLightingManager;

import static org.mockito.Mockito.*;
import static org.powernukkitx.level.generator.ChunkGenerationState.*;

/** Runs the actual patched manager and one real compute worker, with controlled storage and barriers. */
public final class BoundedGenerationDemandTest {
    private final Map<Long, Chunk> chunks = new ConcurrentHashMap<>();
    private final Map<Long, AtomicInteger> references = new ConcurrentHashMap<>();
    private final Set<Long> views = ConcurrentHashMap.newKeySet();
    private final AtomicInteger acquisitions = new AtomicInteger();
    private final AtomicInteger promotions = new AtomicInteger();
    private final CompletableFuture<Void> pending = new CompletableFuture<>();
    private final CompletableFuture<Void> entered = new CompletableFuture<>();
    private final ChunkGenerationManager manager;
    private final Generator generator;
    private final Level level;

    public static void main(String[] args) throws Exception {
        try (ForkJoinPool pool = new ForkJoinPool(1)) {
            new BoundedGenerationDemandTest(pool, true).testTargetValidation();
            new BoundedGenerationDemandTest(pool, true).testPassiveIntermediateDriving(pool);
            new BoundedGenerationDemandTest(pool, true).testHeadlessRestartComplete(pool);
            new BoundedGenerationDemandTest(pool, true).test(pool);
            new BoundedGenerationDemandTest(pool, false).testDefaultNeighbourhood();
            new BoundedGenerationDemandTest(pool, true).testFreshRetainedView(pool);
        }
        System.out.println("BoundedGenerationDemandTest: PASS");
    }

    private BoundedGenerationDemandTest(ForkJoinPool pool, boolean bounded) {
        level = mock(Level.class);
        Server server = mock(Server.class);
        ServerSettings settings = mock(ServerSettings.class, RETURNS_DEEP_STUBS);
        when(level.getServer()).thenReturn(server);
        when(server.getSettings()).thenReturn(settings);
        when(settings.chunkSettings().generationQueueSize()).thenReturn(1);
        when(server.getComputeThreadPool()).thenReturn(pool);
        when(server.isRunning()).thenReturn(true);
        when(level.getPlayers()).thenReturn(Map.of());
        InitialLightingManager lighting = mock(InitialLightingManager.class);
        when(level.getInitialLightingManager()).thenReturn(lighting);
        when(lighting.process(any())).thenReturn(true);
        when(level.getPhysicalChunkIfLoaded(anyInt(), anyInt())).thenAnswer(call ->
                chunks.get(Level.chunkHash(call.getArgument(0), call.getArgument(1))));
        when(level.acquireGenerationChunk(anyInt(), anyInt())).thenAnswer(call -> {
            acquisitions.incrementAndGet();
            return chunk(call.getArgument(0), call.getArgument(1), NEEDS_STRUCTURE_PP);
        });
        when(level.isChunkViewRetained(anyLong())).thenAnswer(call -> views.contains((long) call.getArgument(0)));
        doAnswer(call -> references.computeIfAbsent(call.getArgument(0), k -> new AtomicInteger()).incrementAndGet())
                .when(level).retainGenerationTask(anyLong());
        doAnswer(call -> {
            if (references.get((long) call.getArgument(0)).decrementAndGet() < 0)
                throw new AssertionError("owner reference underflow");
            return null;
        }).when(level).releaseGenerationTask(anyLong());
        generator = mock(Generator.class);
        when(generator.usesBoundedGenerationDemand()).thenReturn(bounded);
        when(generator.getGenerationTasks()).thenReturn(List.of(
                task(NEEDS_GENERATION, GENERATING, NEEDS_STRUCTURE_PP, ChunkGenerationDependency.NONE),
                task(NEEDS_STRUCTURE_PP, STRUCTURE_PP, NEEDS_POPULATION, ChunkGenerationDependency.NEIGHBORHOOD_GENERATED),
                task(NEEDS_POPULATION, POPULATING, NEEDS_LIGHTING, bounded ? ChunkGenerationDependency.NONE
                        : ChunkGenerationDependency.NEIGHBORHOOD_PRESENT),
                task(NEEDS_CFRD, CFRD, NEEDS_LIGHTING, ChunkGenerationDependency.NONE)));
        doAnswer(call -> {
            Chunk c = call.getArgument(0);
            ChunkGenerationTask task = call.getArgument(1);
            if (c.getX() == 0 && c.getZ() == -1 && task.stableState() == NEEDS_POPULATION) {
                entered.complete(null);
                return pending;
            }
            return CompletableFuture.completedFuture(null);
        }).when(generator).runGenerationTaskAsync(any(), any());
        when(generator.afterInitialLighting(any())).thenAnswer(call -> {
            promotions.incrementAndGet();
            return CompletableFuture.completedFuture(null);
        });
        manager = new ChunkGenerationManager(level, generator);
    }

    private Chunk chunk(int x, int z, ChunkGenerationState initial) {
        return chunks.computeIfAbsent(Level.chunkHash(x, z), key -> {
            Chunk c = mock(Chunk.class);
            var state = new AtomicReference<>(initial);
            when(c.getX()).thenReturn(x);
            when(c.getZ()).thenReturn(z);
            when(c.getIndex()).thenReturn(key);
            when(c.getGenerationState()).thenAnswer(call -> state.get());
            when(c.isStorageResolved()).thenReturn(true);
            when(c.isInitiated()).thenReturn(true);
            when(c.compareAndSetGenerationState(any(), any())).thenAnswer(call ->
                    state.compareAndSet(call.getArgument(0), call.getArgument(1)));
            return c;
        });
    }

    private static ChunkGenerationTask task(ChunkGenerationState from, ChunkGenerationState active,
                                            ChunkGenerationState to, ChunkGenerationDependency dependency) {
        return new ChunkGenerationTask(from.name(), from, active, to, from, "first", "last", dependency);
    }

    private void testTargetValidation() {
        try {
            manager.requestToState(50, 50, GENERATING, false);
            throw new AssertionError("active generation state accepted as a stable target");
        } catch (IllegalArgumentException expected) {
            check(acquisitions.get() == 0, "an invalid target acquired a chunk");
        }
    }

    private void testPassiveIntermediateDriving(ForkJoinPool pool) throws Exception {
        int x = 20, z = 20;
        Chunk target = chunk(x, z, NEEDS_STRUCTURE_PP);
        var result = manager.requestToState(x, z, NEEDS_POPULATION, false);
        check(result.get(5, TimeUnit.SECONDS) == target, "unforced intermediate result");
        check(pool.awaitQuiescence(10, TimeUnit.SECONDS), "unforced intermediate did not drain");
        check(target.getGenerationState() == NEEDS_POPULATION, "drove beyond requested boundary");
        check(acquisitions.get() == 8, "unforced eligible dependency frontier expected 8, got " + acquisitions);
        check(promotions.get() == 0 && !manager.hasCompleteDemand(x, z), "unexpected COMPLETE demand");
        for (var n : references.values()) check(n.get() == 0, "unforced intermediate leaked a hold");
    }

    private void testHeadlessRestartComplete(ForkJoinPool pool) throws Exception {
        // A restart probe uses Level's explicit generation API, not a physical player view.
        // Invoke its real delegate against this fixture manager, including the argument that
        // controls dependency driving. Mockito fixture suppresses unrelated full-server boot.
        var field = Level.class.getDeclaredField("chunkGenerationManager");
        field.setAccessible(true);
        field.set(level, manager);
        doCallRealMethod().when(level).requestChunkGenerationToState(anyInt(), anyInt(), any());
        int x = 20, z = 20;
        Chunk target = chunk(x, z, NEEDS_CFRD);
        var ready = level.requestChunkGenerationToState(x, z, COMPLETE);
        check(ready.get(5, TimeUnit.SECONDS) == target, "resumed headless COMPLETE result");
        check(pool.awaitQuiescence(10, TimeUnit.SECONDS), "headless restart work did not drain");
        check(target.getGenerationState() == COMPLETE, "resumed target not COMPLETE");
        check(acquisitions.get() > 0 && views.isEmpty(), "restart fixture must drive missing neighbours with no view");
        for (var n : references.values()) check(n.get() == 0, "headless completion leaked a hold");
    }

    private void test(ForkJoinPool pool) throws Exception {
        Chunk center = chunk(0, 0, NEEDS_POPULATION);
        for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) chunk(x, z, NEEDS_POPULATION);
        var complete = manager.request(0, 0, true);
        entered.get(15, TimeUnit.SECONDS);
        // A suspended projection must leave the sole worker available for an independent source.
        var source = manager.requestToState(6, 6, NEEDS_POPULATION, true);
        check(source.get(15, TimeUnit.SECONDS).getGenerationState() == NEEDS_POPULATION, "wrong source boundary");
        check(!complete.isDone(), "center completed before its last lighting dependency");
        var snapshot = manager.getGenerationDiagnostic(0, 0);
        check(snapshot.suspended() == 1 && snapshot.dependency().equals("0,-1@5/8"), "wrong blocker " + snapshot);
        check(acquisitions.get() == 9, "reacquired a loaded neighbour or expanded the source " + acquisitions);
        check(manager.getGenerationDiagnostic(0, -1).drivenCeiling() == 8, "passive ceiling");
        var joined = manager.requestToState(0, 0, NEEDS_POPULATION, true);
        check(joined.get(5, TimeUnit.SECONDS) == center && manager.hasCompleteDemand(0, 0), "request downgraded");
        pending.complete(null);
        check(complete.get(15, TimeUnit.SECONDS) == center && center.getGenerationState() == COMPLETE, "no completion");
        check(pool.awaitQuiescence(10, TimeUnit.SECONDS), "worker queue not drained");
        check(promotions.get() == 1, "promoted a lighting neighbour");
        for (var c : chunks.values()) {
            if (c == center) continue;
            if (Math.abs(c.getX()) <= 1 && Math.abs(c.getZ()) <= 1)
                check(c.getGenerationState() == NEEDS_LIGHTING, "overran lighting boundary");
            else if (c.getX() != 6 || c.getZ() != 6)
                check(c.getGenerationState() == NEEDS_STRUCTURE_PP, "overran terrain boundary");
        }
        for (var value : references.values()) check(value.get() == 0, "leaked driven reference");
        Chunk resumed = chunk(-9, -10, NEEDS_CFRD);
        for (int x = -10; x <= -8; x++) for (int z = -11; z <= -9; z++) chunk(x, z, NEEDS_LIGHTING);
        views.add(resumed.getIndex());
        manager.requestView(-9, -10);
        check(pool.awaitQuiescence(10, TimeUnit.SECONDS), "resumed queue");
        check(resumed.getGenerationState() == COMPLETE && promotions.get() == 2, "view failed to resume storage");
    }

    /** No direct COMPLETE waiter, no pre-generated neighbours and no forced neighbourhood. */
    private void testFreshRetainedView(ForkJoinPool pool) throws Exception {
        final int radius = 3;
        for (int x = -radius; x <= radius; x++) for (int z = -radius; z <= radius; z++) {
            views.add(Level.chunkHash(x, z));
            chunk(x, z, NEEDS_GENERATION);
        }
        // Acquire the physical support view as a batch, as during an ordinary player view
        // update. Do not feed COMPLETE neighbours, which would mask a blocked frontier.
        for (Chunk c : chunks.values()) manager.onChunkViewAcquired(c);
        manager.onChunkViewAcquisitionComplete();
        manager.requestView(0, 0);
        entered.get(15, TimeUnit.SECONDS);
        check(!manager.hasCompleteDemand(0, 0), "test must not force a direct COMPLETE waiter");
        check(chunks.get(Level.chunkHash(0, 0)).getGenerationState() != COMPLETE,
                "view completed before its last lighting neighbour");
        pending.complete(null);
        check(pool.awaitQuiescence(15, TimeUnit.SECONDS), "fresh retained view did not drain");
        Chunk center = chunks.get(Level.chunkHash(0, 0));
        check(center.getGenerationState() == COMPLETE, "fresh retained view stalled: "
                + manager.getGenerationDiagnostic(0, 0));
        verify(generator, times(1)).afterInitialLighting(center);
        verify(center, atLeastOnce()).setAvailable(true);
        check(acquisitions.get() == 0, "test expanded beyond its provided support view");
        for (var value : references.values()) check(value.get() == 0, "leaked view generation task");
    }

    private void testDefaultNeighbourhood() {
        chunk(0, -1, NEEDS_POPULATION);
        String blocker = manager.getGenerationDiagnostic(0, -1).dependency();
        check(blocker.endsWith("@-1/6") && acquisitions.get() == 0, "vanilla parity changed: " + blocker);
    }

    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
