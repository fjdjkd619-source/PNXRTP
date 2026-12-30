package org.powernukkitx.terra.crosschunk.runtime;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.LevelLifecycleHooks;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import org.powernukkitx.terra.crosschunk.identity.LoadedGenerationInputs;
import org.powernukkitx.terra.crosschunk.journal.PlacementJournal;
import org.powernukkitx.terra.crosschunk.journal.PlacementDigest;
import org.powernukkitx.terra.crosschunk.journal.PlacementProjection;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsOwnerClosure;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsGroupReceipt;
import java.util.Map;
import java.util.List;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.Collection;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Objects;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.TimeUnit;
import java.util.function.Supplier;

/** Per-world journal runtime shared by concurrent PNX chunk-population workers. */
public final class PnxGenerationJournalRuntime implements AutoCloseable {
    private static final System.Logger LOGGER = System.getLogger(PnxGenerationJournalRuntime.class.getName());
    private static final boolean TRACE_ANCHOR_REQUESTS = Boolean.getBoolean("pnx.terra.traceAnchorRequests");
    private static final int MAX_ANCHOR_TRACE_LINES = 512;
    private static final AtomicInteger ANCHOR_TRACE_LINES = new AtomicInteger();
    private final String worldKey;
    private final Level level;
    private final PlacementJournal journal;
    private final CrossChunkDependencyScheduler scheduler;
    private int activeProjections;
    private final ConcurrentHashMap<ChunkPos, ChunkFinalizationCoordinator.Prepared<?>> pendingFinalizations = new ConcurrentHashMap<>();
    private final ConcurrentHashMap<ChunkPos, CompletableFuture<Void>> activeTargetFinalizations = new ConcurrentHashMap<>();
    private final Set<ChunkPos> scheduledTargetPersistence = ConcurrentHashMap.newKeySet();
    private volatile State state = State.OPEN;
    private volatile boolean shutdownStarted;
    private int activePersistOperations;
    private final Set<ChunkPos> persistingTargets = new java.util.HashSet<>();
    private final Set<ChunkPos> preparedGroupTargets=new java.util.HashSet<>();
    private final Set<ChunkPos> preparedBoundaryTargets=new java.util.HashSet<>();
    private final Set<PreparedGroupClaim> preparedGroupClaims=new java.util.LinkedHashSet<>();
    private final Set<ChunkPos> fixtureGroupTargets=new java.util.HashSet<>();
    private volatile FixtureGroupPublication fixturePublication;
    @FunctionalInterface public interface FixtureGroupPublication {
        CompletableFuture<Void> offer(IChunk storageComplete);
        default void cancelForLevelClose(){}
    }
    /** Explicitly installed only by the marked isolated native fixture. No
     * production default, no implicit opt-in for general Terra content. */
    public synchronized void installFixtureGroupPublication(Collection<ChunkPos> owners,FixtureGroupPublication dispatcher)throws IOException{
        ensureOpen();Objects.requireNonNull(dispatcher);
        var exact=Set.copyOf(owners);
        if(!Boolean.getBoolean("pnxterra.privategroup.nativeHookTest")||fixturePublication!=null||exact.size()<2||exact.size()>InitialPhysicsOwnerClosure.MAX_OWNERS
                ||exact.stream().anyMatch(p->scheduledTargetPersistence.contains(p)||persistingTargets.contains(p)))
            throw new IOException("Fixture group readiness conflicts with existing persistence");
        fixtureGroupTargets.addAll(exact);fixturePublication=dispatcher;
    }
    /** Exact marked diagnostic envelope. Keep exterior callbacks private
     * until the mutation group settles, then let their ordinary persistence
     * run separately. No production authorization. */
    public synchronized void installFixtureBoundaryPublication(Collection<ChunkPos> owners,Collection<ChunkPos> boundary,
                                                                 FixtureGroupPublication dispatcher)throws IOException{
        ensureOpen();Objects.requireNonNull(dispatcher);
        var group=Set.copyOf(owners);var exterior=Set.copyOf(boundary);var expected=new TreeSet<ChunkPos>();
        if(group.size()<2||group.size()>InitialPhysicsOwnerClosure.MAX_OWNERS)throw new IOException("Fixture owner bound");
        for(var p:group)expected.addAll(List.of(new ChunkPos(Math.subtractExact(p.x(),1),p.z()),new ChunkPos(Math.addExact(p.x(),1),p.z()),
                new ChunkPos(p.x(),Math.subtractExact(p.z(),1)),new ChunkPos(p.x(),Math.addExact(p.z(),1))));
        expected.removeAll(group);
        if(!expected.equals(exterior))throw new IOException("Fixture exterior must be exact face frontier");
        expected.addAll(group);
        if(!Boolean.getBoolean("pnxterra.privategroup.nativeHookTest")||fixturePublication!=null
                ||expected.stream().anyMatch(p->scheduledTargetPersistence.contains(p)||persistingTargets.contains(p)))
            throw new IOException("Fixture boundary readiness conflicts with existing persistence");
        fixtureGroupTargets.addAll(expected);fixturePublication=dispatcher;
    }
    public synchronized void releaseFixtureBoundaryPublication(FixtureGroupPublication dispatcher,Collection<ChunkPos> exterior)throws IOException{
        ensureOpen();var boundary=Set.copyOf(exterior);
        if(dispatcher==null||fixturePublication!=dispatcher||boundary.isEmpty()||!fixtureGroupTargets.containsAll(boundary)
                ||fixtureGroupTargets.stream().anyMatch(p->persistingTargets.contains(p)||boundary.contains(p)!=pendingFinalizations.containsKey(p))
                ||boundary.stream().anyMatch(p->scheduledTargetPersistence.contains(p)||pendingFinalizations.get(p).alreadyApplied()))
            throw new IOException("Fixture terminal group or read-only frontier mismatch");
        fixtureGroupTargets.clear();fixturePublication=null;notifyAll();
    }
    /** Marked real-Terra readiness probe only. Registration is dynamic and
     * bounded; it never grants native checkpoint or publication authority. */
    public synchronized void installRealEnvelopeReadinessDiagnostic(FixtureGroupPublication dispatcher)throws IOException{
        ensureOpen();Objects.requireNonNull(dispatcher);
        if(!Boolean.getBoolean("pnxterra.testOnly.realEnvelopeReadiness")||fixturePublication!=null||!fixtureGroupTargets.isEmpty())
            throw new IOException("Real Terra diagnostic readiness conflicts with existing persistence");
        fixturePublication=dispatcher;
    }
    public synchronized void retainRealEnvelopeDiagnosticTarget(FixtureGroupPublication dispatcher,ChunkPos target)throws IOException{
        ensureOpen();if(!Boolean.getBoolean("pnxterra.testOnly.realEnvelopeReadiness")||fixturePublication!=dispatcher
                ||fixtureGroupTargets.size()>=64&&!fixtureGroupTargets.contains(target)||scheduledTargetPersistence.contains(target)||persistingTargets.contains(target))
            throw new IOException("Real Terra diagnostic target persistence conflict "+target);
        fixtureGroupTargets.add(target);
    }
    public FixtureGroupPublication fixtureGroupPublication(){return fixturePublication;}
    public synchronized void finishFixtureGroupPublication(FixtureGroupPublication dispatcher)throws IOException{
        ensureOpen();
        if(dispatcher==null||fixturePublication!=dispatcher||fixtureGroupTargets.stream().anyMatch(p->pendingFinalizations.containsKey(p)||persistingTargets.contains(p)))
            throw new IOException("Fixture group publication terminal ownership is incomplete");
        fixtureGroupTargets.clear();fixturePublication=null;notifyAll();
    }

