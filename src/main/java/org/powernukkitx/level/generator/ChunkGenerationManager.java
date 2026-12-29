package org.powernukkitx.level.generator;

import com.google.common.base.Preconditions;
import it.unimi.dsi.fastutil.longs.Long2IntOpenHashMap;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import org.powernukkitx.Player;
import org.powernukkitx.level.ChunkBuildOrderPolicy;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.tickingarea.TickingArea;
import org.powernukkitx.scheduler.Task;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.ForkJoinWorkerThread;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.locks.ReentrantLock;

import org.jetbrains.annotations.ApiStatus;
import lombok.extern.slf4j.Slf4j;

/**
 * Schedules and tracks chunk generation work for a level provider. It limits concurrent jobs, resolves stage
 * dependencies, and exposes generation state for pending and active chunks.
 *
 * @author Curse
 */
@Slf4j
public final class ChunkGenerationManager {
    private final java.util.concurrent.atomic.AtomicReference<PermanentGenerationException> permanentFailure =
            new java.util.concurrent.atomic.AtomicReference<>();
    private final java.util.concurrent.atomic.AtomicLong suppressedPermanentFailures = new java.util.concurrent.atomic.AtomicLong();
    private final Level level;
    private final Generator generator;
    private final boolean boundedDemand;
    private final AtomicInteger suspendedTasks = new AtomicInteger();
    private final ForkJoinPool executor;
    private final int refillLowWater;
    private final int refillHighWater;
    private final ChunkGenerationState terrainReadyState;
    private final AtomicInteger inFlight = new AtomicInteger();
    private final AtomicInteger pendingCount = new AtomicInteger();
    private final AtomicBoolean schedulerRequested = new AtomicBoolean();
    private final AtomicBoolean schedulerRunning = new AtomicBoolean();
    private final ReentrantLock generationQueueLock = new ReentrantLock();
    private final Map<ChunkGenerationState, ChunkGenerationTask> tasksByState = new EnumMap<>(ChunkGenerationState.class);
    private final ConcurrentHashMap<Long, GenerationDemand> demands = new ConcurrentHashMap<>();
    private final Long2ObjectOpenHashMap<List<GenerationDemand>> drivenChunks = new Long2ObjectOpenHashMap<>();
    private final Map<ChunkGenerationState, Long2ObjectOpenHashMap<GenerationRequest>> requestsByState = new EnumMap<>(ChunkGenerationState.class);
    private final ArrayDeque<GenerationRequest> pending = new ArrayDeque<>();
    private final Set<SpatialKey> dirtyCenters = ConcurrentHashMap.newKeySet();

    /**
     * Creates a chunk generation manager.
     *
     * @param level managed level
     * @param generator chunk generator
     */
    public ChunkGenerationManager(Level level, Generator generator) {
        this.level = level;
        this.generator = generator;
        this.boundedDemand = generator.usesBoundedGenerationDemand();
        this.executor = level.getServer().getComputeThreadPool();

        final int workerCount = Math.max(1, executor.getParallelism());
        final int generationQueueSize = level.getServer().getSettings().chunkSettings().generationQueueSize();
        Preconditions.checkArgument(generationQueueSize >= -1, "generationQueueSize must be -1 or greater");

        if (generationQueueSize <= 0) {
            this.refillLowWater = workerCount * 2;
            this.refillHighWater = workerCount * 6;
        } else {
            this.refillLowWater = generationQueueSize;
            this.refillHighWater = generationQueueSize;
        }

        for (ChunkGenerationTask task : generator.getGenerationTasks()) {
            ChunkGenerationTask previous = tasksByState.put(task.stableState(), task);
            if (previous != null) {
                throw new IllegalStateException("Generator '" + generator.getName()
                        + "' declares more than one generation task for state " + task.stableState());
            }
        }

        ChunkGenerationTask lightingTask = new ChunkGenerationTask(
                "Initial Lighting",
                ChunkGenerationState.NEEDS_LIGHTING,
                ChunkGenerationState.LIGHTING,
                ChunkGenerationState.NEEDS_COMPLETION,
                ChunkGenerationState.NEEDS_LIGHTING,
                null,
                null,
                ChunkGenerationDependency.NEIGHBORHOOD_STATE_8
        );

        if (tasksByState.putIfAbsent(lightingTask.stableState(), lightingTask) != null) {
            throw new IllegalStateException("Generator '" + generator.getName()
                    + "' declares a generation task for " + lightingTask.stableState());
        }

        ChunkGenerationTask terrainTask = tasksByState.get(ChunkGenerationState.NEEDS_GENERATION);
        if (terrainTask == null) {
            throw new IllegalStateException("Generator '" + generator.getName()
                    + "' does not declare a terrain generation task");
        }

        this.terrainReadyState = terrainTask.successState();

        for (ChunkGenerationState state : tasksByState.keySet()) {
            requestsByState.put(state, new Long2ObjectOpenHashMap<>());
        }
    }

    /**
     * Requests chunk generation.
     * <p>
     * A chunk only completes once the chunks around it have caught up. An unforced request leaves
     * driving those to whatever already keeps them loaded, such as a player's view, so it may never
     * complete for a chunk nobody can see. A forced request drives them itself, following the
     * dependencies stage by stage: whenever a driven chunk waits for a neighbour, that neighbour is
     * loaded and driven to the state the stage needs and no further. Driven chunks stay loaded until
     * the chunk is complete.
     *
     * @param chunkX chunk X
     * @param chunkZ chunk Z
     * @param force whether to drive the neighbourhood of the chunk so the request completes
     * @return completes with the chunk once it is complete
     */
    public CompletableFuture<IChunk> request(int chunkX, int chunkZ, boolean force) {
        return requestToState(chunkX, chunkZ, ChunkGenerationState.COMPLETE, force);
    }

    /**
     * Requests terrain generation.
     *
     * @param chunkX value for this API
     * @param chunkZ value for this API
     * @return the requested value
     */
    public CompletableFuture<IChunk> requestTerrain(int chunkX, int chunkZ) {
        return requestToState(chunkX, chunkZ, terrainReadyState, false);
    }

    /**
     * Requests generation while the coordinate remains owned by a physical chunk view.
     *
     * @param chunkX chunk X
     * @param chunkZ chunk Z
     */
    @ApiStatus.Internal
    public void requestView(int chunkX, int chunkZ) {
        if (permanentFailure.get() != null) { suppressedPermanentFailures.incrementAndGet(); return; }
        final long chunkHash = Level.chunkHash(chunkX, chunkZ);
        if (!level.isChunkViewRetained(chunkHash)) return;

        IChunk loaded = level.getPhysicalChunkIfLoaded(chunkX, chunkZ);
        if (loaded == null) {
            try {
                loaded = level.acquireGenerationChunk(chunkX, chunkZ);
            } catch (Throwable throwable) {
                log.error("Could not acquire view chunk ({}, {}) in level '{}'",
                        chunkX, chunkZ, level.getFolderName(), throwable);
                return;
            }
        }

        if (!(loaded instanceof Chunk chunk) || !isCurrentChunk(chunk)) return;

        if (chunk.getGenerationState() == ChunkGenerationState.COMPLETE) {
            chunk.setAvailable(true);
            return;
        }

        onChunkViewAcquired(chunk);
        schedule();
    }

