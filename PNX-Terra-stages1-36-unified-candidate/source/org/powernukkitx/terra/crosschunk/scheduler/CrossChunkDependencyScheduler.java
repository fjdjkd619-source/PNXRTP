package org.powernukkitx.terra.crosschunk.scheduler;

import org.powernukkitx.terra.crosschunk.journal.*;

import java.io.IOException;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.ScheduledThreadPoolExecutor;
import java.util.concurrent.ThreadFactory;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.Condition;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Durable anchor-population barrier. A target waits for every anchor whose possible feature
 * footprint can overlap it. No method loads or generates a chunk.
 */
public final class CrossChunkDependencyScheduler implements AutoCloseable {
    private static final System.Logger LOGGER = System.getLogger(CrossChunkDependencyScheduler.class.getName());
    private static final boolean TRACE_IN_FLIGHT_ANCHORS = Boolean.getBoolean("pnx.terra.traceGenerationDemand");
    private static final int MAX_IN_FLIGHT_DIAGNOSTIC_LOGS = 512;
    private static final java.util.concurrent.atomic.AtomicInteger IN_FLIGHT_DIAGNOSTIC_LOGS =
            new java.util.concurrent.atomic.AtomicInteger();
    private static final int MAX_REACH_BLOCKS = 4096;
    // Bound per-target memory and dependency fan-out before constructing the anchor set.
    // The 256-block runtime fallback requires 1,089 anchors and remains supported.
    private static final int MAX_EXPECTED_ANCHORS = 8192;
    private final String worldKey;
    private final PlacementJournal journal;
    private final AnchorRequester requester;
    private final ReentrantLock lock = new ReentrantLock();
    private final Condition quiescent = lock.newCondition();
    private final ScheduledThreadPoolExecutor retryExecutor;
    private final Set<ScheduledFuture<?>> scheduledRetries = new HashSet<>();
    private int activeTickets;
    private int activeRequesterCalls;
    private volatile boolean closed;
    private volatile JournalFailureException journalFailure;
    private static final long CLOSE_TIMEOUT_NANOS = TimeUnit.SECONDS.toNanos(45);
    private final Map<ChunkPos, AnchorSession> sessions = new HashMap<>();
    private final Map<ChunkPos, TargetBarrier> targets = new HashMap<>();
    /** Reverse index: a completed source anchor refreshes only barriers that depend on it. */
    private final Map<ChunkPos, Set<TargetBarrier>> barriersByAnchor = new HashMap<>();
    /** Shared across target barriers so overlapping envelopes submit each source anchor once. */
    private final Set<ChunkPos> requestedAnchors = new HashSet<>();
    /** Reserved while the requester call itself is executing; prevents cross-barrier retry races. */
    private final Map<ChunkPos, Object> submittingAnchors = new HashMap<>();

    public CrossChunkDependencyScheduler(String worldKey, PlacementJournal journal) {
        this(worldKey, journal, anchor -> true);
    }

    public CrossChunkDependencyScheduler(String worldKey, PlacementJournal journal, AnchorRequester requester) {
        if (worldKey == null || worldKey.isBlank()) throw new IllegalArgumentException("worldKey is blank");
        this.worldKey=worldKey; this.journal=Objects.requireNonNull(journal,"journal");
        this.requester=Objects.requireNonNull(requester,"requester");
        ThreadFactory factory = task -> {
            Thread thread = new Thread(task, "PNX-Terra-dependency-retry");
            thread.setDaemon(true);
            return thread;
        };
        this.retryExecutor = new ScheduledThreadPoolExecutor(1, factory);
        this.retryExecutor.setRemoveOnCancelPolicy(true);
    }

    /**
     * Register a target's complete conservative source-anchor set. Reach is the maximum horizontal
     * displacement in blocks from any origin point inside an anchor chunk to a write. The default
     * overload requests missing anchors; dependency-prefetch chunks can register without recursion.
     */
    public CompletableFuture<Void> registerTarget(ChunkPos target, int maxReachX, int maxReachZ) {
        return registerTarget(target,maxReachX,maxReachZ,true);
    }

