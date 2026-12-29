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
    private final BeforeFirstEffect before;
    private final int total;
    private final CompletableFuture<Integer> drained=new CompletableFuture<>();
    private boolean started;
    private int processed;

    OwnedNormalUpdateBatch(Map<Long,IChunk> exactOwned,int count,BeforeFirstEffect before){
        this.owned=Map.copyOf(exactOwned);
        if(owned.isEmpty()||count<1)throw new IllegalArgumentException("Empty owned normal batch");
        this.total=count;this.before=Objects.requireNonNull(before,"before");
    }

    IChunk expectedChunk(long hash){return owned.get(hash);}
    synchronized boolean beginEffect() throws Exception{
        if(drained.isDone())return false;
        if(!started){
            // A before-first-effect durability callback must return before
            // any native block event/update runs. A failed callback poisons
            // the batch without marking any direct subject processed.
            before.run();
            started=true;
        }
        // An external cancellation during the durable callback may prevent
        // delivery; it never declares the native effects settled.
        return !drained.isDone();
    }
    void processed(){
        boolean finished;
        synchronized(this){
            if(drained.isDone())return;
            if(!started||processed>=total)throw new IllegalStateException("Invalid normal update completion");
            finished=++processed==total;
        }
        if(finished)drained.complete(total);
    }
    void fail(Throwable problem){drained.completeExceptionally(Objects.requireNonNull(problem));}
    /** True only after the before-first callback returned; cancellation after this point may leave effects in flight. */
    public synchronized boolean hasStarted(){return started;}
    public int total(){return total;}
    /** A copy prevents consumers from completing the authoritative future early. */
    public CompletableFuture<Integer> drained(){return drained.copy();}
    @Override public void close(){fail(new java.util.concurrent.CancellationException("Owned normal update batch closed"));}
}