    private boolean closeInProgress;
    private AutoCloseable levelCloseRegistration;

    private enum State { OPEN, CLOSING, CLOSED }
    private static final long CLOSE_TIMEOUT_NANOS = TimeUnit.SECONDS.toNanos(60);

    private PnxGenerationJournalRuntime(String worldKey, Level level, PlacementJournal journal) {
        this.worldKey=worldKey;this.level=level;this.journal=journal;
        this.scheduler=new CrossChunkDependencyScheduler(worldKey,journal,new CrossChunkDependencyScheduler.AnchorRequester() {
            @Override public boolean request(ChunkPos anchor) { return requestAnchor(anchor); }
            @Override public boolean isInFlight(ChunkPos anchor) {
                // Once server refill stops, queued demands cannot execute. Keep waiting
                // for every dispatched task, including asynchronous continuations.
                if (shutdownStarted && !level.getServer().isRunning()) {
                    var state = level.getChunkGenerationDiagnostic(anchor.x(), anchor.z()).chunkState();
                    return state != null && state.isActive();
                }
                return level.isChunkGenerating(anchor.x(), anchor.z());
            }
            @Override public boolean canObserveInFlight() { return true; }
            @Override public String describe(ChunkPos anchor) {
                var diagnostic = level.getChunkGenerationDiagnostic(anchor.x(), anchor.z());
                return diagnostic.toString();
            }
        });
    }

    public static PnxGenerationJournalRuntime open(Path directory,Level level,int dimensionId)throws IOException{
        return open(directory,level,dimensionId,null,false);
    }

    /** Explicit foundation for an independently prebound world. The caller must
     * provide revalidated evidence tied to the exact loaded pack object, and
     * prove fresh-world provenance before publishing the receipt. No caller
     * may use this method to stamp or automatically migrate an existing world. */
    public static PnxGenerationJournalRuntime openPolicyBound(Path directory,Level level,int dimensionId,
            LoadedGenerationInputs.Evidence evidence)throws IOException{
        return open(directory,level,dimensionId,Objects.requireNonNull(evidence,"verified generation inputs"),false);
    }

    /** Versioned new-world immutable base, exact receipt bound, ordinary live journal backend. */
    public static PnxGenerationJournalRuntime openNewWorldImmutableBound(Path directory,Level level,int dimensionId,LoadedGenerationInputs.Evidence evidence)throws IOException{
        return open(directory,level,dimensionId,Objects.requireNonNull(evidence,"verified generation inputs"),true);
    }
    private static PnxGenerationJournalRuntime open(Path directory,Level level,int dimensionId,
            LoadedGenerationInputs.Evidence evidence,boolean newWorldImmutable)throws IOException{
        Objects.requireNonNull(directory,"directory");Objects.requireNonNull(level,"level");
        String worldKey=level.getName()+"|"+level.getSeed()+"|dimension="+dimensionId;
        String worldHash=sha256(worldKey);
        Path wal=directory.resolve(worldHash+".pnxterra.wal");
        GenerationPolicyReceipt.Identity identity=evidence==null?null:new GenerationPolicyReceipt.Identity(worldHash,evidence.packSha256(),evidence.addonsSha256(),evidence.configSha256(),evidence.engineSemanticsSha256());
        PlacementJournal journal=identity==null?new PlacementJournal(wal):newWorldImmutable?PlacementJournal.openNewWorldImmutableBound(wal,identity):PlacementJournal.openPolicyBound(wal,identity);
        PnxGenerationJournalRuntime runtime;
        try{runtime=new PnxGenerationJournalRuntime(worldKey,level,journal);}
        catch(RuntimeException|Error failure){try{journal.close();}catch(IOException close){failure.addSuppressed(close);}throw failure;}
        try {
            PlacementJournal.JournalStats journalStats = runtime.journal.stats();
            LOGGER.log(System.Logger.Level.INFO,
                    "[PNX-Terra] Placement journal recovered world={0} walBytes={1} events={2} placements={3} "
                            + "startedAnchors={4} completedAnchors={5} appliedChunks={6} lastSequence={7} "
                            + "recoveryMillis={8} recoveredTailBytes={9}",
                    worldKey, journalStats.walBytes(), journalStats.eventCount(), journalStats.placementCount(),
                    journalStats.startedAnchorCount(), journalStats.completedAnchorCount(),
                    journalStats.appliedChunkCount(), journalStats.lastSequence(),
                    TimeUnit.NANOSECONDS.toMillis(journalStats.recoveryDurationNanos()),
                    journalStats.recoveredTailBytes());
            AutoCloseable registration = LevelLifecycleHooks.register(level, ignored -> runtime.close());
            synchronized (runtime) {
                if (runtime.state != State.OPEN) {
                    try { registration.close(); }
                    catch (Exception cleanupFailure) {
                        throw new IllegalStateException("Could not unregister a raced Level lifecycle hook", cleanupFailure);
                    }
                    throw new IllegalStateException("Level began closing while its persistence runtime was opening");
                }
                runtime.levelCloseRegistration = registration;
            }
            return runtime;
        } catch (IOException | RuntimeException registrationFailure) {
            try { runtime.close(); }
            catch (IOException cleanupFailure) { registrationFailure.addSuppressed(cleanupFailure); }
            throw new IOException("Cannot initialize the world persistence runtime", registrationFailure);
        }
    }

    /** Stops new cross-chunk work when the owning Level enters its close lifecycle. */
    public void beginShutdown() {
        synchronized (this) {
            if (shutdownStarted || state == State.CLOSED) return;
            shutdownStarted = true;
        }
        scheduler.beginClose();
    }

    /**
     * Report a late persistence failure, outside scheduler/runtime locks. Task failures already
     * reach Core through their futures; a post-COMPLETE acknowledgement needs this explicit bridge.
     */
    public void reportJournalFailure(Throwable failure) {
        scheduler.observeFailure(failure);
        var permanent = org.powernukkitx.level.generator.PermanentGenerationException.find(failure);
        if (permanent != null) level.haltChunkGeneration(permanent);
    }

