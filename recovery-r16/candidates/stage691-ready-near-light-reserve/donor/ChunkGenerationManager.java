package org.powernukkitx.level.generator;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.util.*;
import java.util.concurrent.atomic.*;
import java.util.concurrent.locks.ReentrantLock;

/** Compile-only donor. Only two specifically named private methods may be transplanted into
 * the exact frozen native manager. Stub classes/fields/methods are never shipped. */
public final class ChunkGenerationManager {
    private Level level;
    private AtomicReference<PermanentGenerationException> permanentFailure;
    private long priorityOpportunities;
    private AtomicInteger inFlight,pendingCount;
    private int refillLowWater,refillHighWater;
    private ReentrantLock generationQueueLock;
    private Map<ChunkGenerationState,Long2ObjectOpenHashMap<GenerationRequest>> requestsByState;
    private ArrayDeque<GenerationRequest> pending;
    private Map<ChunkGenerationState,ChunkGenerationTask> tasksByState;
    private static final class GenerationRequest {
        private final long chunkHash;
        private final int chunkX,chunkZ;
        private final ChunkGenerationState state;
        private final long createdNanos=System.nanoTime();
        private boolean queued;
        private GenerationRequest(long h,int x,int z,ChunkGenerationState s){chunkHash=h;chunkX=x;chunkZ=z;state=s;}
    }
    private record Candidate(GenerationRequest request,Chunk chunk,ChunkGenerationTask task,int priority){}
    private boolean enabledReadinessPriority(){throw new AssertionError();}
    private boolean isRegisteredRequest(GenerationRequest request){throw new AssertionError();}
    private Chunk resolveChunk(GenerationRequest request){throw new AssertionError();}
    private void discardRequestUnlessRequeued(GenerationRequest request){throw new AssertionError();}
    private boolean removeRequest(GenerationRequest request){throw new AssertionError();}
    private boolean dependenciesSatisfied(Chunk chunk,ChunkGenerationState state){throw new AssertionError();}
    private void enqueue(GenerationRequest request){throw new AssertionError();}
    private boolean launch(Candidate candidate){throw new AssertionError();}
    private void failDemand(long hash,Throwable error){throw new AssertionError();}

    /** Exact selected registration/deque/queued/count transaction, like native pollPending except bounded key.
     * Hold original generationQueueLock; do not remove map ownership here. */
    private GenerationRequest pollReservedLighting(long hash){
        generationQueueLock.lock();
        try{
            if(permanentFailure.get()!=null||pendingCount.get()<=0)return null;
            var byChunk=requestsByState.get(ChunkGenerationState.NEEDS_LIGHTING);
            if(byChunk==null)return null;
            GenerationRequest request=byChunk.get(hash);
            if(request==null||request.chunkHash!=hash||request.state!=ChunkGenerationState.NEEDS_LIGHTING||!request.queued)return null;
            // Native GenerationRequest has identity equality. Never decrement on a miss.
            if(!pending.removeFirstOccurrence(request))return null;
            pendingCount.decrementAndGet();
            request.queued=false;
            return request;
        }finally{generationQueueLock.unlock();}
    }

    /** Called at original refill active load. The native low/high early guard and entire normal
     * refill remain exactly as before. One opportunistic existing priority slot only. */
    private void tryReserveReadyNearLighting(int active){
        if(active<refillLowWater||pendingCount.get()==0||level.isClosing()||permanentFailure.get()!=null
                ||!enabledReadinessPriority())return;
        boolean eligible=ReadyNearLightingReserve.ENABLED&&ReadyNearLightingReserve.canReserve(active,refillLowWater,refillHighWater,priorityOpportunities);
        boolean trace=ReadyNearLightingReserve.sampleGate();
        if(!eligible&&!trace)return;
        var selection=ReadyNearLightingReserve.choose(level);
        if(trace)ReadyNearLightingReserve.gate(selection,active,refillLowWater,refillHighWater,priorityOpportunities);
        if(!eligible||selection==null)return;
        if(!ReadyNearLightingReserve.canReserve(inFlight.get(),refillLowWater,refillHighWater,priorityOpportunities))return;
        GenerationRequest request=pollReservedLighting(selection.hash());
        if(request==null)return;
        if(!isRegisteredRequest(request))return;
        Chunk chunk=resolveChunk(request);
        if(chunk==null){discardRequestUnlessRequeued(request);return;}
        if(chunk.getGenerationState()!=request.state){removeRequest(request);return;}
        ChunkGenerationTask task=tasksByState.get(request.state);
        if(task==null){
            removeRequest(request);
            failDemand(request.chunkHash,new IllegalStateException("Native reserved NEEDS_LIGHTING task absent"));
            return;
        }
        long age=System.nanoTime()-request.createdNanos;
        int now=inFlight.get();
        if(!ReadyNearLightingReserve.canReserve(now,refillLowWater,refillHighWater,priorityOpportunities)
                ||!ReadyNearLightingReserve.oldEnough(age)
                ||!ReadyNearLightingReserve.stillEligible(level,selection,chunk)
                ||!dependenciesSatisfied(chunk,request.state)){
            enqueue(request);return; // preserve identical pending registration; normal refill will drive dependencies
        }
        // A single priority opportunity, never an age slot. Original next eighth
        // age opportunity still blocks reserve until the ordinary low-water refill.
        long opportunity=priorityOpportunities;
        if(!removeRequest(request))return;
        priorityOpportunities=opportunity+1;
        long id=ReadyNearLightingReserve.beforeLaunch(request,selection,age,now,refillLowWater,refillHighWater,opportunity);
        boolean launched=false;
        try{
            launched=launch(new Candidate(request,chunk,task,0)); // exact native CAS/accounting/worker submit
        }finally{
            ReadyNearLightingReserve.afterLaunch(request,id,launched,inFlight.get());
        }
    }
}