    public CompletableFuture<Void> registerTarget(ChunkPos target, int maxReachX, int maxReachZ, boolean requestDependencies) {
        Objects.requireNonNull(target,"target");
        ensureOpen();
        if(maxReachX<0||maxReachZ<0)throw new IllegalArgumentException("reach cannot be negative");
        if(maxReachX>MAX_REACH_BLOCKS||maxReachZ>MAX_REACH_BLOCKS)throw new IllegalArgumentException("reach exceeds safety limit");
        AnchorEnvelope expected=anchorEnvelope(target,maxReachX,maxReachZ);
        if(LOGGER.isLoggable(System.Logger.Level.DEBUG))
            LOGGER.log(System.Logger.Level.DEBUG, String.format("[PNX-Terra] Cross-chunk barrier registered target=%s expectedAnchors=%d reachX=%d reachZ=%d requestDependencies=%s",
                    target, expected.size, maxReachX, maxReachZ, requestDependencies));
        List<ChunkPos> toRequest=new ArrayList<>();
        Object submission = new Object();
        TargetBarrier barrier;
        boolean created=false;
        lock.lock();try{
            ensureOpen();
            barrier=targets.get(target);
            if(barrier!=null&&!barrier.envelope.equals(expected))throw new IllegalStateException("Target registered with different reach envelope");
            if(barrier==null){
                barrier=new TargetBarrier(target,expected,maxReachX,maxReachZ);
                created=true;
                targets.put(target,barrier);
                for (ChunkPos anchor : expected) {
                    barriersByAnchor.computeIfAbsent(anchor, ignored -> new HashSet<>()).add(barrier);
                }
            }
        }finally{lock.unlock();}

        // Recovery is needed once per barrier. Re-registration is common between the cross-chunk
        // apply and populate stages; rereading every WAL anchor here would repeat O(fan-out) index
        // lookups despite the same barrier already receiving live completion notifications.
        if(created)refreshCompletedAnchors(barrier);
        lock.lock();try{
            ensureOpen();
            if(targets.get(target)!=barrier)
                throw new IllegalStateException("Target barrier changed while registration was in progress");
            if(requestDependencies){
                for (int i = barrier.completedAnchors.nextClearBit(0); i < barrier.envelope.size;
                     i = barrier.completedAnchors.nextClearBit(i + 1)) {
                    ChunkPos anchor = barrier.envelope.at(i);
                    // A source anchor already being populated in this runtime will publish its own
                    // completion marker. Re-requesting it can recursively queue/reset its stage.
                    if(!sessions.containsKey(anchor)
                            &&requestedAnchors.add(anchor)) {
                        submittingAnchors.put(anchor, submission);
                        toRequest.add(anchor);
                    }
                }
            }
            refresh(barrier);
            activeRequesterCalls += toRequest.size();
        }finally{lock.unlock();}
        for(int requestIndex=0;requestIndex<toRequest.size();requestIndex++){
            ChunkPos anchor=toRequest.get(requestIndex);
            try {
                ensureOpen();
                boolean accepted = requester.request(anchor);
                lock.lock();
                try {
                    finishSubmission(anchor, submission, accepted);
                } finally { lock.unlock(); }
            } catch(RuntimeException failure){
                lock.lock();
                try {
                    for (int pending=requestIndex;pending<toRequest.size();pending++) {
                        ChunkPos unsent=toRequest.get(pending);
                        finishSubmission(unsent, submission, false);
                    }
                } finally { lock.unlock(); }
                requesterCallsFinished(toRequest.size() - requestIndex);
                barrier.ready.completeExceptionally(failure);
                break;
            }
            requesterCallsFinished(1);
        }
        if (requestDependencies && !barrier.ready.isDone()) scheduleRetry(barrier);
        return barrier.ready;
    }

    /** Activate a previously dependency-prefetched target when it becomes a player-demanded chunk. */
    public CompletableFuture<Void> activateTarget(ChunkPos target){
        TargetBarrier barrier;
        lock.lock();try{ensureOpen();barrier=targets.get(target);}finally{lock.unlock();}
        if(barrier==null)throw new IllegalStateException("Target has not been registered: "+target);
        CompletableFuture<Void> ready = registerTarget(target,barrier.maxReachX,barrier.maxReachZ,true);
        ready.whenComplete((ignored, failure) -> {
            lock.lock();
            try { unregisterBarrier(barrier); }
            finally { lock.unlock(); }
        });
        return ready;
    }

    /** Starts one anchor's Terra population lifecycle. Recovered incomplete anchors may be replayed. */
    public AnchorSession openAnchor(ChunkPos anchor) {
        Objects.requireNonNull(anchor,"anchor");
        ensureOpen();
        lock.lock();try{
            ensureOpen();
            if(isAnchorComplete(anchor))throw new IllegalStateException("Anchor already durably completed: "+anchor);
            if(sessions.containsKey(anchor))throw new IllegalStateException("Anchor session already active: "+anchor);
            try { accessJournal(() -> journal.appendAnchorStarted(worldKey, anchor)); }
            catch (IOException failure) { throw new JournalCommitException(failure); }
            requestedAnchors.remove(anchor);
            submittingAnchors.remove(anchor);
            AnchorSession session=new AnchorSession(anchor);sessions.put(anchor,session);return session;
        }finally{lock.unlock();}
    }

    public boolean isAnchorComplete(ChunkPos anchor) {
        ensureHealthy();
        try { return accessJournal(() -> journal.isAnchorCompleted(worldKey, anchor)); }
        catch (IOException impossible) { throw new AssertionError("read-only journal call threw checked I/O", impossible); }
    }

    /** Exact conservative geometry, using floor division so negative coordinates are correct. */
    public static Set<ChunkPos> expectedAnchors(ChunkPos target,int reachX,int reachZ){
        AnchorEnvelope envelope=anchorEnvelope(target,reachX,reachZ);
        TreeSet<ChunkPos> result=new TreeSet<>();
        for(ChunkPos anchor:envelope)result.add(anchor);
        return Collections.unmodifiableSet(result);
    }