    /**
     * Requests generation through a specific stable generation state.
     *
     * <p>This is the supported extension point for generators which need a neighbouring chunk
     * to reach an intermediate pipeline boundary before continuing their own dependency work.
     * Only states registered as task stable states, plus {@link ChunkGenerationState#COMPLETE},
     * may be requested. Active/transient states are deliberately rejected because they are
     * scheduler-owned and cannot be used as externally observable completion boundaries.</p>
     *
     * <p>The {@code force} flag retains the existing semantics: it drives the neighbourhood
     * only for a complete-chunk request. Intermediate-state requests retain their requested
     * chunk and drive only the generation dependencies needed to reach that state. They do not
     * drive later stages or complete the surrounding chunks.</p>
     *
     * @param chunkX chunk X
     * @param chunkZ chunk Z
     * @param targetState requested stable generation state
     * @param force whether to force completion of the full neighbourhood for COMPLETE requests
     * @return future completed when the requested state is reached
     */
    public CompletableFuture<IChunk> requestToState(
            int chunkX, int chunkZ, ChunkGenerationState targetState, boolean force) {
        PermanentGenerationException halted = permanentFailure.get();
        if (halted != null) {
            suppressedPermanentFailures.incrementAndGet();
            return CompletableFuture.failedFuture(halted);
        }
        Preconditions.checkNotNull(targetState, "targetState");
        if (targetState != ChunkGenerationState.COMPLETE && !tasksByState.containsKey(targetState)) {
            throw new IllegalArgumentException("Generation target is not a registered stable state: " + targetState);
        }
        final long chunkHash = Level.chunkHash(chunkX, chunkZ);
        final GenerationDemand demand = demands.compute(
                chunkHash,
                (hash, existing) -> {
                    GenerationDemand current = existing == null
                            ? new GenerationDemand(chunkX, chunkZ, chunkHash, targetState) : existing;
                    // Publish the waiter before releasing the per-coordinate map lock. A concurrent
                    // completion or failure must not detach a demand with an unregistered waiter.
                    current.futureFor(targetState);
                    if (existing != null) current.upgradeTarget(targetState);
                    return current;
                });
        CompletableFuture<IChunk> targetFuture = demand.futureFor(targetState);
        halted = permanentFailure.get();
        if (halted != null) {
            suppressedPermanentFailures.incrementAndGet();
            failDemand(demand, halted);
            return targetFuture;
        }
        if (targetState != ChunkGenerationState.COMPLETE) {
            driveDemand(demand);
        }

        IChunk loaded = level.getPhysicalChunkIfLoaded(chunkX, chunkZ);
        if (loaded instanceof Chunk chunk) {
            if (refusePersistentHold(demand,chunk)) return targetFuture;
            completeReachedWaiters(demand, chunk);
            if (hasReachedTarget(chunk, demand)) {
                completeDemand(demand, chunk);
            } else {
                if (force && targetState == ChunkGenerationState.COMPLETE) {
                    driveDemand(demand);
                }
                tryEnqueueStableState(chunk);
                schedule();
            }
        } else if (loaded != null) {
            failDemand(demand, new IllegalStateException(
                    "Chunk generation manager requires Chunk, got " + loaded.getClass().getName()));
        } else {
            if (force && targetState == ChunkGenerationState.COMPLETE) {
                driveDemand(demand);
            }
            ensureDemandChunkAcquired(demand);
        }

        return targetFuture;
    }

    /**
     * Retains a demand and schedules its current dependency frontier to be reevaluated. This is
     * required for forced complete demands whose chunks have no player-driven view.
     * <p>
     * Calls from generation workers are handed to the Level scheduler so demand ownership and
     * dependency reevaluation begin on the Level owner thread instead of being lost.
     */
    private void driveDemand(GenerationDemand demand) {
        PermanentGenerationException halted = permanentFailure.get();
        if (halted != null) { failDemand(demand, halted); return; }
        if (isGenerationWorker()) {
            if (!demand.driveScheduled.compareAndSet(false, true)) return;
            try {
                level.getScheduler().scheduleTask(new Task() {
                    @Override
                    public void onRun(int currentTick) {
                        demand.driveScheduled.set(false);
                        if (level.isClosing()) {
                            failDemand(demand, new IllegalStateException(
                                    "Level closed before generation demand could be driven"));
                            return;
                        }
                        if (demands.get(demand.chunkHash) == demand) {
                            driveDemand(demand);
                        }
                    }

                    @Override
                    public void onCancel() {
                        demand.driveScheduled.set(false);
                        failDemand(demand, new IllegalStateException(
                                "Level scheduler cancelled generation demand handoff"));
                    }
                });
            } catch (RuntimeException schedulingFailure) {
                demand.driveScheduled.set(false);
                failDemand(demand, new IllegalStateException(
                        "Could not schedule generation demand on the level scheduler", schedulingFailure));
            }
            return;
        }
        boolean expanded = retainDriven(demand, demand.chunkHash, demand.targetNativeId.get());
        if (demands.get(demand.chunkHash) != demand) {
            releaseDriven(demand);
            return;
        }
        if (expanded) {
            reevaluateAround(demand.chunkX, demand.chunkZ);
            // A worker handoff can run after the originating scheduler refill has already exited.
            schedule();
        }
    }