    public String worldKey(){return worldKey;}
    public CrossChunkDependencyScheduler scheduler(){return scheduler;}
    public CompletableFuture<Void> registerTarget(ChunkPos target,int maxReachBlocks,boolean requestDependencies){
        ensureOpen();
        return scheduler.registerTarget(target,maxReachBlocks,maxReachBlocks,requestDependencies);
    }
    public CompletableFuture<Void> activateTarget(ChunkPos target){
        ensureOpen();
        return scheduler.activateTarget(target);
    }
    public CrossChunkDependencyScheduler.AnchorSession openAnchor(ChunkPos anchor){
        ensureOpen();
        return scheduler.openAnchor(anchor);
    }
    public PlacementJournal journal(){return journal;}
    /**
     * Owns one target operation from prepare through durable acknowledgement. Concurrent
     * callers share the same future; ownership is released only after the ack is durable.
     */
    public CompletableFuture<Void> startTargetFinalization(
            ChunkPos target, Supplier<CompletableFuture<Void>> starter) {
        Objects.requireNonNull(target, "target");
        Objects.requireNonNull(starter, "starter");
        CompletableFuture<Void> created;
        synchronized (this) {
            try { scheduler.ensureHealthy(); }
            catch (RuntimeException failure) { return CompletableFuture.failedFuture(failure); }
            if (state != State.OPEN || shutdownStarted) return CompletableFuture.failedFuture(
                    new IllegalStateException("Generation journal runtime is "
                            + (shutdownStarted ? "shutting down" : state)));
            CompletableFuture<Void> existing = activeTargetFinalizations.get(target);
            if (existing != null) return existing;
            created = new CompletableFuture<>();
            activeTargetFinalizations.put(target, created);
        }

        final CompletableFuture<Void> started;
        try {
            started = Objects.requireNonNull(starter.get(), "target finalization future");
        } catch (Throwable failure) {
            scheduler.observeFailure(failure);
            synchronized (this) {
                activeTargetFinalizations.remove(target, created);
                notifyAll();
            }
            created.completeExceptionally(failure);
            return created;
        }
        started.whenComplete((ignored, failure) -> {
            scheduler.observeFailure(failure);
            synchronized (PnxGenerationJournalRuntime.this) {
                if (failure != null && !pendingFinalizations.containsKey(target)) activeTargetFinalizations.remove(target, created);
                PnxGenerationJournalRuntime.this.notifyAll();
            }
            // Complete outside the runtime monitor: dependent callbacks are external code.
            if (failure == null) created.complete(null);
            else created.completeExceptionally(failure);
        });
        return created;
    }
    public synchronized <T extends ChunkFinalizationCoordinator.ChunkHandle> void putPendingFinalization(
            ChunkPos target, ChunkFinalizationCoordinator.Prepared<T> prepared) {
        Objects.requireNonNull(target, "target");
        Objects.requireNonNull(prepared, "prepared");
        if(!target.equals(prepared.target())||!worldKey.equals(prepared.worldKey()))throw new IllegalArgumentException("Foreign prepared target/world");
        if (state == State.CLOSED || (state == State.CLOSING && !activeTargetFinalizations.containsKey(target)))
            throw new IllegalStateException("Generation journal runtime is " + state);
        ChunkFinalizationCoordinator.Prepared<?> previous = pendingFinalizations.putIfAbsent(target, prepared);
        if (previous != null) {
            throw new IllegalStateException("A finalization is already pending for target " + target
                    + "; refusing to replace a prepared chunk handle");
        }
    }

    /** Claims the one post-generation persistence callback for a prepared target. */
    public synchronized boolean scheduleTargetPersistence(ChunkPos target) {
        Objects.requireNonNull(target, "target");
        return activeTargetFinalizations.containsKey(target)
                && pendingFinalizations.containsKey(target)
                && !preparedGroupTargets.contains(target) && !preparedBoundaryTargets.contains(target) && !fixtureGroupTargets.contains(target) && scheduledTargetPersistence.add(target);
    }

    /** Releases a post-generation persistence callback so a failed target can be retried. */
    public synchronized void clearScheduledTargetPersistence(ChunkPos target) {
        scheduledTargetPersistence.remove(Objects.requireNonNull(target, "target"));
        notifyAll();
    }
    /** Read a prepared target without relinquishing ownership before durable persistence succeeds. */
    @SuppressWarnings("unchecked")
    public synchronized <T extends ChunkFinalizationCoordinator.ChunkHandle> ChunkFinalizationCoordinator.Prepared<T> getPendingFinalization(ChunkPos target) {
        Objects.requireNonNull(target, "target");
        return (ChunkFinalizationCoordinator.Prepared<T>) pendingFinalizations.get(target);
    }

    /** Remove only the exact prepared handle after its durable acknowledgement has succeeded. */
    public synchronized boolean clearPendingFinalization(
            ChunkPos target, ChunkFinalizationCoordinator.Prepared<?> prepared) {
        Objects.requireNonNull(target, "target");
        Objects.requireNonNull(prepared, "prepared");
        if(preparedGroupTargets.contains(target)||preparedBoundaryTargets.contains(target))return false;
        boolean removed = pendingFinalizations.remove(target, prepared);
        if (removed) {
            // The prepared handle is published only after prepare has finished.
            activeTargetFinalizations.remove(target);
            scheduledTargetPersistence.remove(target);
            notifyAll();
        }
        return removed;
    }

    /** Discard a prepared projection only while the runtime is still accepting work. */
    public synchronized boolean discardStaleFinalization(
            ChunkPos target, ChunkFinalizationCoordinator.Prepared<?> prepared) {
        Objects.requireNonNull(target, "target");
        Objects.requireNonNull(prepared, "prepared");
        if (state != State.OPEN || persistingTargets.contains(target)) return false;
        boolean removed = pendingFinalizations.remove(target, prepared);
        if (removed) {
            activeTargetFinalizations.remove(target);
            scheduledTargetPersistence.remove(target);
            notifyAll();
        }
        return removed;
    }

    /** Reserve the synchronous save/ack phase so shutdown cannot close the WAL underneath it. */
    public synchronized void beginTargetPersistence(
            ChunkPos target, ChunkFinalizationCoordinator.Prepared<?> prepared) throws IOException {
        Objects.requireNonNull(target, "target");
        Objects.requireNonNull(prepared, "prepared");
        scheduler.ensureHealthy();
        if (state == State.CLOSED || !activeTargetFinalizations.containsKey(target)
                || pendingFinalizations.get(target) != prepared) {
            throw new IOException("Target finalization is no longer owned by this runtime: " + target);
        }
        if(fixtureGroupTargets.contains(target))throw new IOException("Fixture group target may not use individual persistence: "+target);
        if (!persistingTargets.add(target)) {
            throw new IOException("Target persistence is already active: " + target);
        }
        activePersistOperations++;
    }

    /** Called after a durable acknowledgement or a retryable persistence failure. */
    public synchronized void endTargetPersistence(ChunkPos target) {
        Objects.requireNonNull(target, "target");
        if(preparedGroupTargets.contains(target)||preparedBoundaryTargets.contains(target))throw new IllegalStateException("Target belongs to a prepared group claim");
        if (!persistingTargets.remove(target) || activePersistOperations <= 0) {
            throw new IllegalStateException("Target persistence operation underflow for " + target);
        }
        activePersistOperations--;
        notifyAll();
    }

