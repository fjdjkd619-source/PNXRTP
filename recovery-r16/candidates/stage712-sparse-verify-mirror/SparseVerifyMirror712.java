package org.powernukkitx.terra.crosschunk.bounds;
import java.util.*;
import java.util.concurrent.atomic.*;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
/** Per-reach immutable reference mirror. All writes happen in existing synchronized native target.
 * No result survives native LRU removal. Atomic slot reads linearize before/after eviction. */
public final class SparseVerifyMirror712 {
    static final int CAP=4096;
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.stage712.verifyMirror");
    static final boolean TRACE=Boolean.getBoolean("pnxterra.stage712.verifyTrace");
    private record Entry(long seed,int x,int z,Set<ChunkPos> value) {
        boolean matches(long s,int a,int b){return seed==s&&x==a&&z==b;}
    }
    private final AtomicReferenceArray<Entry> slots=new AtomicReferenceArray<>(CAP);
    private final AtomicLong hits=new AtomicLong(), misses=new AtomicLong(), bypass=new AtomicLong(), shadows=new AtomicLong(), evictions=new AtomicLong();
    private static final AtomicBoolean modeWitness=new AtomicBoolean();
    static SparseVerifyMirror712 create(){
        if(TRACE&&modeWitness.compareAndSet(false,true))System.out.println("P121_STAGE712_MODE enabled="+ENABLED+" trace=true");
        return ENABLED?new SparseVerifyMirror712():null;
    }
    static int slot(long seed,int x,int z){
        long v=seed^Long.rotateLeft(((long)x<<32)|(z&0xffffffffL),27);v^=v>>>33;v*=0xff51afd7ed558ccdL;v^=v>>>33;v*=0xc4ceb9fe1a85ec53L;v^=v>>>33;return (int)v&(CAP-1);
    }
    static void publish(Set<ChunkPos> result,SparseVerifyMirror712 m,long seed,int x,int z){
        if(m==null)return;
        Objects.requireNonNull(result);
        int i=slot(seed,x,z);Entry prior=m.slots.get(i);
        // Existing native LRU hit already published the same sealed reference. No extra allocation.
        if(prior!=null&&prior.matches(seed,x,z)&&prior.value==result)return;
        m.slots.set(i,new Entry(seed,x,z,result));
    }
    static void invalidate(SparseVerifyMirror712 m,long seed,int x,int z){
        if(m==null)return;
        int i=slot(seed,x,z);Entry prior=m.slots.get(i);
        if(prior!=null&&prior.matches(seed,x,z)&&m.slots.compareAndSet(i,prior,null))m.evictions.incrementAndGet();
    }
    Set<ChunkPos> find(long seed,int x,int z){
        Entry k=slots.get(slot(seed,x,z));return k!=null&&k.matches(seed,x,z)?k.value:null;
    }
    static Set<ChunkPos> lookupOrNative(P121SparseReach owner,long seed,int x,int z,SparseVerifyMirror712 m) {
        if(m==null)return owner.target(seed,x,z);
        var hit=m.find(seed,x,z);
        if(hit==null){m.misses.incrementAndGet();return owner.target(seed,x,z);}
        long n=m.hits.incrementAndGet();
        // Sparse exact shadow only first 64 actual hits, then 1 per 65536. Timed bypass excludes all shadows.
        if(TRACE&&(n<=64||(n&65535L)==0)){
            var reference=owner.target(seed,x,z);
            if(!hit.equals(reference)||!new ArrayList<>(hit).equals(new ArrayList<>(reference)))throw new IllegalStateException("Stage712 sealed native sparse proof mismatch");
            m.shadows.incrementAndGet();
        }else{
            long b=m.bypass.incrementAndGet();
            if(TRACE&&(b<=8||(b&1023L)==0))System.out.println("P121_STAGE712_BYPASS n="+b+" hits="+m.hits.get()+" misses="+m.misses.get()+" shadows="+m.shadows.get()+" evicted="+m.evictions.get()+" seed="+seed+" x="+x+" z="+z+" thread="+Thread.currentThread().getName()+" atMs="+System.currentTimeMillis());
        }
        // Existing verifyTarget still performs its original membership test and exception.
        return hit;
    }
}