    /**
     * Drives the neighbours a driven chunk waits for at its current state, for every demand that
     * still needs the chunk past that state. A neighbour that is not loaded yet, or not far enough,
     * is loaded and driven to the state the stage needs.
     */
    private void driveDependencies(Chunk chunk) {
        if (permanentFailure.get() != null) return;
        final ChunkGenerationState stable = chunk.getGenerationState();
        if (stable.isActive() || independentStage(stable)) return;
        final int state = stable.getNativeId();
        final GenerationDemand[] owners = demandsDrivingPast(chunk.getIndex(), state);
        if (owners == null) return;

        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                if (dx == 0 && dz == 0) continue;

                final int required = requiredNeighborState(chunk.getX(), chunk.getZ(), state, dx, dz);
                if (required < 0) return;

                final int neighborX = chunk.getX() + dx;
                final int neighborZ = chunk.getZ() + dz;
                IChunk loaded = level.getPhysicalChunkIfLoaded(neighborX, neighborZ);
                if (loaded instanceof Chunk neighbor && !neighbor.isDiscarded()
                        && neighbor.getGenerationState().getNativeId() >= required) {
                    continue;
                }

                for (GenerationDemand owner : owners) {
                    driveChunk(owner, neighborX, neighborZ, required);
                }
            }
        }
    }

    private static int requiredNeighborState(int chunkX, int chunkZ, int state, int dx, int dz) {
        return switch (state) {
            case 2, 6, 8 -> state;
            case 4 -> populationNeighborState(chunkX, chunkZ, dx, dz);
            default -> -1;
        };
    }

    /**
     * Loads a chunk a demand depends on and drives it. A chunk that cannot be loaded fails the
     * demand, which releases everything it drives: the chunk is never driven for the demand again,
     * so the demand would otherwise wait forever.
     */
    private void driveChunk(GenerationDemand demand, int chunkX, int chunkZ, int targetNativeId) {
        if (!retainDriven(demand, Level.chunkHash(chunkX, chunkZ), targetNativeId)) return;

        final IChunk acquired;
        try {
            IChunk existing = level.getPhysicalChunkIfLoaded(chunkX, chunkZ);
            acquired = existing instanceof Chunk loaded && !loaded.isDiscarded()
                    ? existing : level.acquireGenerationChunk(chunkX, chunkZ);
        } catch (Throwable throwable) {
            failDemand(demand, new IllegalStateException("Could not load chunk (" + chunkX + ", " + chunkZ
                    + ") needed by demanded chunk (" + demand.chunkX + ", " + demand.chunkZ + ")", throwable));
            return;
        }

        if (!(acquired instanceof Chunk)) {
            failDemand(demand, new IllegalStateException("Chunk generation manager requires Chunk, got "
                    + (acquired == null ? "null" : acquired.getClass().getName())));
            return;
        }

        onChunkViewAcquired(acquired);
    }

    /**
     * Records that a demand needs a chunk driven to at least the given state, keeping the chunk
     * loaded the first time.
     *
     * @return whether the demand needs the chunk further than before
     */
    private boolean retainDriven(GenerationDemand demand, long chunkHash, int targetNativeId) {
        synchronized (drivenChunks) {
            if (demand.drivenReleased) return false;

            final int previous = demand.driven.get(chunkHash);
            if (previous >= targetNativeId) return false;

            demand.driven.put(chunkHash, targetNativeId);
            if (previous < 0) {
                drivenChunks.computeIfAbsent(chunkHash, ignored -> new ArrayList<>(1)).add(demand);
                level.retainGenerationTask(chunkHash);
            }
            return true;
        }
    }

    private void releaseDriven(GenerationDemand demand) {
        final long[] released;
        synchronized (drivenChunks) {
            if (demand.drivenReleased) return;
            demand.drivenReleased = true;

            released = demand.driven.keySet().toLongArray();
            for (long chunkHash : released) {
                final List<GenerationDemand> owners = drivenChunks.get(chunkHash);
                if (owners != null && owners.remove(demand) && owners.isEmpty()) {
                    drivenChunks.remove(chunkHash);
                }
            }
            demand.driven.clear();
        }

        for (long chunkHash : released) {
            level.releaseGenerationTask(chunkHash);
        }
    }

    private GenerationDemand[] demandsDrivingPast(long chunkHash, int state) {
        synchronized (drivenChunks) {
            final List<GenerationDemand> owners = drivenChunks.get(chunkHash);
            if (owners == null) return null;

            GenerationDemand[] driving = null;
            int count = 0;
            for (GenerationDemand owner : owners) {
                if (owner.driven.get(chunkHash) <= state) continue;
                if (driving == null) driving = new GenerationDemand[owners.size()];
                driving[count++] = owner;
            }
            return driving == null || count == driving.length ? driving : Arrays.copyOf(driving, count);
        }
    }

    private boolean isDriven(long chunkHash) {
        synchronized (drivenChunks) {
            return drivenChunks.containsKey(chunkHash);
        }
    }

    private boolean isGenerationWorker() {
        return Thread.currentThread() instanceof ForkJoinWorkerThread worker && worker.getPool() == executor;
    }

    private static boolean hasReachedTarget(Chunk chunk, ChunkGenerationState targetState) {
        return !chunk.hasPersistentGenerationPublicationHold()
                && chunk.getGenerationState().getNativeId() >= targetState.getNativeId()
                && (targetState != ChunkGenerationState.COMPLETE || !chunk.isGenerationPublicationPending());
    }

    private static boolean hasReachedTarget(Chunk chunk, GenerationDemand demand) {
        int target = demand.targetNativeId.get();
        return !chunk.hasPersistentGenerationPublicationHold()
                && chunk.getGenerationState().getNativeId() >= target
                && (target < ChunkGenerationState.COMPLETE.getNativeId() || !chunk.isGenerationPublicationPending());
    }

    private static IllegalStateException heldFailure(Chunk chunk) {
        return new IllegalStateException("Persisted generation publication hold requires explicit recovery: "
                + chunk.getX() + "," + chunk.getZ());
    }

    private boolean refusePersistentHold(GenerationDemand demand,Chunk chunk) {
        if(!chunk.hasPersistentGenerationPublicationHold())return false;
        failDemand(demand,heldFailure(chunk));
        return true;
    }

    private void ensureDemandChunkAcquired(GenerationDemand demand) {
        final IChunk acquired;

        try {
            acquired = level.acquireGenerationChunk(demand.chunkX, demand.chunkZ);
        } catch (Throwable throwable) {
            failDemand(demand, throwable);
            return;
        }

        if (!(acquired instanceof Chunk chunk)) {
            failDemand(demand, new IllegalStateException(
                    "Chunk generation manager requires Chunk, got "
                            + (acquired == null ? "null" : acquired.getClass().getName())));
            return;
        }

        if (refusePersistentHold(demand,chunk)) return;
        completeReachedWaiters(demand, chunk);
        if (hasReachedTarget(chunk, demand)) {
            completeDemand(demand, chunk);
            return;
        }

        onChunkViewAcquired(chunk);
        schedule();
    }

    /**
     * Returns whether the chunk is generating.
     *
     * @param chunkX value for this API
     * @param chunkZ value for this API
     * @return the requested value
     */
    public boolean isGenerating(int chunkX, int chunkZ) {
        final long chunkHash = Level.chunkHash(chunkX, chunkZ);
        if (demands.containsKey(chunkHash)) return true;

        IChunk loaded = level.getPhysicalChunkIfLoaded(chunkX, chunkZ);
        if (!(loaded instanceof Chunk chunk)) return false;

        ChunkGenerationState state = chunk.getGenerationState();
        if (state.isActive()) return true;

        generationQueueLock.lock();
        try {
            if (permanentFailure.get() != null) return false;
            Long2ObjectOpenHashMap<GenerationRequest> byChunk = requestsByState.get(state);
            return byChunk != null && byChunk.containsKey(chunkHash);
        } finally {
            generationQueueLock.unlock();
        }
    }

    /**
     * Returns whether a full-completion request currently owns this chunk.
     *
     * @param chunkX chunk X
     * @param chunkZ chunk Z
     * @return true when the active demand targets {@link ChunkGenerationState#COMPLETE}
     */
    public boolean hasCompleteDemand(int chunkX, int chunkZ) {
        GenerationDemand demand = demands.get(Level.chunkHash(chunkX, chunkZ));
        return demand != null && demand.targetNativeId.get() == ChunkGenerationState.COMPLETE.getNativeId();
    }

    /**
     * Captures a best-effort snapshot of generation ownership for diagnostics. The demand,
     * chunk, and queue fields are read independently and may describe adjacent scheduling instants.
     *
     * @param chunkX chunk X
     * @param chunkZ chunk Z
     * @return the current demand, physical chunk, and scheduler request observations
     */
    public GenerationDiagnostic getGenerationDiagnostic(int chunkX, int chunkZ) {
        long chunkHash = Level.chunkHash(chunkX, chunkZ);
        GenerationDemand demand = demands.get(chunkHash);
        ChunkGenerationState demandTarget = demand == null ? null : stateForNativeId(demand.targetNativeId.get());
        int drivenChunkCount = 0;
        boolean driveScheduled = false;
        if (demand != null) {
            synchronized (drivenChunks) {
                drivenChunkCount = demand.driven.size();
            }
            driveScheduled = demand.driveScheduled.get();
        }
        IChunk physicalChunk = level.getPhysicalChunkIfLoaded(chunkX, chunkZ);
        ChunkGenerationState chunkState = physicalChunk instanceof Chunk chunk ? chunk.getGenerationState() : null;
        ChunkGenerationState requestState = null;
        boolean queued = false;
        long ageMillis = 0;
        int deferrals = 0;
        generationQueueLock.lock();
        try {
            for (Map.Entry<ChunkGenerationState, Long2ObjectOpenHashMap<GenerationRequest>> entry
                    : requestsByState.entrySet()) {
                GenerationRequest request = entry.getValue().get(chunkHash);
                if (request != null) {
                    requestState = entry.getKey();
                    queued = request.queued;
                    ageMillis = (System.nanoTime() - request.createdNanos) / 1_000_000L;
                    deferrals = request.deferrals;
                    break;
                }
            }
        } finally {
            generationQueueLock.unlock();
        }
        return new GenerationDiagnostic(chunkState, demandTarget, requestState, queued,
                pendingCount.get(), inFlight.get(), drivenChunkCount, driveScheduled, drivenCeiling(chunkHash),
                level.isChunkViewRetained(chunkHash), suspendedTasks.get(), ageMillis, deferrals,
                describeDependency(chunkX, chunkZ, chunkState));
    }

    /** One bounded, loaded-only diagnostic sample. Never drives dependencies or schedules work. */
    private String describeDependency(int x, int z, ChunkGenerationState state) {
        if (state == null) return "unloaded";
        if (state.isActive()) return "executing";
        if (independentStage(state)) return "independent";
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                if (dx == 0 && dz == 0) continue;
                int need = requiredNeighborState(x, z, state.getNativeId(), dx, dz);
                if (need < 0) return "none";
                IChunk loaded = level.getPhysicalChunkIfLoaded(x + dx, z + dz);
                int actual = loaded instanceof Chunk c && !c.isDiscarded() ? c.getGenerationState().getNativeId() : -1;
                if (actual < need) return (x + dx) + "," + (z + dz) + "@" + actual + "/" + need;
            }
        }
        return "ready";
    }

    private static ChunkGenerationState stateForNativeId(int nativeId) {
        for (ChunkGenerationState state : ChunkGenerationState.values()) {
            if (state.getNativeId() == nativeId) return state;
        }
        return null;
    }

    /**
     * Snapshot of one chunk's independently sampled demand and scheduler state.
     *
     * @param chunkState physical chunk state, or null when the chunk is not loaded
     * @param demandTarget active requested stable state, or null when no generation demand exists
     * @param requestState registered stable-state scheduler request, or null when none exists
     * @param queued whether the registered request is currently in the dispatch queue
     * @param pendingCount current global queued request count
     * @param inFlightCount current global active task count
     * @param drivenChunkCount number of chunks currently retained by the demand
     * @param driveScheduled whether a Level-scheduler handoff is pending
     */
    @ApiStatus.Internal
    public record GenerationDiagnostic(@Nullable ChunkGenerationState chunkState,
                                       @Nullable ChunkGenerationState demandTarget,
                                       @Nullable ChunkGenerationState requestState,
                                       boolean queued, int pendingCount, int inFlightCount,
                                       int drivenChunkCount, boolean driveScheduled,
                                       int drivenCeiling, boolean view, int suspended, long ageMillis,
                                       int deferrals, String dependency) {
    }

    /**
     * Returns the active generation job count.
     * @return the requested value
     */
    public int getInFlightCount() {
        return inFlight.get();
    }

    /**
     * Returns the queued generation job count.
     * @return the requested value
     */
    public int getPendingCount() {
        return pendingCount.get();
    }

    /**
     * Returns the generation dispatch high-water mark.
     *
     * @return generation dispatch high-water mark
     */
    public int getMaxInFlight() {
        return refillHighWater;
    }

    /**
     * Generates terrain on the current thread.
     *
     * @param inputChunk value for this API
     * @return the requested value
     */
    public IChunk generateTerrainSynchronously(IChunk inputChunk) {
        PermanentGenerationException halted = permanentFailure.get();
        if (halted != null) { suppressedPermanentFailures.incrementAndGet(); throw halted; }
        if (!(inputChunk instanceof Chunk chunk)) {
            throw new IllegalArgumentException("Chunk generation manager requires Chunk, got " + inputChunk.getClass().getName());
        }

        if(chunk.hasPersistentGenerationPublicationHold())throw heldFailure(chunk);
        if (hasReachedTarget(chunk, terrainReadyState)) {
            notifySynchronousProgress(chunk);
            return chunk;
        }

        if (chunk.getGenerationState().isActive()) {
            return chunk;
        }

        ChunkGenerationTask task = tasksByState.get(chunk.getGenerationState());
        if (hasReachedTarget(chunk, terrainReadyState)) {
            notifySynchronousProgress(chunk);
            return chunk;
        }

        if (task == null || task.stableState() != ChunkGenerationState.NEEDS_GENERATION) {
            throw new IllegalStateException(
                    "Cannot synchronously generate terrain for chunk ("+ chunk.getX() + ", " + chunk.getZ() + ") in generator '" + generator.getName() + "' from state " + chunk.getGenerationState());
        }

        if (!chunk.compareAndSetGenerationState(task.stableState(), task.activeState())) {
            return chunk;
        }

        final ChunkGenerationState resultState;
        try {
            resultState = executeTask(chunk, task);
        } catch (Throwable throwable) {
            PermanentGenerationException permanent = PermanentGenerationException.find(throwable);
            if (permanent != null) haltPermanently(permanent);
            if (chunk.compareAndSetGenerationState(task.activeState(), task.failureState())) {
                enqueueStableState(chunk);
            }

            GenerationDemand demand = demands.get(chunk.getIndex());
            if (demand != null) {
                failDemand(demand, throwable);
            }

            schedule();
            throw new IllegalStateException(
                    "Synchronous terrain generation failed for chunk (" + chunk.getX() + ", " + chunk.getZ()
                            + ") in level '" + level.getFolderName() + "'", throwable);
        }

        if (resultState == null) {
            if (chunk.compareAndSetGenerationState(task.activeState(), task.failureState())) {
                enqueueStableState(chunk);
            }

            schedule();
            throw new IllegalStateException(
                    "Synchronous terrain generation returned failure for chunk ("
                            + chunk.getX() + ", " + chunk.getZ() + ")");
        }

        if (!chunk.compareAndSetGenerationState(task.activeState(), resultState)) {
            throw new IllegalStateException(
                    "Synchronous terrain generation completed for chunk (" + chunk.getX() + ", " + chunk.getZ()
                            + ") but state changed from " + task.activeState() + " to " + chunk.getGenerationState());
        }

        if(chunk.hasPersistentGenerationPublicationHold()){
            failDemand(chunk.getIndex(),heldFailure(chunk));
            throw heldFailure(chunk);
        }
        if (!chunk.isInitiated()) {
            level.initializeAcquiredChunk(chunk);
        }

        notifySynchronousProgress(chunk);
        return chunk;
    }

    private void notifySynchronousProgress(Chunk chunk) {
        GenerationDemand demand = demands.get(chunk.getIndex());
        if (demand != null) {
            completeReachedWaiters(demand, chunk);
            if (hasReachedTarget(chunk, demand)) {
                completeDemand(demand, chunk);
            }
        }

        reevaluateAround(chunk.getX(), chunk.getZ());
        schedule();
    }

    /**
     * Re-evaluates generation when a chunk becomes loaded.
     *
     * @param loadedChunk loaded chunk
     */
    @ApiStatus.Internal
    public void onChunkLoaded(IChunk loadedChunk) {
        if (!(loadedChunk instanceof Chunk chunk) || chunk.isDiscarded() || level.isClosing()) return;
        if(chunk.hasPersistentGenerationPublicationHold()){
            failDemand(chunk.getIndex(),heldFailure(chunk));return;
        }

        if (chunk.getGenerationState() == ChunkGenerationState.COMPLETE) {
            chunk.setAvailable(true);
        }

        GenerationDemand demand = demands.get(chunk.getIndex());
        if (demand != null) {
            completeReachedWaiters(demand, chunk);
            if (hasReachedTarget(chunk, demand)) {
                completeDemand(demand, chunk);
            }
        }

        if (chunk.getGenerationState() == ChunkGenerationState.NEEDS_GENERATION) {
            enqueueStableState(chunk);
        } else {
            reevaluateAround(chunk.getX(), chunk.getZ());
        }

        schedule();
    }

    /**
     * Restores generation eligibility when a physical view acquires an existing chunk.
     *
     * @param loadedChunk acquired chunk
     */
    @ApiStatus.Internal
    public void onChunkViewAcquired(IChunk loadedChunk) {
        if (!(loadedChunk instanceof Chunk chunk) || chunk.isDiscarded() || level.isClosing()) return;
        if (!isCurrentChunk(chunk)) return;
        if(chunk.hasPersistentGenerationPublicationHold()){
            failDemand(chunk.getIndex(),heldFailure(chunk));return;
        }

        if (chunk.getGenerationState() == ChunkGenerationState.COMPLETE) {
            chunk.setAvailable(true);
        }

        if (chunk.getGenerationState() == ChunkGenerationState.NEEDS_GENERATION) {
            enqueueStableStateChecked(chunk, ChunkGenerationState.NEEDS_GENERATION);
        } else {
            reevaluateAround(chunk.getX(), chunk.getZ());
        }
    }

    /**
     * Runs generation scheduling after a physical view acquisition batch.
     */
    @ApiStatus.Internal
    public void onChunkViewAcquisitionComplete() {
        if (!level.isClosing()) {
            schedule();
        }
    }

    private void enqueue(GenerationRequest request) {
        generationQueueLock.lock();
        try {
            enqueueLocked(request);
        } finally {
            generationQueueLock.unlock();
        }
    }

    private void enqueueLocked(GenerationRequest request) {
        if (permanentFailure.get() != null) return;
        if (requestsByState.get(request.state).get(request.chunkHash) != request || request.queued) return;

        request.queued = true;
        pendingCount.incrementAndGet();
        pending.offerLast(request);
    }

    private void enqueueStableState(Chunk chunk) {
        ChunkGenerationState state = chunk.getGenerationState();
        if (state.isActive() || !tasksByState.containsKey(state)) return;
        if (!isCurrentChunk(chunk)) return;

        enqueueStableStateChecked(chunk, state);
    }

    /** The caller has already verified that the chunk is current and its state has a task. */
    private void enqueueStableStateChecked(Chunk chunk, ChunkGenerationState state) {
        if (permanentFailure.get() != null || !needsProgress(chunk, state)) return;
        final long chunkHash = chunk.getIndex();

        generationQueueLock.lock();
        try {
            if (permanentFailure.get() != null) return;
            Long2ObjectOpenHashMap<GenerationRequest> byChunk = requestsByState.get(state);
            GenerationRequest request = byChunk.get(chunkHash);
            if (request == null) {
                request = new GenerationRequest(chunkHash, chunk.getX(), chunk.getZ(), state);
                byChunk.put(chunkHash, request);
            }
            enqueueLocked(request);
        } finally {
            generationQueueLock.unlock();
        }
    }

    private void tryEnqueueStableState(Chunk chunk) {
        ChunkGenerationState state = chunk.getGenerationState();
        if (state.isActive() || !tasksByState.containsKey(state)) return;
        if (!isCurrentChunk(chunk) || !needsProgress(chunk, state)) return;

        if (!dependenciesSatisfied(chunk, state)) {
            driveDependencies(chunk);
            return;
        }
        enqueueStableStateChecked(chunk, state);
    }

    private GenerationRequest pollPending() {
        generationQueueLock.lock();
        try {
            GenerationRequest request = pending.pollFirst();
            if (request != null) {
                pendingCount.decrementAndGet();
                request.queued = false;
            }
            return request;
        } finally {
            generationQueueLock.unlock();
        }
    }

    private boolean isRegisteredRequest(GenerationRequest request) {
        generationQueueLock.lock();
        try {
            return requestsByState.get(request.state).get(request.chunkHash) == request;
        } finally {
            generationQueueLock.unlock();
        }
    }

    private boolean removeRequest(GenerationRequest request) {
        generationQueueLock.lock();
        try {
            Long2ObjectOpenHashMap<GenerationRequest> byChunk = requestsByState.get(request.state);
            if (byChunk.get(request.chunkHash) != request) return false;
            byChunk.remove(request.chunkHash);
            return true;
        } finally {
            generationQueueLock.unlock();
        }
    }

    private void discardRequestUnlessRequeued(GenerationRequest request) {
        generationQueueLock.lock();
        try {
            Long2ObjectOpenHashMap<GenerationRequest> byChunk = requestsByState.get(request.state);
            if (!request.queued && byChunk.get(request.chunkHash) == request) {
                byChunk.remove(request.chunkHash);
            }
        } finally {
            generationQueueLock.unlock();
        }
    }

    private void reevaluateAround(int chunkX, int chunkZ) {
        if (permanentFailure.get() != null) return;
        dirtyCenters.add(new SpatialKey(Level.chunkHash(chunkX, chunkZ)));
        schedule();
    }

    private void processReevaluations() {
        if (dirtyCenters.isEmpty()) return;

        LongOpenHashSet affected = new LongOpenHashSet();
        for (SpatialKey center : dirtyCenters) {
            if (!dirtyCenters.remove(center)) continue;
            int chunkX = Level.getHashX(center.chunkHash());
            int chunkZ = Level.getHashZ(center.chunkHash());
            for (int dx = -1; dx <= 1; dx++) {
                for (int dz = -1; dz <= 1; dz++) {
                    affected.add(Level.chunkHash(chunkX + dx, chunkZ + dz));
                }
            }
        }

        for (long hash : affected) {
            IChunk loaded = level.getPhysicalChunkIfLoaded(Level.getHashX(hash), Level.getHashZ(hash));
            if (loaded instanceof Chunk chunk) {
                tryEnqueueStableState(chunk);
            }
        }
    }

    private boolean independentStage(ChunkGenerationState state) {
        if (!boundedDemand || (state != ChunkGenerationState.NEEDS_POPULATION
                && state != ChunkGenerationState.NEEDS_CFRD)) return false;
        ChunkGenerationTask task = tasksByState.get(state);
        return task != null && task.dependency() == ChunkGenerationDependency.NONE;
    }

    private boolean dependenciesSatisfied(Chunk center, ChunkGenerationState state) {
        if (independentStage(state)) return true;
        return switch (state.getNativeId()) {
            case 0 -> true;
            case 2, 6, 8 -> hasNeighborhoodState(center.getX(), center.getZ(), state.getNativeId());
            case 4 -> hasPopulationNeighborhoodState(center);
            default -> true;
        };
    }

    private boolean hasNeighborhoodState(int chunkX, int chunkZ, int minimumState) {
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                IChunk loaded = level.getPhysicalChunkIfLoaded(chunkX + dx, chunkZ + dz);
                if (!(loaded instanceof Chunk chunk) || chunk.isDiscarded()) return false;
                if (chunk.getGenerationState().getNativeId() < minimumState) return false;
            }
        }

        return true;
    }

    private boolean hasPopulationNeighborhoodState(Chunk center) {
        final int chunkX = center.getX();
        final int chunkZ = center.getZ();

        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                if (dx == 0 && dz == 0) continue;

                IChunk loaded = level.getPhysicalChunkIfLoaded(chunkX + dx, chunkZ + dz);
                if (!(loaded instanceof Chunk chunk) || chunk.isDiscarded()) return false;

                int requiredState = populationNeighborState(chunkX, chunkZ, dx, dz);
                if (chunk.getGenerationState().getNativeId() < requiredState) return false;
            }
        }

        return true;
    }

    private static int populationNeighborState(int chunkX, int chunkZ, int dx, int dz) {
        final boolean oddX = (chunkX & 1) != 0;
        final boolean oddZ = (chunkZ & 1) != 0;

        if (!oddX && !oddZ) return 4;
        if (!oddX) return 6;
        if (!oddZ) return dz == 0 ? 6 : 4;
        return dz == 0 ? 4 : 6;
    }

    private boolean hasPhysicalNeighborhood(int chunkX, int chunkZ) {
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                IChunk loaded = level.getPhysicalChunkIfLoaded(chunkX + dx, chunkZ + dz);
                if (!(loaded instanceof Chunk chunk) || chunk.isDiscarded()) return false;
            }
        }

        return true;
    }

    private void schedule() {
        if (level.isClosing() || permanentFailure.get() != null) return;
        schedulerRequested.set(true);

        if (!schedulerRunning.compareAndSet(false, true)) return;
        try {
            executor.execute(this::runScheduler);
        } catch (RuntimeException exception) {
            schedulerRunning.set(false);
            if (!level.isClosing()) {
                log.error("Could not submit chunk generation scheduler for level '{}'", level.getFolderName(), exception);
            }
        }
    }

    private void runScheduler() {
        try {
            do {
                if (level.isClosing() || permanentFailure.get() != null) return;
                schedulerRequested.set(false);
                refill();
            } while (schedulerRequested.get() && !level.isClosing());
        } catch (Throwable throwable) {
            log.error("Chunk generation scheduler failed for level '{}'", level.getFolderName(), throwable);
        } finally {
            schedulerRunning.set(false);
            if (schedulerRequested.get() && !level.isClosing()) schedule();
        }
    }

    private void refill() {
        if (level.isClosing() || permanentFailure.get() != null) return;

        processReevaluations();

        final int active = inFlight.get();
        if (active >= refillLowWater || pendingCount.get() == 0) return;

        int dispatchAllowance = refillHighWater - active;
        if (dispatchAllowance <= 0) return;

        final List<ViewSource> viewSources = snapshotViewSources();
        final List<ChunkBuildOrderPolicy.RegionSource> regionSources = snapshotRegionSources();
        final List<Candidate> candidates = new ArrayList<>();
        final List<GenerationRequest> deferred = new ArrayList<>();
        List<Chunk> blocked = null;

        GenerationRequest request;
        while ((request = pollPending()) != null) {
            if (!isRegisteredRequest(request)) continue;

            Chunk chunk = resolveChunk(request);
            if (chunk == null) {
                discardRequestUnlessRequeued(request);
                continue;
            }

            if (chunk.getGenerationState() != request.state) {
                removeRequest(request);
                continue;
            }

            ChunkGenerationTask task = tasksByState.get(request.state);
            if (task == null) {
                removeRequest(request);
                failDemand(request.chunkHash, new IllegalStateException(
                        "No generation task for chunk (" + request.chunkX + ", " + request.chunkZ
                                + ") in generator '" + generator.getName() + "' at state " + request.state));
                continue;
            }

            int stateId = request.state.getNativeId();
            boolean needsExtraPhysicalCheck = stateId >= 2
                && stateId != 2 && stateId != 4 && stateId != 6 && stateId != 8;
            if (!dependenciesSatisfied(chunk, request.state)
                || needsExtraPhysicalCheck && !hasPhysicalNeighborhood(request.chunkX, request.chunkZ)) {
                removeRequest(request);
                if (blocked == null) blocked = new ArrayList<>();
                blocked.add(chunk);
                continue;
            }

            candidates.add(new Candidate(request, chunk, task, calculatePriority(request, viewSources, regionSources)));
        }

        candidates.sort(Candidate.COMPARATOR);

        int index = 0;
        while (index < candidates.size() && dispatchAllowance > 0) {
            Candidate candidate = candidates.get(index++);
            GenerationRequest candidateRequest = candidate.request();

            if (!removeRequest(candidateRequest)) continue;

            if (launch(candidate)) {
                dispatchAllowance--;
            }
        }

        while (index < candidates.size()) {
            GenerationRequest candidateRequest = candidates.get(index++).request();
            if (isRegisteredRequest(candidateRequest)) {
                deferred.add(candidateRequest);
            }
        }

        for (GenerationRequest deferredRequest : deferred) {
            deferredRequest.deferrals++;
            enqueue(deferredRequest);
        }

        if (blocked != null) {
            for (Chunk chunk : blocked) {
                driveDependencies(chunk);
            }
        }

        if (inFlight.get() == 0 && pendingCount.get() > 0) {
            schedulerRequested.set(true);
        }
    }

    private Chunk resolveChunk(GenerationRequest request) {
        IChunk loaded = level.getPhysicalChunkIfLoaded(request.chunkX, request.chunkZ);
        if (loaded == null) return null;

        if (!(loaded instanceof Chunk chunk)) {
            removeRequest(request);
            failDemand(request.chunkHash, new IllegalStateException(
                    "Chunk generation manager requires Chunk, got " + loaded.getClass().getName()));
            return null;
        }

        return isCurrentChunk(chunk) && needsProgress(chunk, request.state) ? chunk : null;
    }

    private boolean isSameChunkIdentity(Chunk chunk) {
        return !chunk.isDiscarded()
                && level.getPhysicalChunkIfLoaded(chunk.getX(), chunk.getZ()) == chunk;
    }

    private boolean isCurrentChunk(Chunk chunk) {
        return isSameChunkIdentity(chunk)
                && (level.isChunkViewRetained(chunk.getIndex()) || demands.containsKey(chunk.getIndex())
                || isDriven(chunk.getIndex()));
    }

    /** A retained reference protects identity, but by itself is not a request for another stage. */
    private boolean needsProgress(Chunk chunk, ChunkGenerationState state) {
        if (!boundedDemand || level.isChunkViewRetained(chunk.getIndex())) return true;
        GenerationDemand direct = demands.get(chunk.getIndex());
        int boundary = state.getNativeId();
        return (direct != null && direct.targetNativeId.get() > boundary)
                || drivenCeiling(chunk.getIndex()) > boundary;
    }

    private int drivenCeiling(long hash) {
        synchronized (drivenChunks) {
            List<GenerationDemand> owners = drivenChunks.get(hash);
            int highest = -1;
            if (owners != null) {
                for (int i = 0; i < owners.size(); i++) {
                    highest = Math.max(highest, owners.get(i).driven.get(hash));
                }
            }
            return highest;
        }
    }

    private boolean launch(Candidate candidate) {
        final GenerationRequest request = candidate.request();
        final Chunk chunk = candidate.chunk();
        final ChunkGenerationTask task = candidate.task();
        if (level.isClosing() || permanentFailure.get() != null) return false;
        if (!isCurrentChunk(chunk) || !needsProgress(chunk, task.stableState())) return false;
        if (!chunk.compareAndSetGenerationState(task.stableState(), task.activeState())) return false;

        inFlight.incrementAndGet();
        level.retainGenerationTask(chunk.getIndex());

        try {
            executor.execute(() -> runTask(request, chunk, task));
            return true;
        } catch (Throwable throwable) {
            if (chunk.compareAndSetGenerationState(task.activeState(), task.failureState())) {
                enqueueStableState(chunk);
            }

            inFlight.decrementAndGet();
            level.releaseGenerationTask(chunk.getIndex());
            failDemand(request.chunkHash, throwable);
            schedule();
            return false;
        }
    }

    private void runTask(GenerationRequest request, Chunk chunk, ChunkGenerationTask task) {
        if (!isSameChunkIdentity(chunk)) {
            finishTask(request);
            return;
        }

        PermanentGenerationException halted = permanentFailure.get();
        if (halted != null) {
            finishTaskExecution(request, chunk, task, null, halted, false);
            return;
        }
        final CompletableFuture<ChunkGenerationState> execution;
        try {
            execution = executeTaskAsync(chunk, task);
        } catch (Throwable throwable) {
            finishTaskExecution(request, chunk, task, null, throwable, false);
            return;
        }

        boolean suspended = !execution.isDone();
        if (suspended) {
            suspendedTasks.incrementAndGet();
            // Async barriers must not occupy a generation worker or prevent their dependency
            // chunks from being dispatched through this same manager.
            inFlight.decrementAndGet();
            schedule();
        }
        execution.whenComplete((resultState, failure) ->
                finishTaskExecution(request, chunk, task, resultState, failure, suspended));
    }

    private void finishTaskExecution(GenerationRequest request, Chunk chunk, ChunkGenerationTask task,
                                     ChunkGenerationState resultState, Throwable failure, boolean suspended) {
        if (failure == null) failure = permanentFailure.get();
        if (failure != null) {
            PermanentGenerationException permanent = PermanentGenerationException.find(failure);
            if (permanent != null) haltPermanently(permanent);
            if (!isSameChunkIdentity(chunk)) {
                finishTask(request, suspended);
                return;
            }

            boolean rolledBack = chunk.compareAndSetGenerationState(task.activeState(), task.failureState());
            if (rolledBack && isCurrentChunk(chunk)) {
                enqueueStableState(chunk);
            } else if (!rolledBack) {
                log.error("Could not roll generation state back for chunk ({}, {}) in level '{}' after task '{}': "
                                + "expected {}, actual {}", request.chunkX, request.chunkZ, level.getFolderName(),
                        task.name(), task.activeState(), chunk.getGenerationState());
            }

            if (permanentFailure.get() == null) {
                log.error("Chunk generation task '{}' failed for chunk ({}, {}) in level '{}'; rolled back {} -> {}",
                        task.name(), request.chunkX, request.chunkZ, level.getFolderName(), task.activeState(),
                        task.failureState(), failure);
            }
            failDemand(request.chunkHash, failure);
            finishTask(request, suspended);
            return;
        }

        if (!isSameChunkIdentity(chunk)) {
            finishTask(request, suspended);
            return;
        }

        if (resultState == null) {
            if (chunk.compareAndSetGenerationState(task.activeState(), task.failureState()) && isCurrentChunk(chunk)) {
                enqueueStableState(chunk);
            }
            finishTask(request, suspended);
            return;
        }

        if (!chunk.compareAndSetGenerationState(task.activeState(), resultState)) {
            failDemand(request.chunkHash, new IllegalStateException(
                    "Chunk (" + request.chunkX + ", " + request.chunkZ + ") completed generation task '"
                            + task.name() + "' but state changed from " + task.activeState() + " to "
                            + chunk.getGenerationState()));
            finishTask(request, suspended);
            return;
        }

        if(chunk.hasPersistentGenerationPublicationHold()){
            failDemand(request.chunkHash,heldFailure(chunk));
            finishTask(request,suspended);
            return;
        }
        if (resultState == ChunkGenerationState.NEEDS_COMPLETION) {
            submitCompletion(request, chunk);
        }

        if (!isCurrentChunk(chunk)) {
            finishTask(request, suspended);
            return;
        }

        if (!chunk.isInitiated()) {
            level.initializeAcquiredChunk(chunk);
        }

        GenerationDemand demand = demands.get(request.chunkHash);
        if (demand != null) {
            completeReachedWaiters(demand, chunk);
            if (hasReachedTarget(chunk, demand)) {
                completeDemand(demand, chunk);
            }
        }

        reevaluateAround(request.chunkX, request.chunkZ);
        finishTask(request, suspended);
    }

    private CompletableFuture<ChunkGenerationState> executeTaskAsync(Chunk chunk, ChunkGenerationTask task) {
        if (task.stableState() == ChunkGenerationState.NEEDS_GENERATION && !chunk.isStorageResolved()) {
            boolean loadedFromStorage = chunk.getProvider().loadPersistentChunk(chunk);
            if (!isSameChunkIdentity(chunk)) return CompletableFuture.completedFuture(null);

            if (!chunk.isStorageResolved()) {
                throw new IllegalStateException(
                        "Provider did not resolve storage for chunk (" + chunk.getX() + ", " + chunk.getZ() + ")");
            }

            if (loadedFromStorage) {
                // Raw held COMPLETE is internal quarantine, not a request to
                // run old population/lighting/publication callbacks on recovery.
                return CompletableFuture.completedFuture(chunk.hasPersistentGenerationPublicationHold()
                        ? ChunkGenerationState.COMPLETE : ChunkGenerationState.NEEDS_CFRD);
            }
        } else if (!chunk.isInitiated()) {
            level.initializeAcquiredChunk(chunk);
        }

        if (task.stableState() == ChunkGenerationState.NEEDS_LIGHTING) {
            if (!level.getInitialLightingManager().process(chunk)) return CompletableFuture.completedFuture(null);
            if (boundedDemand) return generator.afterInitialLighting(chunk).thenApply(ignored -> task.successState());
            return CompletableFuture.completedFuture(task.successState());
        }

        if (task.firstStage() == null) return CompletableFuture.completedFuture(task.successState());

        return generator.runGenerationTaskAsync(chunk, task).thenApply(ignored -> task.successState());
    }

    private ChunkGenerationState executeTask(Chunk chunk, ChunkGenerationTask task) {
        return executeTaskAsync(chunk, task).join();
    }

    private void submitCompletion(GenerationRequest request, Chunk chunk) {
        long chunkHash = request.chunkHash;
        level.retainGenerationTask(chunkHash);
        try {
            executor.execute(() -> {
                try {
                    completeChunk(request, chunk).whenComplete((ignored, failure) -> {
                        try {
                            if (failure != null) failChunkPublication(request, chunk, failure);
                        } finally {
                            level.releaseGenerationTask(chunkHash);
                            schedule();
                        }
                    });
                } catch (Throwable failure) {
                    try { failChunkPublication(request, chunk, failure); }
                    finally { level.releaseGenerationTask(chunkHash); schedule(); }
                }
            });
        } catch (Throwable throwable) {
            level.releaseGenerationTask(chunkHash);
            failDemand(chunkHash, throwable);
        }
    }

    private CompletableFuture<Void> completeChunk(GenerationRequest request, Chunk chunk) {
        PermanentGenerationException halted = permanentFailure.get();
        if (halted != null) { failDemand(request.chunkHash, halted); return CompletableFuture.completedFuture(null); }
        if (!isSameChunkIdentity(chunk)) return CompletableFuture.completedFuture(null);
        if(chunk.hasPersistentGenerationPublicationHold()){
            failDemand(request.chunkHash,heldFailure(chunk));return CompletableFuture.completedFuture(null);
        }
        boolean durable = generator.requiresDurableChunkPublication();
        boolean transitioned = durable ? chunk.beginGenerationPublication() : chunk.compareAndSetGenerationState(
                ChunkGenerationState.NEEDS_COMPLETION, ChunkGenerationState.COMPLETE);
        if (!transitioned) {
            if (chunk.getGenerationState() != ChunkGenerationState.COMPLETE) {
                failDemand(request.chunkHash, new IllegalStateException("Chunk could not enter storage COMPLETE: " + request.chunkHash));
                return CompletableFuture.completedFuture(null);
            }
            // Another completion owner is already writing. It alone releases the fence.
            if (chunk.isGenerationPublicationPending()) return CompletableFuture.completedFuture(null);
        }
        if (!isSameChunkIdentity(chunk)) return CompletableFuture.completedFuture(null);
        if (transitioned && durable) {
            // Keep the generation retain until this future terminates. No worker blocks
            // on level-owned persistence, and native storage can see internal COMPLETE.
            return java.util.Objects.requireNonNull(generator.afterChunkStorageComplete(chunk), "publication hook")
                    .thenRun(() -> {
                        if (level.isClosing() || !isSameChunkIdentity(chunk)) {
                            throw new java.util.concurrent.CancellationException("Level closed or chunk replaced before publication");
                        }
                        PermanentGenerationException failure = permanentFailure.get();
                        if (failure != null) throw failure;
                        if (!chunk.confirmGenerationPublication()) throw new IllegalStateException("Publication ownership changed");
                        finishPublishedChunk(request, chunk, true);
                    });
        }
        finishPublishedChunk(request, chunk, transitioned);
        return CompletableFuture.completedFuture(null);
    }

    private void failChunkPublication(GenerationRequest request, Chunk chunk, Throwable failure) {
        // COMPLETE is internal storage state now. Do not roll it back or expose it
        // on uncertain durable outcome. A reopened Level is the recovery boundary.
        if (level.isClosing() || !generator.requiresDurableChunkPublication()) {
            failDemand(request.chunkHash, failure); return;
        }
        if (!isSameChunkIdentity(chunk)) {
            failDemand(request.chunkHash, failure); return;
        }
        chunk.setAvailable(false);
        PermanentGenerationException marker = PermanentGenerationException.find(failure);
        if (marker == null) {
            Throwable cause = failure;
            while ((cause instanceof java.util.concurrent.CompletionException
                    || cause instanceof java.util.concurrent.ExecutionException) && cause.getCause() != null) cause = cause.getCause();
            marker = new PermanentGenerationException("Durable chunk publication failed", cause);
        }
        haltPermanently(marker);
        failDemand(request.chunkHash, marker);
    }

    private void finishPublishedChunk(GenerationRequest request, Chunk chunk, boolean transitioned) {
        if (level.isClosing() || !isSameChunkIdentity(chunk) || chunk.isGenerationPublicationPending()) return;
        if (transitioned) Level.GENERATED_CHUNK_COUNT.incrementAndGet();
        if (isCurrentChunk(chunk)) {
            chunk.setAvailable(true);
            GenerationDemand demand = demands.get(request.chunkHash);
            if (demand != null) {
                completeReachedWaiters(demand, chunk);
                if (hasReachedTarget(chunk, demand)) completeDemand(demand, chunk);
            }
            reevaluateAround(request.chunkX, request.chunkZ);
        }
        schedule();
    }

    private void finishTask(GenerationRequest request) {
        finishTask(request, false);
    }

    private void finishTask(GenerationRequest request, boolean suspended) {
        if (suspended) suspendedTasks.decrementAndGet();
        else inFlight.decrementAndGet();
        level.releaseGenerationTask(request.chunkHash);
        schedule();
    }

    /** First permanent cause for this Level manager, or null while generation remains available. */
    public PermanentGenerationException getPermanentFailure() { return permanentFailure.get(); }

    /** Count of repeated failed tasks and rejected demands; repeats do not emit stack traces. */
    public long getSuppressedPermanentFailureCount() { return suppressedPermanentFailures.get(); }

    /**
     * Stops this Level's generation after an explicitly permanent durable-state failure.
     * Existing worker ownership drains normally; no chunk is declared complete by this method.
     * @param failure explicit permanent marker, not a transient I/O/admission failure
     */
    public void haltPermanently(PermanentGenerationException failure) {
        java.util.Objects.requireNonNull(failure, "failure");
        if (!permanentFailure.compareAndSet(null, failure)) {
            suppressedPermanentFailures.incrementAndGet();
            return;
        }
        generationQueueLock.lock();
        try {
            pending.clear();
            pendingCount.set(0);
            requestsByState.values().forEach(Map::clear);
            dirtyCenters.clear();
            schedulerRequested.set(false);
        } finally { generationQueueLock.unlock(); }
        // No callbacks under the queue lock. A racing request rechecks the latch after registration.
        for (GenerationDemand demand : List.copyOf(demands.values())) failDemand(demand, failure);
        log.error("Permanent chunk generation failure in level '{}'; generation halted until Level reopen/recovery; "
                + "repeated failures are counted without further stack traces", level.getFolderName(), failure);
    }

    private void completeReachedWaiters(GenerationDemand demand, Chunk chunk) {
        PermanentGenerationException halted = permanentFailure.get();
        if (halted != null) { failDemand(demand, halted); return; }
        if(refusePersistentHold(demand,chunk))return;
        final int state = chunk.getGenerationState().getNativeId();
        if (state >= terrainReadyState.getNativeId()) demand.terrainFuture.complete(chunk);
        boolean publicationReady = state >= ChunkGenerationState.COMPLETE.getNativeId()
                && !chunk.isGenerationPublicationPending();
        if (publicationReady) demand.completionFuture.complete(chunk);
        demand.stateFutures.forEach((target, future) -> {
            if (state >= target && (target < ChunkGenerationState.COMPLETE.getNativeId() || publicationReady)) future.complete(chunk);
        });
    }

    private void completeDemand(GenerationDemand demand, Chunk chunk) {
        // Recheck the ceiling atomically with respect to a concurrent terrain -> COMPLETE upgrade.
        // User callbacks and release of driven references must remain outside the map lock.
        AtomicBoolean detached = new AtomicBoolean();
        demands.computeIfPresent(demand.chunkHash, (hash, current) -> {
            if (current != demand || !hasReachedTarget(chunk, demand)) return current;
            detached.set(true);
            return null;
        });
        if (!detached.get()) return;
        completeReachedWaiters(demand, chunk);
        releaseDriven(demand);
    }

    private void failDemand(long chunkHash, Throwable throwable) {
        GenerationDemand demand = demands.remove(chunkHash);
        if (demand != null) {
            releaseDriven(demand);
            demand.terrainFuture.completeExceptionally(throwable);
            demand.completionFuture.completeExceptionally(throwable);
            demand.stateFutures.values().forEach(future -> future.completeExceptionally(throwable));
        }
        failDemandsDriving(chunkHash, throwable);
    }

    /**
     * Fails every forced demand that drives the failed chunk. Such a demand waits for that chunk to
     * reach a later stage, which it no longer will, so it would wait forever and keep the chunks it
     * drives loaded.
     */
    private void failDemandsDriving(long chunkHash, Throwable throwable) {
        final GenerationDemand[] owners;
        synchronized (drivenChunks) {
            final List<GenerationDemand> driving = drivenChunks.get(chunkHash);
            if (driving == null) return;
            owners = driving.toArray(new GenerationDemand[0]);
        }

        final int chunkX = Level.getHashX(chunkHash);
        final int chunkZ = Level.getHashZ(chunkHash);
        for (GenerationDemand demand : owners) {
            failDemand(demand, new IllegalStateException(
                    "Chunk (" + chunkX + ", " + chunkZ + ") needed by demanded chunk (" + demand.chunkX + ", "
                            + demand.chunkZ + ") failed to generate", throwable));
        }
    }

    private void failDemand(GenerationDemand demand, Throwable throwable) {
        if (!demands.remove(demand.chunkHash, demand)) return;

        releaseDriven(demand);
        demand.terrainFuture.completeExceptionally(throwable);
        demand.completionFuture.completeExceptionally(throwable);
        demand.stateFutures.values().forEach(future -> future.completeExceptionally(throwable));
    }

    private List<ViewSource> snapshotViewSources() {
        final List<ViewSource> sources = new ArrayList<>(level.getPlayers().size());
        for (Player player : level.getPlayers().values()) {
            if (!player.isConnected()) continue;

            final float yawRadians = (float) Math.toRadians(player.getYaw());
            final float pitchRadians = (float) Math.toRadians(player.getPitch());
            final float horizontal = (float) Math.cos(pitchRadians);
            final float directionX = -(float) Math.sin(yawRadians) * horizontal;
            final float directionYAbs = Math.abs((float) Math.sin(pitchRadians));
            final float directionZ = (float) Math.cos(yawRadians) * horizontal;
            sources.add(new ViewSource(player.getChunkX(), player.getChunkZ(), directionX, directionYAbs, directionZ));
        }

        return sources;
    }

    private List<ChunkBuildOrderPolicy.RegionSource> snapshotRegionSources() {
        final var manager = level.getServer().getTickingAreaManager();
        if (manager == null || !manager.hasAreas()) return List.of();

        final List<ChunkBuildOrderPolicy.RegionSource> sources = new ArrayList<>();
        for (TickingArea area : manager.getTickingAreas(level)) {
            if (area.getDimensionId() != level.getDimensionData().getDimensionId() || area.getChunks().isEmpty()) continue;

            final List<TickingArea.ChunkPos> bounds = area.minAndMaxChunkPos();
            final TickingArea.ChunkPos min = bounds.get(0);
            final TickingArea.ChunkPos max = bounds.get(1);

            sources.add(ChunkBuildOrderPolicy.createRegionSource(
                    area.getUuid(), min.x, min.z, max.x, max.z, area.isCircle(), area.isPreload()));
        }

        return sources;
    }

    private int calculatePriority(
            GenerationRequest request,
            List<ViewSource> viewSources,
            List<ChunkBuildOrderPolicy.RegionSource> regionSources) {
        if (viewSources.isEmpty() && regionSources.isEmpty()) return 0;

        int best = Integer.MAX_VALUE;

        for (ViewSource source : viewSources) {
            ChunkBuildOrderPolicy.Priority priority = ChunkBuildOrderPolicy.calculate(
                    request.chunkX,
                    request.chunkZ,
                    source.chunkX(),
                    source.chunkZ(),
                    source.directionX(),
                    source.directionYAbs(),
                    source.directionZ());
            best = Math.min(best, priority.score());
        }

        for (ChunkBuildOrderPolicy.RegionSource source : regionSources) {
            best = Math.min(best, ChunkBuildOrderPolicy.calculateRegion(request.chunkX, request.chunkZ, source));
        }

        return best;
    }

    private record ViewSource(
            int chunkX,
            int chunkZ,
            float directionX,
            float directionYAbs,
            float directionZ) {}

    private record Candidate(GenerationRequest request, Chunk chunk, ChunkGenerationTask task, int priority) {
        private static final Comparator<Candidate> COMPARATOR =
                Comparator.comparingInt(Candidate::priority);
    }

    private static int spatialHash(long chunkHash) {
        long hash = chunkHash;
        hash ^= hash >>> 33;
        hash *= 0xff51afd7ed558ccdL;
        hash ^= hash >>> 33;
        hash *= 0xc4ceb9fe1a85ec53L;
        hash ^= hash >>> 33;
        return Long.hashCode(hash);
    }

    private record SpatialKey(long chunkHash) {
        @Override
        public int hashCode() {
            return spatialHash(chunkHash);
        }
    }

    /**
     * Tracks one immutable stable-state scheduling request.
     */
    private static final class GenerationRequest {
        private final long chunkHash;
        private final int chunkX;
        private final int chunkZ;
        private final ChunkGenerationState state;
        private final long createdNanos = System.nanoTime();
        private volatile int deferrals;
        /** Protected by generationQueueLock. */
        private boolean queued;

        private GenerationRequest(
                long chunkHash,
                int chunkX,
                int chunkZ,
                ChunkGenerationState state) {
            this.chunkHash = chunkHash;
            this.chunkX = chunkX;
            this.chunkZ = chunkZ;
            this.state = state;
        }
    }

    /**
     * Tracks API completion demand independently from scheduler stage requests.
     */
    private static final class GenerationDemand {
        private final int chunkX;
        private final int chunkZ;
        private final long chunkHash;
        private final CompletableFuture<IChunk> terrainFuture = new CompletableFuture<>();
        private final CompletableFuture<IChunk> completionFuture = new CompletableFuture<>();
        private final ConcurrentHashMap<Integer, CompletableFuture<IChunk>> stateFutures = new ConcurrentHashMap<>();
        private final AtomicInteger targetNativeId;
        /** Prevents duplicate worker-to-level scheduler handoffs. */
        private final AtomicBoolean driveScheduled = new AtomicBoolean();
        /** The state each chunk this demand drives has to reach; guarded by {@code drivenChunks}. */
        private final Long2IntOpenHashMap driven = new Long2IntOpenHashMap();
        /** Whether the driven chunks were released; guarded by {@code drivenChunks}. */
        private boolean drivenReleased;

        private GenerationDemand(
                int chunkX,
                int chunkZ,
                long chunkHash,
                ChunkGenerationState targetState) {
            this.chunkX = chunkX;
            this.chunkZ = chunkZ;
            this.chunkHash = chunkHash;
            this.targetNativeId = new AtomicInteger(targetState.getNativeId());
            this.driven.defaultReturnValue(-1);
        }

        private CompletableFuture<IChunk> futureFor(ChunkGenerationState targetState) {
            if (targetState == ChunkGenerationState.COMPLETE) return completionFuture;
            return stateFutures.computeIfAbsent(targetState.getNativeId(), ignored -> new CompletableFuture<>());
        }

        private void upgradeTarget(ChunkGenerationState targetState) {
            targetNativeId.accumulateAndGet(targetState.getNativeId(), Math::max);
        }
    }
}