    /** Bounded closure of actual immutable prepared journal winners. No chunk
     * loading, WAL I/O, native mutation, COMPLETE wait, or publication here. */
    public record PreparedClosure(List<ChunkPos> requested,InitialPhysicsOwnerClosure.Plan plan,
            Map<ChunkPos,ChunkFinalizationCoordinator.Prepared<?>> prepared){
        public PreparedClosure{requested=List.copyOf(requested);prepared=Map.copyOf(prepared);}
    }
    public synchronized PreparedClosure snapshotPreparedClosure(Collection<ChunkPos> requested){
        // Bound before copying arbitrary pending maps. Only the direct owner
        // fixed point (at most eight participants) may acquire a handle.
        List<ChunkPos> roots=List.copyOf(requested);
        if(roots.isEmpty()||roots.size()>InitialPhysicsOwnerClosure.MAX_OWNERS)
            throw new IllegalArgumentException("Bounded prepared closure request");
        Map<ChunkPos,ChunkFinalizationCoordinator.Prepared<?>> chosen=new TreeMap<>();
        Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> available=new TreeMap<>();
        for(int pass=0;pass<=InitialPhysicsOwnerClosure.MAX_OWNERS;pass++){
            var plan=InitialPhysicsOwnerClosure.plan(roots,available);
            if(plan.status()!=InitialPhysicsOwnerClosure.Status.MISSING_PROJECTION)
                return new PreparedClosure(roots,plan,chosen);
            boolean added=false;
            for(var owner:plan.missing()){
                var p=pendingFinalizations.get(owner);
                if(p==null||p.alreadyApplied())continue;
                if(chosen.putIfAbsent(owner,p)!=null)continue;
                available.put(owner,new InitialPhysicsOwnerClosure.Projection(owner,p.digest(),p.physicsIntents()));added=true;
            }
            if(!added)return new PreparedClosure(roots,plan,chosen);
        }
        throw new IllegalStateException("Prepared closure failed to reach bounded fixed point");
    }
    /** Exact prepared handles for both mutation owners and the external
     * read-only projection frontier. The frontier may not be omitted merely
     * because currently available owners have no outgoing roots. */
    public record PreparedBoundaryClosure(List<ChunkPos> requested,
            InitialPhysicsOwnerClosure.BoundaryPlan plan,
            Map<ChunkPos,ChunkFinalizationCoordinator.Prepared<?>> owners,
            Map<ChunkPos,ChunkFinalizationCoordinator.Prepared<?>> boundary){
        public PreparedBoundaryClosure{requested=List.copyOf(requested);owners=Map.copyOf(owners);boundary=Map.copyOf(boundary);}
    }
    public synchronized PreparedBoundaryClosure snapshotPreparedBoundaryClosure(Collection<ChunkPos> requested){
        List<ChunkPos> roots=List.copyOf(requested);
        if(roots.isEmpty()||roots.size()>InitialPhysicsOwnerClosure.MAX_OWNERS)
            throw new IllegalArgumentException("Bounded prepared boundary closure request");
        Map<ChunkPos,ChunkFinalizationCoordinator.Prepared<?>> chosen=new TreeMap<>();
        Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> available=new TreeMap<>();
        // At most eight owners and their four face neighbors. Keep each
        // acquired immutable projection once, never enumerate all pending.
        for(int pass=0;pass<=64;pass++){
            var plan=InitialPhysicsOwnerClosure.planWithInboundBoundary(roots,available);
            Set<ChunkPos> missing=new TreeSet<>(plan.direct().missing());missing.addAll(plan.missingBoundary());
            boolean added=false;
            if(plan.direct().status()==InitialPhysicsOwnerClosure.Status.MISSING_PROJECTION||plan.direct().hasCompleteDirectClosure())
                for(var pos:missing){
                    var prepared=pendingFinalizations.get(pos);
                    if(prepared==null||prepared.alreadyApplied()||chosen.containsKey(pos))continue;
                    if(chosen.size()>=64)throw new IllegalStateException("Prepared boundary projection limit exceeded");
                    chosen.put(pos,prepared);available.put(pos,new InitialPhysicsOwnerClosure.Projection(pos,prepared.digest(),prepared.physicsIntents()));added=true;
                }
            if(!added){
                Map<ChunkPos,ChunkFinalizationCoordinator.Prepared<?>> owners=new TreeMap<>(),boundary=new TreeMap<>();
                for(var pos:plan.direct().owners())if(chosen.containsKey(pos))owners.put(pos,chosen.get(pos));
                for(var pos:plan.examinedBoundarySha256().keySet())boundary.put(pos,chosen.get(pos));
                return new PreparedBoundaryClosure(roots,plan,owners,boundary);
            }
        }
        throw new IllegalStateException("Prepared boundary closure failed to reach bounded fixed point");
    }
    /** All-or-nothing reversible pre-dispatch ownership. A claim is NOT a
     * storage, native mutation, group ACK, or publication permit. The future
     * production caller must separately prove native effects and durable state. */
    public synchronized PreparedGroupClaim claimPreparedClosure(PreparedClosure expected)throws IOException{
        Objects.requireNonNull(expected);ensureOpen();
        var actual=snapshotPreparedClosure(expected.requested());
        if(!actual.equals(expected))throw new IOException("Prepared closure is stale");
        return reserveExactGroup(actual,null);
    }
    /** Exclusive reservation of both write owners and read-only frontier.
     * Even two disjoint owner groups cannot share a changing frontier. This
     * is deliberately fail-closed until a private readiness arbiter merges
     * or sequences their demands. No external frontier is persisted by claim. */
    public synchronized PreparedGroupClaim claimPreparedBoundaryClosure(PreparedBoundaryClosure expected)throws IOException{
        Objects.requireNonNull(expected);ensureOpen();
        var actual=snapshotPreparedBoundaryClosure(expected.requested());
        if(!actual.equals(expected)||!actual.plan().complete()
                ||!actual.boundary().keySet().equals(actual.plan().examinedBoundarySha256().keySet()))
            throw new IOException("Prepared boundary closure is incomplete or stale");
        // The native direct receipt encodes every mutation owner. The
        // geometric proof additionally records the original request/frontier.
        var ownerClosure=new PreparedClosure(actual.plan().direct().owners(),actual.plan().direct(),actual.owners());
        return reserveExactGroup(ownerClosure,actual);
    }
    private PreparedGroupClaim reserveExactGroup(PreparedClosure actual,PreparedBoundaryClosure frontier)throws IOException{
        if(!actual.plan.hasCompleteDirectClosure()||actual.plan.owners().size()<2
                ||actual.plan.activeRoots().isEmpty()||!actual.prepared.keySet().equals(Set.copyOf(actual.plan.owners())))
            throw new IOException("Prepared closure is incomplete, stale or not a group");
        Map<ChunkPos,ChunkFinalizationCoordinator.Prepared<?>> all=new TreeMap<>(actual.prepared);
        if(frontier!=null)for(var e:frontier.boundary().entrySet())if(all.put(e.getKey(),e.getValue())!=null)
            throw new IOException("Boundary overlaps mutation owner");
        for(var e:all.entrySet()){
            var target=e.getKey();var future=activeTargetFinalizations.get(target);
            if(future==null||!future.isDone()||future.isCompletedExceptionally()||future.isCancelled()||scheduledTargetPersistence.contains(target)
                    ||persistingTargets.contains(target)||pendingFinalizations.get(target)!=e.getValue()
                    ||!e.getValue().chunk().isGenerationComplete()||!e.getValue().chunk().isLoaded())
                throw new IOException("Prepared group or boundary unavailable "+target);
        }
        preparedGroupTargets.addAll(actual.plan.owners());persistingTargets.addAll(all.keySet());
        if(frontier!=null)preparedBoundaryTargets.addAll(frontier.boundary().keySet());
        activePersistOperations++;
        var claim=new PreparedGroupClaim(actual,frontier);preparedGroupClaims.add(claim);return claim;
    }
    @FunctionalInterface public interface VerifiedPendingShutdown {
        /** Verify exact independently committed PENDING hold and release only
         * transient generation task retains, never ACK or native hold. */
        void verifyAndHandoff()throws Exception;
    }
    public final class PreparedGroupClaim implements AutoCloseable{
        private final PreparedClosure closure;
        private final PreparedBoundaryClosure frontier;
        private boolean closed;
        private boolean nativeCheckpointStarted;
        private InitialPhysicsGroupReceipt nativeBound;
        private VerifiedPendingShutdown pendingShutdown;
        private boolean pendingShutdownRevoked;
        private PreparedGroupClaim(PreparedClosure closure,PreparedBoundaryClosure frontier){this.closure=closure;this.frontier=frontier;}
        public PreparedBoundaryClosure frontier(){return frontier;}
        public PreparedClosure closure(){return closure;}
        public boolean belongsTo(PnxGenerationJournalRuntime runtime){return PnxGenerationJournalRuntime.this==runtime;}
        private void requireExact(){
            synchronized(PnxGenerationJournalRuntime.this){
                if(closed||state==State.CLOSED||!preparedGroupClaims.contains(this))throw new IllegalStateException("Inactive prepared group claim");
                for(var e:closure.prepared.entrySet())if(!preparedGroupTargets.contains(e.getKey())
                        ||!persistingTargets.contains(e.getKey())||pendingFinalizations.get(e.getKey())!=e.getValue())
                    throw new IllegalStateException("Prepared group claim lost exact handle");
                if(frontier!=null)for(var e:frontier.boundary().entrySet())if(!preparedBoundaryTargets.contains(e.getKey())
                        ||!persistingTargets.contains(e.getKey())||pendingFinalizations.get(e.getKey())!=e.getValue())
                    throw new IllegalStateException("Prepared group claim lost exact read-only frontier handle");
            }
        }
        /** Verify full native receipt roots independently from the canonical
         * prepared WAL roots; revalidate each actual current WAL digest with
         * no runtime monitor held over journal I/O. Still no native write. */
        public InitialPhysicsGroupReceipt bindNativeReceipt(InitialPhysicsGroupReceipt nativePending)throws IOException{
            requireExact();synchronized(PnxGenerationJournalRuntime.this){ensureOpen();
                if(nativeCheckpointStarted)throw new IOException("Native group checkpoint already armed");
            }Objects.requireNonNull(nativePending);
            verifyPinnedBoundary();
            if(nativePending.phase()!=InitialPhysicsGroupReceipt.Phase.PENDING||!nativePending.hasFrozenTicks()||nativePending.hasWalProjections()
                    ||!nativePending.owners().equals(closure.plan.owners()))throw new IOException("Native group receipt mode/owners differ");
            Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> nativeInputs=new TreeMap<>();
            Map<ChunkPos,String> wal=new TreeMap<>();
            for(var m:nativePending.members()){
                var p=closure.prepared.get(m.target());
                var records=CrossChunkDependencyScheduler.journalRead(journal,()->journal.placementsFor(m.target()));
                var anchors=new java.util.TreeSet<ChunkPos>();anchors.add(m.target());
                for(var record:records){if(!worldKey.equals(record.key().worldKey()))throw new IOException("Foreign WAL placement world");anchors.add(record.key().anchor());}
                for(var anchor:anchors)if(!CrossChunkDependencyScheduler.journalRead(journal,()->journal.isAnchorCompleted(worldKey,anchor)))
                    throw new IOException("Incomplete WAL source anchor "+anchor);
                String digest=CrossChunkDependencyScheduler.journalOperation(journal,()->journal.placementDigestFor(m.target()));
                if(!digest.equals(PlacementDigest.compute(records,m.target()))||!digest.equals(p.digest())||CrossChunkDependencyScheduler.journalRead(journal,()->journal.isChunkApplied(worldKey,m.target(),digest)))
                    throw new IOException("Prepared WAL projection changed or already acknowledged "+m.target());
                wal.put(m.target(),digest);
                nativeInputs.put(m.target(),new InitialPhysicsOwnerClosure.Projection(m.target(),m.projectionSha256(),p.physicsIntents()));
            }
            nativePending.verifyInputs(worldKey,closure.requested,nativeInputs);
            // Do not return an already-stale binding if a previous owner
            // changed while later owners were being inspected. The eventual
            // durable group operation must still revalidate before commit.
            for(var e:wal.entrySet())if(!e.getValue().equals(CrossChunkDependencyScheduler.journalOperation(journal,()->journal.placementDigestFor(e.getKey())))
                    ||CrossChunkDependencyScheduler.journalRead(journal,()->journal.isChunkApplied(worldKey,e.getKey(),e.getValue())))
                throw new IOException("Prepared WAL projection changed during group binding "+e.getKey());
            verifyPinnedBoundary();
            requireExact();synchronized(PnxGenerationJournalRuntime.this){ensureOpen();
                if(nativeCheckpointStarted)throw new IOException("Native group checkpoint already armed");
            }
            return nativePending.bindWalProjections(wal);
        }
        /** Revalidate every frontier projection against actual WAL records and
         * owner lifecycle. No raw WAL operation while the runtime monitor is
         * held. Kept separately from durable owner receipt until a general
         * cold recovery protocol can bind the boundary, too. */
        public void verifyPinnedBoundary()throws IOException{
            requireExact();if(frontier==null)return;
            for(var e:frontier.boundary().entrySet()){
                var target=e.getKey();var prepared=e.getValue();
                if(!prepared.chunk().isGenerationComplete()||!prepared.chunk().isLoaded())throw new IOException("Boundary owner no longer ready "+target);
                var records=CrossChunkDependencyScheduler.journalRead(journal,()->journal.placementsFor(target));
                var anchors=new TreeSet<ChunkPos>();anchors.add(target);
                for(var record:records){if(!worldKey.equals(record.key().worldKey()))throw new IOException("Foreign boundary WAL placement");anchors.add(record.key().anchor());}
                for(var anchor:anchors)if(!CrossChunkDependencyScheduler.journalRead(journal,()->journal.isAnchorCompleted(worldKey,anchor)))
                    throw new IOException("Incomplete boundary WAL source "+anchor);
                var digest=CrossChunkDependencyScheduler.journalOperation(journal,()->journal.placementDigestFor(target));
                if(!prepared.digest().equals(digest)||!digest.equals(PlacementDigest.compute(records,target))
                        ||CrossChunkDependencyScheduler.journalRead(journal,()->journal.isChunkApplied(worldKey,target,digest)))
                    throw new IOException("Boundary WAL projection changed or already acknowledged "+target);
            }
            // Revalidate after the whole scan rather than accepting a prefix
            // that changed while subsequent members were read.
            for(var e:frontier.boundary().entrySet())if(!e.getValue().digest().equals(CrossChunkDependencyScheduler.journalOperation(journal,()->journal.placementDigestFor(e.getKey())))
                    ||CrossChunkDependencyScheduler.journalRead(journal,()->journal.isChunkApplied(worldKey,e.getKey(),e.getValue().digest())))
                throw new IOException("Boundary WAL changed during proof "+e.getKey());
            requireExact();
        }
        /** Actual independently revalidated WAL proof of the reserved owner
         * and read frontier. This is diagnostic only pending cold private
         * frontier lease support. Must remain under exact claim ownership. */
        public Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> boundaryWalInputs()throws IOException{
            requireExact();if(frontier==null)throw new IOException("No exact frontier");
            verifyPinnedBoundary();var all=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();
            Map<ChunkPos,ChunkFinalizationCoordinator.Prepared<?>> proof=new TreeMap<>(frontier.owners());proof.putAll(frontier.boundary());
            for(var e:proof.entrySet()){
                var p=e.getKey();var records=CrossChunkDependencyScheduler.journalRead(journal,()->journal.placementsFor(p));
                var anchors=new TreeSet<ChunkPos>();anchors.add(p);
                for(var record:records){if(!worldKey.equals(record.key().worldKey()))throw new IOException("Foreign boundary proof record");anchors.add(record.key().anchor());}
                for(var anchor:anchors)if(!CrossChunkDependencyScheduler.journalRead(journal,()->journal.isAnchorCompleted(worldKey,anchor)))throw new IOException("Incomplete boundary proof source "+anchor);
                String digest=CrossChunkDependencyScheduler.journalOperation(journal,()->journal.placementDigestFor(p));
                var roots=PlacementProjection.resolvePhysics(records,p);
                if(!digest.equals(e.getValue().digest())||!digest.equals(PlacementDigest.compute(records,p))||!roots.equals(e.getValue().physicsIntents())
                        ||CrossChunkDependencyScheduler.journalRead(journal,()->journal.isChunkApplied(worldKey,p,digest)))throw new IOException("Changed or acknowledged reserved proof "+p);
                all.put(p,new InitialPhysicsOwnerClosure.Projection(p,digest,roots));
            }
            for(var e:all.entrySet())if(!e.getValue().projectionSha256().equals(CrossChunkDependencyScheduler.journalOperation(journal,()->journal.placementDigestFor(e.getKey())))
                    ||CrossChunkDependencyScheduler.journalRead(journal,()->journal.isChunkApplied(worldKey,e.getKey(),e.getValue().projectionSha256())))throw new IOException("Proof changed during full envelope observation "+e.getKey());
            requireExact();return Map.copyOf(all);
        }
        public InitialPhysicsGroupReceipt bindNativeBoundaryReceipt(InitialPhysicsGroupReceipt unbound)throws IOException{
            if(frontier==null)throw new IOException("No actual prepared frontier");
            var ownerReceipt=bindNativeReceipt(unbound);
            return ownerReceipt.bindBoundaryProjections(frontier.requested(),boundaryWalInputs());
        }
        public void beginNativeBoundaryCheckpoint(InitialPhysicsGroupReceipt unbound,InitialPhysicsGroupReceipt bound)throws IOException{
            synchronized(PnxGenerationJournalRuntime.this){
                if(frontier==null||!Boolean.getBoolean("pnxterra.privategroup.nativeHookTest")||!Boolean.getBoolean("pnxterra.privategroup.boundaryReceiptOnlyTest")
                        ||fixturePublication==null||!fixtureGroupTargets.containsAll(frontier.owners().keySet())||!fixtureGroupTargets.containsAll(frontier.boundary().keySet()))
                    throw new IOException("V4 PENDING write is marked observation only; no production native lease");
            }
            if(!bindNativeBoundaryReceipt(unbound).equals(bound))throw new IOException("Native boundary checkpoint binding changed");
            synchronized(PnxGenerationJournalRuntime.this){
                requireExact();ensureOpen();if(nativeCheckpointStarted)throw new IOException("Native checkpoint already begun");
                for(var prepared:closure.prepared.values())if(!prepared.chunk().isGenerationComplete())throw new IOException("Group target is not storage COMPLETE");
                nativeBound=bound;nativeCheckpointStarted=true;
            }
        }
        /** Before the first native hold mutation, revalidate the exact bound
         * WAL receipt and irrevocably reserve ALL owner handles. A failed
         * native commit is not permission for ordinary individual fallback. */
        public void beginNativeCheckpoint(InitialPhysicsGroupReceipt unbound,InitialPhysicsGroupReceipt bound)throws IOException{
            if(frontier!=null)synchronized(PnxGenerationJournalRuntime.this){
                if(!Boolean.getBoolean("pnxterra.privategroup.nativeHookTest")||fixturePublication==null
                        ||!fixtureGroupTargets.containsAll(frontier.owners().keySet())||!fixtureGroupTargets.containsAll(frontier.boundary().keySet()))
                    throw new IOException("Frontier is not yet durably bound for production native recovery");
            }
            if(!bindNativeReceipt(unbound).equals(bound))throw new IOException("Native checkpoint binding changed");
            synchronized(PnxGenerationJournalRuntime.this){
                requireExact();ensureOpen();
                if(nativeCheckpointStarted)throw new IOException("Native checkpoint already begun");
                for(var prepared:closure.prepared.values())if(!prepared.chunk().isGenerationComplete())
                    throw new IOException("Group target is not storage COMPLETE");
                nativeBound=bound;nativeCheckpointStarted=true;
            }
        }
        public boolean nativeCheckpointStarted(){
            synchronized(PnxGenerationJournalRuntime.this){return nativeCheckpointStarted;}
        }
        /** Install a one-time independently verified PENDING close handoff.
         * The native caller must register only AFTER checked durable native
         * readback. A later effects protocol must withdraw it before dispatch. */
        public void registerDurablePendingShutdown(VerifiedPendingShutdown handoff)throws IOException{
            synchronized(PnxGenerationJournalRuntime.this){
                requireExact();ensureOpen();
                if(!nativeCheckpointStarted||pendingShutdown!=null||pendingShutdownRevoked)throw new IOException("Pending shutdown handoff is not a new held checkpoint");
                pendingShutdown=Objects.requireNonNull(handoff);
            }
        }
        public void revokePendingShutdownBeforeEffects(){
            synchronized(PnxGenerationJournalRuntime.this){
                requireExact();ensureOpen();
                if(!nativeCheckpointStarted||pendingShutdown==null)throw new IllegalStateException("No verified pending shutdown handoff");
                pendingShutdown=null;pendingShutdownRevoked=true;
            }
        }
        /** Marked V2 same-live fixture: exact native RUNNING has been
         * committed and read back. No legacy PENDING shutdown handoff may
         * be manufactured for this irreversible native envelope. */
        public void enterNativeEnvelopeEffectOwnership(
                org.powernukkitx.terra.crosschunk.physics.InitialPhysicsNativeFrontierReceipt receipt,
                org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt phase)throws IOException{
            synchronized(PnxGenerationJournalRuntime.this){
                requireExact();ensureOpen();
                if(!Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeWarmTest")||!nativeCheckpointStarted||frontier==null
                        ||nativeBound==null||!nativeBound.equals(receipt.owners())||pendingShutdown!=null||pendingShutdownRevoked
                        ||phase.phase()!=org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.Phase.RUNNING||!phase.groupIdentity().equals(receipt.identity()))
                    throw new IOException("Foreign same-live native envelope RUNNING");
                pendingShutdownRevoked=true;
            }
        }
        /** Exact envelope ACK and released native proof have already been
         * independently verified. Release ALL prepared effect and exterior
         * handles; no exterior individual persistence or second ACK. */
        public void completeNativeEnvelopeCheckpoint(
                org.powernukkitx.terra.crosschunk.physics.InitialPhysicsNativeFrontierReceipt receipt,
                org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt settled)throws IOException{
            synchronized(PnxGenerationJournalRuntime.this){
                requireExact();ensureOpen();
                if(!Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeWarmTest")||!nativeCheckpointStarted||!pendingShutdownRevoked||pendingShutdown!=null
                        ||frontier==null||nativeBound==null||!nativeBound.equals(receipt.owners())
                        ||settled.phase()!=org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt.Phase.SETTLED||!settled.groupIdentity().equals(receipt.identity()))
                    throw new IOException("Foreign native envelope terminal phase");
            }
            var all=new TreeMap<ChunkPos,org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator.Prepared<?>>();
            all.putAll(closure.prepared());all.putAll(frontier.boundary());
            for(var e:all.entrySet()){
                String digest=CrossChunkDependencyScheduler.journalOperation(journal,()->journal.placementDigestFor(e.getKey()));
                if(!e.getValue().digest().equals(digest)||!CrossChunkDependencyScheduler.journalRead(journal,()->journal.isChunkApplied(worldKey,e.getKey(),digest)))
                    throw new IOException("Native envelope terminal ACK not current "+e.getKey());
            }
            synchronized(PnxGenerationJournalRuntime.this){
                requireExact();ensureOpen();
                for(var e:all.entrySet()){
                    pendingFinalizations.remove(e.getKey(),e.getValue());activeTargetFinalizations.remove(e.getKey());scheduledTargetPersistence.remove(e.getKey());
                }
                finishClaim();
            }
        }
        /** The warm native bridge invokes this only after exact raw native
         * final/hold-release readback. Independently validate the current
         * actual WAL and terminal receipt before releasing any prepared owner. */
        public void completeNativeCheckpoint(InitialPhysicsGroupReceipt settled)throws IOException{
            InitialPhysicsGroupReceipt bound;
            synchronized(PnxGenerationJournalRuntime.this){
                requireExact();ensureOpen();
                if(!nativeCheckpointStarted||!pendingShutdownRevoked||pendingShutdown!=null||nativeBound==null)
                    throw new IOException("Native group has not entered irreversible effect ownership");
                bound=nativeBound;
                if(settled.phase()!=InitialPhysicsGroupReceipt.Phase.SETTLED
                        ||!bound.beginNativeEffects().settleWithNativeEffects(settled.effectsSha256()).equals(settled))
                    throw new IOException("Foreign native terminal receipt");
            }
            Map<ChunkPos,String> digests=new TreeMap<>();
            for(var e:closure.prepared.entrySet()){
                String digest=CrossChunkDependencyScheduler.journalOperation(journal,()->journal.placementDigestFor(e.getKey()));
                if(!e.getValue().digest().equals(digest)||!CrossChunkDependencyScheduler.journalRead(journal,()->journal.isChunkApplied(worldKey,e.getKey(),digest)))
                    throw new IOException("Native terminal WAL ACK not current "+e.getKey());
                digests.put(e.getKey(),digest);
            }
            settled.verifyWalProjections(digests);
            verifyPinnedBoundary();
            synchronized(PnxGenerationJournalRuntime.this){
                requireExact();ensureOpen();
                for(var e:closure.prepared.entrySet()){
                    pendingFinalizations.remove(e.getKey(),e.getValue());activeTargetFinalizations.remove(e.getKey());scheduledTargetPersistence.remove(e.getKey());
                }
                finishClaim();
            }
        }
        private boolean hasPendingShutdown(){return nativeCheckpointStarted&&pendingShutdown!=null&&!closed;}
        private void handoffDuringLevelClose()throws IOException {
            VerifiedPendingShutdown handoff;
            synchronized(PnxGenerationJournalRuntime.this){
                requireExact();
                if(state!=State.CLOSING||!level.isClosing()||!hasPendingShutdown())throw new IOException("No safe durable PENDING close handoff");
                handoff=pendingShutdown;
            }
            // Native and WAL readback, not under runtime/scheduler monitor.
            try{verifyPinnedBoundary();handoff.verifyAndHandoff();}catch(Exception failure){throw new IOException("Durable PENDING shutdown proof failed; no individual fallback",failure);}
            synchronized(PnxGenerationJournalRuntime.this){
                requireExact();
                if(state!=State.CLOSING||pendingShutdown!=handoff)throw new IOException("Pending handoff changed during close");
                for(var e:closure.prepared.entrySet()){
                    pendingFinalizations.remove(e.getKey(),e.getValue());activeTargetFinalizations.remove(e.getKey());
                    scheduledTargetPersistence.remove(e.getKey());
                }
                finishClaim();
                LOGGER.log(System.Logger.Level.INFO,"[PNX-Terra] Verified durable PENDING group handed off for cold recovery, owners="+closure.plan.owners().size());
            }
        }
        private void finishClaim(){
            preparedGroupTargets.removeAll(closure.plan.owners());persistingTargets.removeAll(closure.plan.owners());
            if(frontier!=null){preparedBoundaryTargets.removeAll(frontier.boundary().keySet());persistingTargets.removeAll(frontier.boundary().keySet());}
            if(!preparedGroupClaims.remove(this)||activePersistOperations<=0)throw new IllegalStateException("Prepared group operation underflow");
            activePersistOperations--;pendingShutdown=null;closed=true;PnxGenerationJournalRuntime.this.notifyAll();
        }
        /** Release only the reversible pre-dispatch reservation. A native
         * operation may have created durable holds even if its call failed. */
        @Override public void close(){synchronized(PnxGenerationJournalRuntime.this){
            if(closed)return;requireExact();
            if(nativeCheckpointStarted)throw new IllegalStateException("Native checkpoint ownership requires independently verified resolution");
            finishClaim();
        }}
    }

