package org.powernukkitx.level;

import org.powernukkitx.level.format.IChunk;

import java.util.Map;
import java.util.Objects;
import java.util.concurrent.CompletableFuture;

/**
 * An explicitly owner-retained batch of DIRECT native normal updates.
 * Drain is not evidence that cascading updates, fluids, falling entities,
 * scheduled ticks or cross-chunk effects have settled or been persisted.
 * Callers retain the supplied exact chunk instances until their separate
 * durable-effects protocol finishes; this class does not publish chunks.
 */
public final class OwnedNormalUpdateBatch implements AutoCloseable {
    public record Root(int x,int y,int z) {}
    @FunctionalInterface public interface BeforeFirstEffect { void run() throws Exception; }
    private final Map<Long,IChunk> owned;
    private final Level.ColdGenerationReservation coldReservation;
    private final Level.WarmGenerationEffects warmEffects;
    private final Level.ColdNativeEnvelopeReservation nativeEnvelope;
    private final BeforeFirstEffect before;
    private final int total;
    private final CompletableFuture<Integer> drained=new CompletableFuture<>();
    private final CompletableFuture<Integer> synchronousCascadesDrained=new CompletableFuture<>();
    private static final int MAX_CAUSAL_SUBJECTS=24576;
    private int causalQueued,causalProcessed;
    // Late native actor descendants have different lifetime from synchronous
    // normal callbacks: an already-drained synchronous future cannot be reopened.
    private int actorCausalQueued,actorCausalProcessed;
    private boolean failed;
    private boolean started;
    private int processed;

    OwnedNormalUpdateBatch(Map<Long,IChunk> exactOwned,int count,BeforeFirstEffect before){
        this(exactOwned,count,before,null,null);
    }
    OwnedNormalUpdateBatch(Map<Long,IChunk> exactOwned,int count,BeforeFirstEffect before,Level.ColdGenerationReservation coldReservation){
        this(exactOwned,count,before,coldReservation,null);
    }

    OwnedNormalUpdateBatch(Map<Long,IChunk> exactOwned,int count,BeforeFirstEffect before,
            Level.ColdGenerationReservation coldReservation,Level.WarmGenerationEffects warmEffects){
        this(exactOwned,count,before,coldReservation,warmEffects,null);
    }

    OwnedNormalUpdateBatch(Map<Long,IChunk> exactOwned,int count,BeforeFirstEffect before,
            Level.ColdGenerationReservation coldReservation,Level.WarmGenerationEffects warmEffects,Level.ColdNativeEnvelopeReservation nativeEnvelope){
        this.owned=Map.copyOf(exactOwned);this.coldReservation=coldReservation;this.warmEffects=warmEffects;this.nativeEnvelope=nativeEnvelope;
        if((coldReservation!=null?1:0)+(warmEffects!=null?1:0)+(nativeEnvelope!=null?1:0)>1)throw new IllegalArgumentException("Conflicting private effect scopes");
        if(owned.isEmpty()||count<1)throw new IllegalArgumentException("Empty owned normal batch");
        this.total=count;this.before=Objects.requireNonNull(before,"before");
    }

    IChunk expectedChunk(long hash){return owned.get(hash);}
    Level.ColdGenerationReservation coldReservation(){return coldReservation;}
    Level.WarmGenerationEffects warmEffects(){return warmEffects;}
    Level.ColdNativeEnvelopeReservation nativeEnvelope(){return nativeEnvelope;}
    boolean restrictedNativeEffects(){return coldReservation!=null||warmEffects!=null||nativeEnvelope!=null;}
    synchronized boolean beginEffect() throws Exception{
        if(failed||drained.isDone())return false;
        if(!started){
            // A before-first-effect durability callback must return before
            // any native block event/update runs. A failed callback poisons
            // the batch without marking any direct subject processed.
            before.run();
            started=true;
        }
        // An external cancellation during the durable callback may prevent
        // delivery; it never declares the native effects settled.
        return !failed&&!drained.isDone();
    }
    void processed(){
        boolean finished,cascadesFinished;
        synchronized(this){
            if(failed||drained.isDone())return;
            if(!started||processed>=total)throw new IllegalStateException("Invalid normal update completion");
            finished=++processed==total;
            cascadesFinished=finished&&causalProcessed==causalQueued;
        }
        if(finished)drained.complete(total);
        if(cascadesFinished)synchronousCascadesDrained.complete(causalQueued);
    }
    /** Reserve a bounded exact set of descendants emitted synchronously by
     * an admitted native update. This is not a general effect scheduler. */
    synchronized void reserveCausal(int count){
        if(!started||failed||synchronousCascadesDrained.isDone()||count<1||count>MAX_CAUSAL_SUBJECTS-causalQueued-actorCausalQueued)
            throw new IllegalStateException("Invalid or oversized owned synchronous cascade");
        causalQueued+=count;
    }
    synchronized boolean beginCausalEffect(){
        return started&&!failed&&!synchronousCascadesDrained.isDone()&&causalProcessed<causalQueued;
    }
    void causalProcessed(){
        boolean finished;int count;
        synchronized(this){
            if(failed)return;
            if(causalProcessed>=causalQueued)throw new IllegalStateException("Unreserved owned cascade completion");
            count=causalQueued;
            finished=++causalProcessed==count&&processed==total;
        }
        if(finished)synchronousCascadesDrained.complete(count);
    }
    /** Only the Level's admitted native actor tick or its own descendants
     * may reserve late work. The shared cap includes both causal lanes. */
    synchronized void reserveActorCausal(int count){
        if(!started||failed||count<1||count>MAX_CAUSAL_SUBJECTS-causalQueued-actorCausalQueued)
            throw new IllegalStateException("Invalid or oversized owned actor cascade");
        actorCausalQueued+=count;
    }
    synchronized boolean beginActorCausalEffect(){
        return started&&!failed&&actorCausalProcessed<actorCausalQueued;
    }
    synchronized void actorCausalProcessed(){
        if(failed)return;
        if(actorCausalProcessed>=actorCausalQueued)throw new IllegalStateException("Unreserved owned actor cascade completion");
        actorCausalProcessed++;
    }
    /** Snapshot only: actors still alive may emit more work later. */
    public synchronized int actorCascadesPending(){return actorCausalQueued-actorCausalProcessed;}
    public synchronized int actorCascadesProcessed(){return actorCausalProcessed;}

    void fail(Throwable problem){
        Objects.requireNonNull(problem);
        synchronized(this){failed=true;}
        drained.completeExceptionally(problem);
        synchronousCascadesDrained.completeExceptionally(problem);
    }
    /** Completion of direct and synchronously emitted normal-queue descendants,
     * not settlement of asynchronous entities, fluid/scheduled effects or storage. */
    public CompletableFuture<Integer> synchronousCascadesDrained(){return synchronousCascadesDrained.copy();}
    /** True only after the before-first callback returned; cancellation after this point may leave effects in flight. */
    public synchronized boolean hasStarted(){return started;}
    synchronized boolean mayContinueOwnedActor(){return started&&!failed;}
    /** A later native actor admission failure can occur after both queue drain futures complete.
     * This is a failure indicator, not positive evidence of actor or physics settlement. */
    public synchronized boolean hasFailed(){return failed;}
    public int total(){return total;}
    /** A copy prevents consumers from completing the authoritative future early. */
    public CompletableFuture<Integer> drained(){return drained.copy();}
    @Override public void close(){fail(new java.util.concurrent.CancellationException("Owned normal update batch closed"));}
}