    private static AnchorEnvelope anchorEnvelope(ChunkPos target,int reachX,int reachZ){
        Objects.requireNonNull(target,"target");
        if(reachX<0||reachZ<0)throw new IllegalArgumentException("reach cannot be negative");
        long minBlockX=(long)target.x()*16, maxBlockX=minBlockX+15;
        long minBlockZ=(long)target.z()*16, maxBlockZ=minBlockZ+15;
        int minAnchorX=ceilDiv(minBlockX-reachX-15,16), maxAnchorX=floorDiv(maxBlockX+reachX,16);
        int minAnchorZ=ceilDiv(minBlockZ-reachZ-15,16), maxAnchorZ=floorDiv(maxBlockZ+reachZ,16);
        long width = (long) maxAnchorX - minAnchorX + 1L;
        long depth = (long) maxAnchorZ - minAnchorZ + 1L;
        long anchorCount;
        try {
            anchorCount = Math.multiplyExact(width, depth);
        } catch (ArithmeticException overflow) {
            throw new IllegalArgumentException("Dependency envelope is too large to represent safely", overflow);
        }
        if (width <= 0 || depth <= 0 || anchorCount > MAX_EXPECTED_ANCHORS) {
            throw new IllegalArgumentException("Dependency envelope requires " + anchorCount
                    + " source anchors; safety limit is " + MAX_EXPECTED_ANCHORS
                    + " (reachX=" + reachX + ", reachZ=" + reachZ + ")");
        }
        return new AnchorEnvelope(minAnchorX,maxAnchorX,minAnchorZ,maxAnchorZ,Math.toIntExact(anchorCount));
    }
    private static int floorDiv(long a,long b){return Math.toIntExact(Math.floorDiv(a,b));}
    private static int ceilDiv(long a,long b){return Math.toIntExact(-Math.floorDiv(-a,b));}

    /** Queue-full and interrupted generation requests are retried without blocking any generation worker. */
    private void scheduleRetry(TargetBarrier barrier) {
        lock.lock();
        try {
            if (closed || journalFailure != null || barrier.ready.isDone() || barrier.retryScheduled) return;
            barrier.retryScheduled = true;
            final ScheduledFuture<?>[] holder = new ScheduledFuture<?>[1];
            try {
                holder[0] = retryExecutor.schedule(() -> {
                    try {
                        retryMissingAnchors(barrier);
                    } finally {
                        lock.lock();
                        try {
                            scheduledRetries.remove(holder[0]);
                            quiescent.signalAll();
                        } finally {
                            lock.unlock();
                        }
                    }
                }, 250, TimeUnit.MILLISECONDS);
                scheduledRetries.add(holder[0]);
            } catch (java.util.concurrent.RejectedExecutionException closing) {
                barrier.retryScheduled = false;
            }
        } finally {
            lock.unlock();
        }
    }