    /** Compatibility accessor; retrieval is deliberately non-destructive until durable acknowledgement. */
    @Deprecated
    @SuppressWarnings("unchecked")
    public synchronized <T extends ChunkFinalizationCoordinator.ChunkHandle> ChunkFinalizationCoordinator.Prepared<T> takePendingFinalization(ChunkPos target) {
        return (ChunkFinalizationCoordinator.Prepared<T>) pendingFinalizations.get(target);
    }

    /** Count only executing projections. A task still in the pool must pass this gate on entry. */
    public void projectWhileOpen(Runnable projection) {
        synchronized (this) {
            ensureOpen();
            activeProjections++;
        }
        try {
            projection.run();
        } catch (RuntimeException failure) {
            scheduler.observeFailure(failure);
            throw failure;
        } finally {
            synchronized (this) {
                activeProjections--;
                notifyAll();
            }
        }
    }

    /** Non-blocking, queue-aware source-anchor request. False means PNX's generation queue was full. */
    private boolean requestAnchor(ChunkPos anchor){
        ensureOpen();
        if(scheduler.isAnchorComplete(anchor)){
            traceAnchorRequest(anchor, "journal-complete");
            return true;
        }
        // A retained terrain neighbour is not a population request. requestToState coalesces
        // with existing owners and atomically raises a lower ceiling, never downgrading a view.
        IChunk loaded=level.getChunkIfLoaded(anchor.x(),anchor.z());
        if(loaded!=null&&loaded.getChunkState().canSend()){
            if (readAnchorStarted(anchor) && !scheduler.isAnchorComplete(anchor)) {
                // Crash recovery: this exact anchor had entered Terra population but never committed
                // its completion marker. Re-run only the population tail from GENERATED.
                loaded.setChunkState(org.powernukkitx.level.format.ChunkState.GENERATED);
                loaded.setChanged();
            } else {
                throw new IllegalStateException("Existing finished chunk has no Terra anchor WAL marker: "+anchor+
                        ". Refusing to treat an unjournaled chunk as a complete dependency.");
            }
        }
        // The standalone Core models generation as stable state transitions. TerraGenerator
        // exposes NEEDS_POPULATION as the boundary immediately after terra_populate, so source
        // anchors stop before cross-chunk target finalization and do not recursively activate it.
        traceAnchorRequest(anchor, "submitted-to-needs-population");
        level.requestChunkGenerationToState(anchor.x(), anchor.z(), ChunkGenerationState.NEEDS_POPULATION)
                .whenComplete((chunk, failure) -> {
                    if (failure != null) {
                        scheduler.observeFailure(failure);
                        traceAnchorRequest(anchor, "request-failed-" + failure.getClass().getSimpleName());
                    } else {
                        traceAnchorRequest(anchor, "pnx-state-reached-" + chunk.getGenerationState());
                    }
                });
        return true;
    }

