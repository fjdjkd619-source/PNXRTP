package org.powernukkitx.level.generator;

import java.lang.ref.WeakReference;
import java.util.*;
import java.util.concurrent.atomic.*;
import org.powernukkitx.level.format.Chunk;

/** Bounded proof from actual priority score to actual post-CAS submit.
 * No object references retained after current refill except weak Plan references. */
public final class SavedStoragePriorityTrace {
    private static final AtomicBoolean EFFECTIVE=new AtomicBoolean();
    private static final AtomicLong COUNT=new AtomicLong();
    private static final AtomicLong STATE0=new AtomicLong();
    private static final int CAP=2048,PLAN_CAP=64;
    private static final ThreadLocal<Map<Long,SavedStoragePriority.Hint>> HINTS=ThreadLocal.withInitial(HashMap::new);
    private static final ThreadLocal<Map<Long,Integer>> SCORES=ThreadLocal.withInitial(HashMap::new);
    private static final ThreadLocal<ArrayList<WeakReference<Object>>> PLAN=ThreadLocal.withInitial(ArrayList::new);
    private static final ThreadLocal<ArrayList<Boolean>> OLDEST=ThreadLocal.withInitial(ArrayList::new);
    private static final ThreadLocal<Boolean> INTERLEAVED=ThreadLocal.withInitial(()->false);
    private SavedStoragePriorityTrace(){}
    public static void reset(){
        if(SavedStoragePriority.TRACE&&EFFECTIVE.compareAndSet(false,true))
            SavedStoragePriority.emit("P121_SAVED_STORAGE_EFFECTIVE enabled="+SavedStoragePriority.ENABLED);
        HINTS.get().clear();SCORES.get().clear();PLAN.get().clear();OLDEST.get().clear();INTERLEAVED.set(false);
    }
    static int score(ScopedViewReadinessPriority.Snapshot snap,int state,int x,int z,int radius){
        int value=snap.score(state,x,z,radius);
        if(SavedStoragePriority.TRACE&&state==0){
            long k=ScopedViewReadinessPriority.key(x,z);
            var h=snap.saved().get(k);
            long count=STATE0.incrementAndGet();
            // The score call itself witnesses a real actual pending state0 candidate.
            // No provider lookup or hint admission is added in this diagnostic path.
            if(count<=16||(count&(count-1))==0)SavedStoragePriority.emit(
                "P121_SAVED_STORAGE_SCORE0 n="+count+" roots="+snap.roots().size()+
                " root="+snap.roots().contains(k)+" closure="+snap.closure().contains(k)+
                " login="+snap.login().contains(k)+" hint="+(h!=null));

            if(h!=null&&SavedStoragePriority.fresh(h,System.nanoTime())){
                HINTS.get().put(k,h);SCORES.get().put(k,value);
            }
        }
        return value;
    }
    static <T> List<T> interleave(List<T> preferred,List<T> oldest,long start,int slots){
        List<T> result=ScopedViewReadinessPriority.interleave(preferred,oldest,start,slots);
        if(!HINTS.get().isEmpty()){
            INTERLEAVED.set(true);
            if(slots>PLAN_CAP)SavedStoragePriority.emit("P121_SAVED_STORAGE_PLAN_CAPPED");
            for(int i=0;i<Math.min(slots,PLAN_CAP);i++){
                PLAN.get().add(new WeakReference<Object>(result.get(i)));OLDEST.get().add(((start+i)&7)==7);
            }
        }
        return result;
    }
    public static void submit(Object candidate,Chunk c,ChunkGenerationTask task){
        if(!SavedStoragePriority.TRACE||task.stableState().getNativeId()!=0||c.isDiscarded()||c.isStorageResolved())return;
        long key=ScopedViewReadinessPriority.key(c.getX(),c.getZ());
        var h=HINTS.get().get(key);long now=System.nanoTime();
        if(h==null||h.identity()!=System.identityHashCode(c)||!SavedStoragePriority.fresh(h,now))return;
        String lane=INTERLEAVED.get()?"overflow":"ordinary";int slot=-1;
        for(int i=0;i<PLAN.get().size();i++)if(PLAN.get().get(i).get()==candidate){
            lane=OLDEST.get().get(i)?"oldest":"preferred";slot=i;break;
        }
        long n=COUNT.incrementAndGet();
        if(n<=CAP)SavedStoragePriority.emit("P121_SAVED_STORAGE_SUBMIT n="+n+" enabled="+SavedStoragePriority.ENABLED+
            " x="+c.getX()+" z="+c.getZ()+" id="+h.identity()+" tier="+h.score()+" score="+SCORES.get().get(key)+
            " lane="+lane+" slot="+slot+" ns="+now+" ageNs="+(now-h.sampledAt())+" probeNs="+h.probeNs());
        else if(n==CAP+1)SavedStoragePriority.emit("P121_SAVED_STORAGE_SUBMIT_CAPPED");
    }
}