    private void retryMissingAnchors(TargetBarrier barrier) {
        // Recovered durable completions are loaded at registration. Live completions are published
        // by AnchorSession.tryComplete through refreshDependents, so retry polling must not reread
        // every incomplete anchor from the disk-backed index on each 250 ms retry cycle.
        List<ChunkPos> missing = new ArrayList<>();
        Object submission = new Object();
        List<ChunkPos> inFlightSamples;
        boolean report;
        int diagnosticLog;
        int activeSessions = 0;
        int acceptedRequestsStillInFlight = 0;
        int completedAnchors = 0;
        lock.lock();
        try {
            barrier.retryScheduled = false;
            if (closed || journalFailure != null || barrier.ready.isDone()) return;
            // Retry runs every 250 ms or slower. Sample at most once per 30 s after the
            // initial snapshot, only when requested. Never allocate samples on normal polls.
            boolean first = barrier.retryPolls++ == 0;
            boolean trace = TRACE_IN_FLIGHT_ANCHORS && (first || (barrier.retryPolls - 1) % 120 == 0)
                    && IN_FLIGHT_DIAGNOSTIC_LOGS.get() <= MAX_IN_FLIGHT_DIAGNOSTIC_LOGS;
            diagnosticLog = trace ? IN_FLIGHT_DIAGNOSTIC_LOGS.incrementAndGet() : 0;
            boolean sample = trace && diagnosticLog <= MAX_IN_FLIGHT_DIAGNOSTIC_LOGS;
            report = first || trace;
            inFlightSamples = sample ? new ArrayList<>(8) : null;
            completedAnchors = barrier.completedCount;
            for (int i = barrier.completedAnchors.nextClearBit(0); i < barrier.envelope.size;
                 i = barrier.completedAnchors.nextClearBit(i + 1)) {
                ChunkPos anchor = barrier.envelope.at(i);
                // An accepted generation request is already in PNX's queue or running. Reissuing
                // it can reset a live anchor back to GENERATED in the runtime requester, causing
                // duplicate population and invalidating its active AnchorSession. Retry only
                // requests that were rejected (queue full) or never accepted.
                if (sessions.containsKey(anchor)) { activeSessions++; continue; }
                if (requestedAnchors.contains(anchor)) {
                    // A requester invocation reserved by another target is not yet visible to
                    // PNX queue inspection. Never reclaim it while that call is still executing.
                    if (submittingAnchors.containsKey(anchor)) {
                        acceptedRequestsStillInFlight++;
                        addInFlightSample(inFlightSamples, anchor);
                        continue;
                    }
                    // Requests are shared across overlapping target barriers. Keep the shared
                    // lease while PNX owns the queue slot; reclaim it only after PNX releases it.
                    if (requester.isInFlight(anchor)) {
                        acceptedRequestsStillInFlight++;
                        addInFlightSample(inFlightSamples, anchor);
                        continue;
                    }
                    requestedAnchors.remove(anchor);
                }
                if (requestedAnchors.add(anchor)) {
                    submittingAnchors.put(anchor, submission);
                    missing.add(anchor);
                }
            }
            activeRequesterCalls += missing.size();
        } finally { lock.unlock(); }
        if (report) {
            String inFlightDetails = diagnosticLog > 0 && diagnosticLog <= MAX_IN_FLIGHT_DIAGNOSTIC_LOGS
                    ? inFlightSamples.stream().map(anchor -> anchor + "{" + requester.describe(anchor) + "}").toList().toString()
                    : "[]";
            LOGGER.log(System.Logger.Level.INFO, String.format("[PNX-Terra] Cross-chunk barrier pending target=%s expected=%d completed=%d acceptedInFlight=%d retryableMissing=%d activeSessions=%d firstMissing=%s inFlightSamples=%s",
                    barrier.target, barrier.envelope.size, completedAnchors, acceptedRequestsStillInFlight,
                    missing.size(), activeSessions, missing.stream().limit(12).toList(), inFlightDetails));
            if (diagnosticLog == MAX_IN_FLIGHT_DIAGNOSTIC_LOGS + 1) {
                LOGGER.log(System.Logger.Level.INFO,
                        "[PNX-Terra] In-flight anchor diagnostic capped at {0} entries", MAX_IN_FLIGHT_DIAGNOSTIC_LOGS);
            }
        }
        for (int requestIndex=0;requestIndex<missing.size();requestIndex++) {
            ChunkPos anchor=missing.get(requestIndex);
            try {
                ensureOpen();
                boolean accepted = requester.request(anchor);
                lock.lock();
                try {
                    finishSubmission(anchor, submission, accepted);
                } finally { lock.unlock(); }
            } catch (RuntimeException failure) {
                lock.lock();
                try {
                    for (int pending=requestIndex;pending<missing.size();pending++) {
                        ChunkPos unsent=missing.get(pending);
                        finishSubmission(unsent, submission, false);
                    }
                } finally { lock.unlock(); }
                requesterCallsFinished(missing.size() - requestIndex);
                barrier.ready.completeExceptionally(failure);
                return;
            }
            requesterCallsFinished(1);
        }
        if (!barrier.ready.isDone()) scheduleRetry(barrier);
    }

    /** Under lock. The initial reservation is already in requestedAnchors. A requester
     * can synchronously open/finish a session (or fail and be retried) before returning.
     * Its old callback must neither resurrect a released lease nor remove a newer one. */
    private void finishSubmission(ChunkPos anchor, Object submission, boolean accepted) {
        if (submittingAnchors.remove(anchor, submission) && !accepted) requestedAnchors.remove(anchor);
    }

    private void requesterCallsFinished(int count) {
        if (count == 0) return;
        lock.lock();
        try {
            if (count < 0 || activeRequesterCalls < count) {
                throw new IllegalStateException("Active dependency requester count underflow");
            }
            activeRequesterCalls -= count;
            quiescent.signalAll();
        } finally {
            lock.unlock();
        }
    }

    private void refresh(TargetBarrier barrier){
        if(barrier.ready.isDone())return;
        if(barrier.completedCount!=barrier.envelope.size)return;
        barrier.ready.complete(null);
    }

    /** Reads durable completion state outside the scheduler lock, then merges only positive results. */
    private void refreshCompletedAnchors(TargetBarrier barrier){
        List<ChunkPos> candidates=new ArrayList<>();
        lock.lock();try{
            if(closed||journalFailure != null||barrier.ready.isDone()||targets.get(barrier.target)!=barrier)return;
            for (int i = barrier.completedAnchors.nextClearBit(0); i < barrier.envelope.size;
                 i = barrier.completedAnchors.nextClearBit(i + 1)) {
                candidates.add(barrier.envelope.at(i));
            }
        }finally{lock.unlock();}
        if(candidates.isEmpty())return;

        Set<ChunkPos> completed=new HashSet<>();
        for(ChunkPos anchor:candidates){
            if(isAnchorComplete(anchor))completed.add(anchor);
        }
        if(completed.isEmpty())return;
        lock.lock();try{
            if(closed||journalFailure != null||barrier.ready.isDone()||targets.get(barrier.target)!=barrier)return;
            for(ChunkPos anchor:completed)barrier.markCompleted(anchor);
            refresh(barrier);
        }finally{lock.unlock();}
    }