    private boolean readAnchorStarted(ChunkPos anchor) {
        try {
            return CrossChunkDependencyScheduler.journalRead(journal, () -> journal.isAnchorStarted(worldKey, anchor));
        } catch (RuntimeException failure) {
            scheduler.observeFailure(failure);
            throw failure;
        }
    }

    private static void traceAnchorRequest(ChunkPos anchor, String outcome) {
        if (!TRACE_ANCHOR_REQUESTS) return;
        int line = ANCHOR_TRACE_LINES.incrementAndGet();
        if (line <= MAX_ANCHOR_TRACE_LINES) {
            LOGGER.log(System.Logger.Level.INFO, "[PNX-Terra] Anchor request trace #{0} anchor={1} outcome={2}",
                    line, anchor, outcome);
        } else if (line == MAX_ANCHOR_TRACE_LINES + 1) {
            LOGGER.log(System.Logger.Level.INFO, "[PNX-Terra] Anchor request trace capped at {0} lines",
                    MAX_ANCHOR_TRACE_LINES);
        }
    }

    private void ensureOpen() {
        scheduler.ensureHealthy();
        if (state != State.OPEN || shutdownStarted) {
            throw new IllegalStateException("Generation journal runtime is "
                    + (shutdownStarted ? "shutting down" : state));
        }
    }

