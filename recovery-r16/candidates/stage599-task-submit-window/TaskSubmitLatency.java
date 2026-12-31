package org.powernukkitx.level.generator;
import java.util.IdentityHashMap;
import org.powernukkitx.level.format.Chunk;

/** Bounded, read-only fixture telemetry. No generation state, request or pool mutation. */
public final class TaskSubmitLatency {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.taskSubmitTrace");
    static final Tracker TRACKER=new Tracker(128);
    static record Entry(long nano,int x,int z){}
    static final class Tracker {
        private final IdentityHashMap<Object,Entry> pending=new IdentityHashMap<>();
        private final int cap;
        Tracker(int cap){if(cap<1)throw new IllegalArgumentException();this.cap=cap;}
        synchronized boolean submit(Object request,Entry e){
            if(pending.containsKey(request)||pending.size()>=cap)return false;
            pending.put(request,e);return true;
        }
        synchronized Entry take(Object request){return pending.remove(request);}
        synchronized int size(){return pending.size();}
    }
    public static void submit(Object request,Chunk chunk,ChunkGenerationTask task){
        if(!ENABLED||task.stableState()!=ChunkGenerationState.NEEDS_POPULATION)return;
        long now=System.nanoTime();
        if(!TRACKER.submit(request,new Entry(now,chunk.getX(),chunk.getZ())))
            System.out.println("P121_TASK_SUBMIT_TRACE_DROPPED");
    }
    public static void run(Object request,Chunk chunk,ChunkGenerationTask task){
        if(!ENABLED||task.stableState()!=ChunkGenerationState.NEEDS_POPULATION)return;
        long now=System.nanoTime();Entry e=TRACKER.take(request);
        if(e==null||e.x()!=chunk.getX()||e.z()!=chunk.getZ()||now<e.nano()){
            System.out.println("P121_TASK_SUBMIT_TRACE_MISSING");return;
        }
        System.out.println("P121_TASK_SUBMIT_LATENCY stage=4 x="+e.x()+" z="+e.z()+" submit="+e.nano()+" run="+now+" waitNanos="+(now-e.nano()));
    }
}