    private void refreshDependents(ChunkPos completedAnchor) {
        Set<TargetBarrier> dependents = barriersByAnchor.get(completedAnchor);
        if (dependents == null || dependents.isEmpty()) return;
        // Completing a future can synchronously unregister its barrier; iterate a stable snapshot.
        for (TargetBarrier barrier : List.copyOf(dependents)) {
            barrier.markCompleted(completedAnchor);
            refresh(barrier);
        }
    }

    private void unregisterBarrier(TargetBarrier barrier) {
        if (!targets.remove(barrier.target, barrier)) return;
        for (ChunkPos anchor : barrier.envelope) {
            Set<TargetBarrier> dependents = barriersByAnchor.get(anchor);
            if (dependents == null) continue;
            dependents.remove(barrier);
            if (dependents.isEmpty()) barriersByAnchor.remove(anchor);
        }
    }

    @FunctionalInterface
    public interface AnchorRequester {
        boolean request(ChunkPos anchor);

        /**
         * True while PNX still owns an accepted generation request for this anchor. The default
         * preserves conservative behavior for requesters that cannot observe their queue state.
         */
        default boolean isInFlight(ChunkPos anchor) { return true; }

        /** True only when the requester can reliably inspect its external generation queue. */
        default boolean canObserveInFlight() { return false; }

        /** Returns a bounded diagnostic snapshot for an accepted in-flight anchor. */
        default String describe(ChunkPos anchor) { return "in-flight"; }
    }

    private static void addInFlightSample(List<ChunkPos> samples, ChunkPos anchor) {
        if (samples != null && samples.size() < 8) samples.add(anchor);
    }

    private final class TargetBarrier{
        final ChunkPos target;
        long retryPolls; // guarded by the scheduler lock
        final AnchorEnvelope envelope;final int maxReachX,maxReachZ;
        final BitSet completedAnchors;
        int completedCount;
        final CompletableFuture<Void> ready=new CompletableFuture<>();
        boolean retryScheduled;
        TargetBarrier(ChunkPos target,AnchorEnvelope envelope,int maxReachX,int maxReachZ){this.target=target;this.envelope=envelope;this.maxReachX=maxReachX;this.maxReachZ=maxReachZ;this.completedAnchors=new BitSet(envelope.size);}
        void markCompleted(ChunkPos anchor){int index=envelope.indexOf(anchor);if(!completedAnchors.get(index)){completedAnchors.set(index);completedCount++;}}
    }

    /** Compact row-major rectangle; it preserves the exact conservative anchor geometry. */
    private static final class AnchorEnvelope implements Iterable<ChunkPos> {
        final int minX,maxX,minZ,maxZ,size,width;
        AnchorEnvelope(int minX,int maxX,int minZ,int maxZ,int size){
            this.minX=minX;this.maxX=maxX;this.minZ=minZ;this.maxZ=maxZ;this.size=size;
            this.width=Math.addExact(Math.subtractExact(maxZ,minZ),1);
        }
        // Inverse of indexOf. Skip completed runs directly without retaining a coordinate array.
        ChunkPos at(int index) {
            return new ChunkPos(minX + index / width, minZ + index % width);
        }
        int indexOf(ChunkPos pos){
            if(pos.x()<minX||pos.x()>maxX||pos.z()<minZ||pos.z()>maxZ)
                throw new IllegalArgumentException("Anchor outside dependency envelope: "+pos);
            return Math.addExact(Math.multiplyExact(pos.x()-minX,width),pos.z()-minZ);
        }
        @Override public Iterator<ChunkPos> iterator(){
            return new Iterator<>() {
                private long x=minX,z=minZ;
                public boolean hasNext(){return x<=maxX;}
                public ChunkPos next(){
                    if(!hasNext())throw new NoSuchElementException();
                    ChunkPos pos=new ChunkPos(Math.toIntExact(x),Math.toIntExact(z));
                    if(z==maxZ){z=minZ;x++;}else z++;
                    return pos;
                }
            };
        }
        @Override public boolean equals(Object other){return other instanceof AnchorEnvelope e&&minX==e.minX&&maxX==e.maxX&&minZ==e.minZ&&maxZ==e.maxZ;}
        @Override public int hashCode(){return Objects.hash(minX,maxX,minZ,maxZ);}
    }