    private static String sha256(String value){
        try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));}
        catch(NoSuchAlgorithmException impossible){throw new IllegalStateException("SHA-256 unavailable",impossible);}
    }

    @Override public void close() throws IOException {
        synchronized (this) {
            if (state == State.CLOSED) return;
            while (closeInProgress) {
                try { wait(1000L); }
                catch (InterruptedException interrupted) {
                    Thread.currentThread().interrupt();
                    throw new IOException("Interrupted waiting for concurrent runtime close", interrupted);
                }
                if (state == State.CLOSED) return;
            }
            closeInProgress = true;
            state = State.CLOSING;
        }

        boolean closedSuccessfully = false;
        try {
            // Reject new sessions/tickets and fail barriers that cannot finish during shutdown.
            // Existing target persist operations remain allowed to drain. Prepared targets are
            // synchronously saved and acknowledged here because their normal generation task may
            // have been cancelled after prepare completed but before the persist stage ran.
            beginShutdown();
            var closingFixture=fixturePublication;
            if(closingFixture!=null&&level.isClosing())closingFixture.cancelForLevelClose();

            long deadline = System.nanoTime() + CLOSE_TIMEOUT_NANOS;
            boolean waitReported = false;
            while (true) {
                boolean queued = PnxLevelExecutor.drainClosingBatch(level, deadline);
                PreparedGroupClaim durablePending=null;
                synchronized(this){
                    if(level.isClosing()&&System.nanoTime()-deadline<0)
                        durablePending=preparedGroupClaims.stream().filter(PreparedGroupClaim::hasPendingShutdown).findFirst().orElse(null);
                }
                if(durablePending!=null)durablePending.handoffDuringLevelClose();
                ChunkPos target = null;
                ChunkFinalizationCoordinator.Prepared<?> prepared = null;
                boolean fixtureWaiting=false;
                synchronized (this) {
                    for (var entry : pendingFinalizations.entrySet()) {
                        if (persistingTargets.contains(entry.getKey())) continue;
                        if(fixtureGroupTargets.contains(entry.getKey())&&!level.isClosing())continue;
                        target = entry.getKey();
                        prepared = entry.getValue();fixtureWaiting=fixtureGroupTargets.contains(target);
                        break;
                    }
                }
                if (prepared != null && System.nanoTime() - deadline < 0) {
                    if(fixtureWaiting){
                        // No native claim exists for this waiting owner; keep WAL
                        // for cold retry, do not manufacture individual durability.
                        deferPreparedTargetDuringClose(target,prepared,"fixture group closed before native claim; WAL replay required");
                    } else if (scheduler.hasJournalFailure()) {
                        deferPreparedTargetDuringClose(target, prepared, "journal failed; WAL replay required");
                    } else if (prepared.alreadyApplied()) {
                        deferPreparedTargetDuringClose(target, prepared, "already durably acknowledged");
                    } else if (!prepared.chunk().isGenerationComplete()) {
                        deferPreparedTargetDuringClose(target, prepared,
                                "chunk generation is incomplete; WAL replay will retry it");
                    } else {
                        persistPreparedTargetDuringClose(target, prepared);
                    }
                }

                synchronized (this) {
                    if (!queued && activeTargetFinalizations.isEmpty() && activePersistOperations == 0 && activeProjections == 0
                            && pendingFinalizations.isEmpty()) break;
                    long remaining = deadline - System.nanoTime();
                    if (remaining <= 0) {
                        throw new IOException("Timed out draining target finalizations before WAL close: "
                                + closeDiagnostic(queued));
                    }
                    if (prepared != null || queued) continue;
                    if (!waitReported) {
                        waitReported = true;
                        LOGGER.log(System.Logger.Level.INFO, "[PNX-Terra] Shutdown waiting: " + closeDiagnostic(false));
                    }
                    long millis = Math.max(1L, TimeUnit.NANOSECONDS.toMillis(remaining));
                    try { wait(Math.min(millis, 100L)); }
                    catch (InterruptedException interrupted) {
                        Thread.currentThread().interrupt();
                        throw new IOException("Interrupted while draining target finalizations", interrupted);
                    }
                }
            }

            try {
                scheduler.close();
            } catch (RuntimeException failure) {
                throw new IOException("Dependency scheduler did not drain; WAL left open", failure);
            }
            journal.close();
            PnxLevelExecutor.release(level);
            AutoCloseable registration = levelCloseRegistration;
            levelCloseRegistration = null;
            if (registration != null) {
                try { registration.close(); }
                catch (Exception failure) {
                    throw new IOException("Could not unregister Level lifecycle hook", failure);
                }
            }
            synchronized (this) {
                pendingFinalizations.clear();
                activeTargetFinalizations.clear();
                scheduledTargetPersistence.clear();
                fixtureGroupTargets.clear();fixturePublication=null;
                state = State.CLOSED;
                closedSuccessfully = true;
                notifyAll();
            }
        } finally {
            synchronized (this) {
                closeInProgress = false;
                notifyAll();
                if (!closedSuccessfully && state == State.CLOSED) state = State.CLOSING;
            }
        }
    }

    /** Called under the runtime monitor. No I/O, chunk lookup or scheduler lock. */
    private String closeDiagnostic(boolean queued) {
        var samples = activeTargetFinalizations.entrySet().stream()
                .filter(entry -> !pendingFinalizations.containsKey(entry.getKey())).limit(4)
                .map(entry -> entry.getKey() + "/done=" + entry.getValue().isDone()).toList();
        return "activeTargets=" + activeTargetFinalizations.size() + ", pendingTargets=" + pendingFinalizations.size()
                + ", activePersistOperations=" + activePersistOperations + ", projections=" + activeProjections + ", levelWork=" + queued
                + ", unprepared=" + samples;
    }

    private boolean deferPreparedTargetDuringClose(
            ChunkPos target, ChunkFinalizationCoordinator.Prepared<?> prepared, String reason) throws IOException {
        synchronized (this) {
            if (pendingFinalizations.get(target) != prepared) return false;
            if (!activeTargetFinalizations.containsKey(target))
                throw new IOException("Prepared target lost lifecycle ownership during shutdown: " + target);
            if (persistingTargets.contains(target)) return false;
            pendingFinalizations.remove(target, prepared);
            activeTargetFinalizations.remove(target);
            scheduledTargetPersistence.remove(target);
            notifyAll();
        }
        LOGGER.log(System.Logger.Level.INFO,
                "[PNX-Terra] Prepared target deferred at shutdown chunk={0} reason={1}", target, reason);
        return true;
    }

    @SuppressWarnings("unchecked")
    private boolean persistPreparedTargetDuringClose(
            ChunkPos target, ChunkFinalizationCoordinator.Prepared<?> prepared) throws IOException {
        synchronized (this) {
            if (pendingFinalizations.get(target) != prepared) return false;
            if (!activeTargetFinalizations.containsKey(target))
                throw new IOException("Prepared target lost lifecycle ownership during shutdown: " + target);
            if (!persistingTargets.add(target)) return false;
            activePersistOperations++;
        }
        ChunkFinalizationCoordinator.Prepared<ChunkFinalizationCoordinator.ChunkHandle> typed =
                (ChunkFinalizationCoordinator.Prepared<ChunkFinalizationCoordinator.ChunkHandle>) prepared;
        ChunkFinalizationCoordinator<ChunkFinalizationCoordinator.ChunkHandle> coordinator =
                new ChunkFinalizationCoordinator<>(worldKey, journal, Runnable::run);
        try {
            coordinator.persist(typed, typed::chunk);
            if (!clearPendingFinalization(target, prepared)) {
                throw new IOException("Prepared target was not retained during shutdown persistence: " + target);
            }
            LOGGER.log(System.Logger.Level.INFO,
                    "[PNX-Terra] Prepared target durably persisted during shutdown chunk={0}", target);
            return true;
        } finally {
            endTargetPersistence(target);
        }
    }
}