    public final class AnchorSession implements AutoCloseable{
        private final ChunkPos anchor;private int inFlight;private long nextPlacementOrdinal;private boolean populationFinished;private boolean completed;private boolean failed;
        private DiagnosticAnchorPlacementBuffer diagnosticBuffer;
        private AnchorSession(ChunkPos anchor){this.anchor=anchor;}
        /** Explicit separate staging selection, before any root ticket starts. */
        public void enableDiagnosticGrouping() throws IOException {
            lock.lock();try {
                CrossChunkDependencyScheduler.this.ensureOpen();
                ensureOpen();
                if(nextPlacementOrdinal!=0 || inFlight!=0 || diagnosticBuffer!=null || populationFinished)
                    throw new IllegalStateException("Diagnostic grouping must be selected before root placement");
                diagnosticBuffer=DiagnosticAnchorPlacementBuffer.openFreshFixture(journal,worldKey,anchor);
            }finally{lock.unlock();}
        }
        /** Bound immutable policy, with the same drain-before-apply and
         * per-anchor ordinal/retry guarantees as the proven staging path. */
        public void enableBoundImmutableGrouping() throws IOException {
            lock.lock();try {
                CrossChunkDependencyScheduler.this.ensureOpen();
                ensureOpen();
                if(nextPlacementOrdinal!=0||inFlight!=0||diagnosticBuffer!=null||populationFinished)
                    throw new IllegalStateException("Bound grouping must be selected before root placement");
                diagnosticBuffer=DiagnosticAnchorPlacementBuffer.openBoundImmutable(journal,worldKey,anchor);
            }finally{lock.unlock();}
        }
        public void drainDiagnosticGrouping() throws IOException {
            DiagnosticAnchorPlacementBuffer buffer;
            lock.lock();try {
                CrossChunkDependencyScheduler.this.ensureHealthy();
                ensureOpen();
                buffer=diagnosticBuffer;
                if(buffer==null) return;
                if(inFlight!=0 || populationFinished)throw new IllegalStateException("Active root ticket at diagnostic drain");
                buffer.requireOwner();
            }finally{lock.unlock();}
            accessJournal(()->{buffer.finish();return null;});
        }
        /** Must run before chunk application; ordinary mode keeps its current lifecycle. */
        public void requireDiagnosticReadyForApply() {
            if(diagnosticBuffer!=null) diagnosticBuffer.requireReadyForChunkApply();
        }
        public ChunkPos anchor(){return anchor;}
        public PlacementTicket beginPlacement(){
            lock.lock();try{
                CrossChunkDependencyScheduler.this.ensureOpen();
                ensureOpen();
                if(populationFinished)throw new IllegalStateException("Population already marked finished");
                if(diagnosticBuffer!=null) diagnosticBuffer.requireAccepting();
                if(nextPlacementOrdinal==Long.MAX_VALUE)throw new IllegalStateException("Per-anchor placement ordinal exhausted");
                long ordinal=nextPlacementOrdinal;
                nextPlacementOrdinal=Math.incrementExact(nextPlacementOrdinal);
                inFlight++;
                activeTickets++;
                return new PlacementTicket(this, ordinal);
            }finally{lock.unlock();}
        }
        /** Called only after Terra PopulateStage has finished selecting/running all features for this anchor. */
        public void finishPopulation() throws IOException{
            lock.lock();try{
                CrossChunkDependencyScheduler.this.ensureHealthy();
                ensureOpen();requireDiagnosticReadyForApply();populationFinished=true;tryComplete();
            }finally{lock.unlock();}
        }
        private void ticketFinished(){
            lock.lock();
            try {
                if (inFlight <= 0) throw new IllegalStateException("Placement ticket underflow");
                inFlight--;
                tryComplete();
            } catch (IOException failure) {
                failed = true;
                sessions.remove(anchor, this);
                requestedAnchors.remove(anchor);
                submittingAnchors.remove(anchor);
                quiescent.signalAll();
                throw new JournalCommitException(failure);
            } catch (JournalFailureException failure) {
                failed = true;
                sessions.remove(anchor, this);
                requestedAnchors.remove(anchor);
                submittingAnchors.remove(anchor);
                quiescent.signalAll();
                throw failure;
            } finally {
                lock.unlock();
            }
        }
        private void tryComplete() throws IOException{
            if(populationFinished&&inFlight==0&&!completed&&!failed&&journalFailure==null){
                CrossChunkDependencyScheduler.this.ensureHealthy();
                accessJournal(() -> journal.appendAnchorCompleted(worldKey,anchor));
                completed=true;
                if(diagnosticBuffer!=null)diagnosticBuffer.close();
                sessions.remove(anchor, this);
                refreshDependents(anchor);
                quiescent.signalAll();
            }
        }
        private void ensureOpen(){if(completed||failed||sessions.get(anchor)!=this)throw new IllegalStateException("Anchor session is not active");}
        @Override public void close(){
            lock.lock();
            try {
                if(diagnosticBuffer!=null)diagnosticBuffer.close();
                if(!completed){
                    failed=true;
                    sessions.remove(anchor, this);
                    requestedAnchors.remove(anchor);
                    submittingAnchors.remove(anchor);
                    quiescent.signalAll();
                }
            } finally {
                lock.unlock();
            }
        }
    }

    public final class PlacementTicket implements AutoCloseable{
        private final AnchorSession session;private final long ordinal;private boolean finished;
        private PlacementTicket(AnchorSession session, long ordinal){this.session=session;this.ordinal=ordinal;}
        /** Deterministic per-anchor root-placement ordinal, replayed from zero with the anchor. */
        public long ordinal(){return ordinal;}
        /** WAL append is fsynced before the ticket is released and before the anchor can complete. */
        public synchronized long commit(PlacementRecord record) throws IOException{
            if(finished)throw new IllegalStateException("Ticket already finished");
            lock.lock();
            try { ensureHealthy(); session.ensureOpen(); } finally { lock.unlock(); }
            if(session.diagnosticBuffer!=null)
                throw new IllegalStateException("Diagnostic tickets require the explicit stage API");
            verifyRecord(record);
            long sequence = accessJournal(() -> journal.appendPlacement(record));
            finished=true;
            try { session.ticketFinished(); }
            finally { ticketReleased(); }
            return sequence;
        }
        private void verifyRecord(PlacementRecord record) {
            if(!record.key().worldKey().equals(worldKey)||!record.key().anchor().equals(session.anchor))
                throw new IllegalArgumentException("Placement key does not belong to this world/anchor session");
            if(record.key().placementOrdinal()!=ordinal)
                throw new IllegalArgumentException("Placement key ordinal does not match its ticket");
        }
        /** No durable sequence is returned: data may still be pending in the anchor-local buffer.
         * The anchor session (not this root ticket) retains the outstanding durability obligation. */
        public synchronized void stageDiagnostic(PlacementRecord record) throws IOException {
            if(finished)throw new IllegalStateException("Ticket already finished");
            lock.lock();
            try {
                ensureHealthy();session.ensureOpen();
                if(session.diagnosticBuffer==null)throw new IllegalStateException("Diagnostic grouping not enabled");
                session.diagnosticBuffer.requireOwner();
            }finally{lock.unlock();}
            verifyRecord(record);
            accessJournal(()->{session.diagnosticBuffer.stage(record);return null;});
            finished=true;
            try {session.ticketFinished();}
            finally {ticketReleased();}
        }
        public synchronized void abort(){
            if(finished)return;
            finished=true;
            try { session.ticketFinished(); }
            finally { ticketReleased(); }
        }
        @Override public void close(){abort();}
    }

    private void ticketReleased() {
        lock.lock();
        try {
            if (activeTickets <= 0) throw new IllegalStateException("Active placement ticket underflow");
            activeTickets--;
            quiescent.signalAll();
        } finally {
            lock.unlock();
        }
    }

    private void ensureOpen() {
        ensureHealthy();
        if (closed) throw new IllegalStateException("Cross-chunk dependency scheduler is closed");
    }

    /** Whether this instance requires journal reopen/recovery rather than another retry. */
    public boolean hasJournalFailure() { return journalFailure != null; }

    /** Reject new work with the original marker, without another journal access or log line. */
    public void ensureHealthy() {
        JournalFailureException failure = journalFailure;
        if (failure != null) throw failure;
    }

    /** True only for failures explicitly marked at a journal-owned operation boundary. */
    public static boolean isJournalFailure(Throwable failure) {
        return findJournalFailure(failure) != null;
    }

    private static JournalFailureException findJournalFailure(Throwable failure) {
        Set<Throwable> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        for (Throwable current = failure; current != null && seen.add(current); current = current.getCause()) {
            if (current instanceof JournalFailureException marker) return marker;
        }
        return null;
    }

    /** Propagate an already-classified asynchronous journal failure into this world's latch. */
    public void observeFailure(Throwable failure) {
        JournalFailureException marker = findJournalFailure(failure);
        if (marker != null) failJournal(marker);
    }

    /** A checked journal-owned operation; arbitrary chunk/save failures must not enter this boundary. */
    @FunctionalInterface
    public interface JournalOperation<T> {
        T run() throws IOException;
    }

    /**
     * Classify only at a journal-owned boundary. Fixed capacity or uncertain durability
     * requires reopen/maintenance; pre-WAL heap/free-space admission remains retryable.
     */
    public static <T> T journalOperation(PlacementJournal journal, JournalOperation<T> operation) throws IOException {
        try {
            return operation.run();
        } catch (IOException failure) {
            if (requiresRecovery(journal, failure)) throw new JournalFailureException(failure);
            throw failure;
        } catch (RuntimeException failure) {
            JournalFailureException existing = findJournalFailure(failure);
            if (existing != null) throw existing;
            if (requiresRecovery(journal, failure)) throw new JournalFailureException(failure);
            throw failure;
        }
    }

    /** Unchecked index/read boundary; ordinary non-journal failures are not reclassified. */
    public static <T> T journalRead(PlacementJournal journal, java.util.function.Supplier<T> operation) {
        try { return journalOperation(journal, operation::get); }
        catch (IOException impossible) { throw new AssertionError("read-only journal call threw checked I/O", impossible); }
    }

    private static boolean requiresRecovery(PlacementJournal journal, Throwable failure) {
        if (journal.requiresMaintenance()) return true;
        Set<Throwable> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        for (Throwable current = failure; current != null && seen.add(current); current = current.getCause()) {
            if (current instanceof JournalCapacityException) return true;
        }
        return false;
    }

    private <T> T accessJournal(JournalOperation<T> operation) throws IOException {
        try { return journalOperation(journal, operation); }
        catch (JournalFailureException failure) { throw failJournal(failure); }
        catch (Error failure) {
            if(requiresRecovery(journal,failure)) failJournal(failure);
            throw failure;
        }
    }

    private JournalFailureException failJournal(Throwable cause) {
        List<TargetBarrier> pending;
        JournalFailureException marker;
        lock.lock();
        try {
            if (journalFailure != null) return journalFailure;
            marker = cause instanceof JournalFailureException existing ? existing : new JournalFailureException(cause);
            journalFailure = marker;
            for (ScheduledFuture<?> retry : scheduledRetries) retry.cancel(false);
            scheduledRetries.clear();
            retryExecutor.shutdown();
            pending = List.copyOf(targets.values());
        } finally { lock.unlock(); }
        LOGGER.log(System.Logger.Level.ERROR,
                "[PNX-Terra] Journal failure halted generation dependencies for world=" + worldKey
                        + "; reopen/recovery required (subsequent failures suppressed)", marker);
        for (TargetBarrier barrier : pending) barrier.ready.completeExceptionally(marker);
        return marker;
    }

    /** Permanent for this scheduler instance: recovery requires closing and reopening the journal. */
    public static final class JournalFailureException extends org.powernukkitx.level.generator.PermanentGenerationException {
        private static final long serialVersionUID = 1L;
        private JournalFailureException(Throwable cause) {
            super("Generation journal failed; dependency generation halted until reopen/recovery", cause);
        }
    }

    /** Rejects new dependency work and cancels retries without invalidating active sessions/tickets. */
    public void beginClose() {
        List<TargetBarrier> pending;
        lock.lock();
        try {
            if (closed) return;
            closed = true;
            for (ScheduledFuture<?> retry : scheduledRetries) retry.cancel(false);
            scheduledRetries.clear();
            retryExecutor.shutdownNow();
            pending = List.copyOf(targets.values());
        } finally {
            lock.unlock();
        }
        var closing = new org.powernukkitx.level.generator.ControlledGenerationShutdownException("Cross-chunk dependency scheduler is closing");
        for (TargetBarrier barrier : pending) {
            if (!barrier.ready.isDone()) barrier.ready.completeExceptionally(closing);
        }
    }

    @Override public void close() {
        beginClose();
        try {
            if (!retryExecutor.awaitTermination(45, TimeUnit.SECONDS)) {
                throw new IllegalStateException("Timed out stopping dependency retry executor");
            }
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Interrupted while stopping dependency retry executor", interrupted);
        }
        long deadline = System.nanoTime() + CLOSE_TIMEOUT_NANOS;
        while (true) {
            List<ChunkPos> outstanding = null;
            lock.lock();
            try {
                if (activeTickets == 0 && activeRequesterCalls == 0 && sessions.isEmpty()) {
                    outstanding = List.copyOf(requestedAnchors);
                } else {
                    long remaining = deadline - System.nanoTime();
                    if (remaining <= 0) {
                        throw new IllegalStateException("Timed out draining dependency scheduler: activeTickets="
                                + activeTickets + ", activeRequesterCalls=" + activeRequesterCalls
                                + ", activeAnchorSessions=" + sessions.size());
                    }
                    try {
                        quiescent.awaitNanos(Math.min(remaining, TimeUnit.MILLISECONDS.toNanos(25)));
                    } catch (InterruptedException interrupted) {
                        Thread.currentThread().interrupt();
                        throw new IllegalStateException("Interrupted while draining dependency scheduler", interrupted);
                    }
                }
            } finally {
                lock.unlock();
            }
            if (outstanding == null) continue;

            boolean generationStillInFlight = false;
            if (requester.canObserveInFlight()) {
                for (ChunkPos anchor : outstanding) {
                    try {
                        if (requester.isInFlight(anchor)) {
                            generationStillInFlight = true;
                            break;
                        }
                    } catch (RuntimeException inspectionFailure) {
                        generationStillInFlight = true;
                        break;
                    }
                }
            }
            if (!generationStillInFlight) break;
            long remaining = deadline - System.nanoTime();
            if (remaining <= 0) {
                throw new IllegalStateException("Timed out waiting for already-accepted PNX anchor requests to leave the generation queue");
            }
            try {
                Thread.sleep(Math.min(25L, Math.max(1L, TimeUnit.NANOSECONDS.toMillis(remaining))));
            } catch (InterruptedException interrupted) {
                Thread.currentThread().interrupt();
                throw new IllegalStateException("Interrupted while waiting for accepted PNX anchor requests", interrupted);
            }
        }

        lock.lock();
        try {
            targets.clear();
            barriersByAnchor.clear();
            requestedAnchors.clear();
            submittingAnchors.clear();
        } finally {
            lock.unlock();
        }
    }

    public static final class JournalCommitException extends RuntimeException{
        private static final long serialVersionUID = 1L;
        public JournalCommitException(IOException cause){super("Failed to durably complete anchor population",cause);}
    }
}
