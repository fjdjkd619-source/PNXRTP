package org.powernukkitx.level.generator;

import java.lang.ref.WeakReference;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.atomic.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;

/** Fixture-only ordering of actual unresolved state0 near initial login.
 * No disk lookup, acquisition, readiness/publication mutation or inference
 * that unresolved storage is persisted. */
public final class UnresolvedLoginPriority {
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.unresolvedLoginPriority");
    static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.unresolvedLoginPriorityTrace");
    static final int RANK=21,HINT_CAP=96,PLAN_CAP=64,SUBMIT_CAP=2048;
    static final long TTL_NS=250_000_000L;
    private static final AtomicBoolean EFFECTIVE=new AtomicBoolean();
    private static final AtomicLong SCORE_COUNT=new AtomicLong(),SUBMIT_COUNT=new AtomicLong();
    private record Hint(WeakReference<Chunk> identity,int base,int score,long at){}
    private static final ThreadLocal<Map<Long,Hint>> HINTS=ThreadLocal.withInitial(HashMap::new);
    private static final ThreadLocal<ArrayList<WeakReference<Object>>> PLAN=ThreadLocal.withInitial(ArrayList::new);
    private static final ThreadLocal<ArrayList<Boolean>> OLDEST=ThreadLocal.withInitial(ArrayList::new);
    private static final ThreadLocal<Boolean> INTERLEAVED=ThreadLocal.withInitial(()->false);
    private UnresolvedLoginPriority(){}
    static void emit(String line){byte[] b=(line+"\n").getBytes(StandardCharsets.UTF_8);System.out.write(b,0,b.length);}
    public static void reset(){
        if(TRACE&&EFFECTIVE.compareAndSet(false,true))emit("P121_UNRESOLVED_LOGIN_EFFECTIVE enabled="+ENABLED);
        HINTS.get().clear();PLAN.get().clear();OLDEST.get().clear();INTERLEAVED.set(false);
    }
    static boolean eligible(int state,int base,boolean closure,boolean retained,boolean current,
                            boolean pending,boolean provider,boolean joining){
        return state==0&&base>RANK&&closure&&retained&&current&&pending&&provider&&joining;
    }
    static int rank(boolean eligible,int base,boolean enabled){return enabled&&eligible?Math.min(base,RANK):base;}
    static boolean nearJoining(Level level,long key){
        int connected=0;
        for(var player:level.getPlayers().values())if(player.isConnected()){
            long center=ScopedViewReadinessPriority.key(player.getChunkX(),player.getChunkZ());
            if(!player.spawned&&ScopedViewReadinessPriority.distance(key,center)<=2)return true;
            if(++connected>=2)break;
        }
        return false;
    }
    static int score(ScopedViewReadinessPriority.Snapshot snap,int state,int x,int z,int radius,Level level){
        int base=snap.score(state,x,z,radius);
        if(!TRACE&&!ENABLED)return base;
        long key=ScopedViewReadinessPriority.key(x,z);
        var hints=HINTS.get(); // cleared for each exact refill including early returns
        if(state!=0||base<=RANK||snap.empty()||!snap.closure().contains(key)||level.isClosing())return base;
        // Already-resolved or non-retained coordinates are not candidates.
        // This is a loaded-map lookup on the actual pending score path, not IO.
        boolean retained=level.isChunkViewRetained(key);
        var raw=retained?level.getPhysicalChunkIfLoaded(x,z):null;
        Chunk c=raw instanceof Chunk chunk?chunk:null;
        boolean current=c!=null&&!c.isDiscarded();
        boolean pending=current&&!c.isStorageResolved()&&c.getGenerationState().getNativeId()==0;
        boolean provider=pending&&c.getProvider() instanceof LevelDBProvider;
        boolean joining=provider&&nearJoining(level,key);
        boolean admitted=eligible(state,base,true,retained,current,pending,provider,joining);
        if(admitted&&hints.size()>=HINT_CAP&&!hints.containsKey(key)){
            if(TRACE)emit("P121_UNRESOLVED_LOGIN_HINT_CAPPED");
            admitted=false;
        }
        int value=rank(admitted,base,ENABLED);
        if(admitted){
            hints.put(key,new Hint(new WeakReference<>(c),base,value,System.nanoTime()));
        }else hints.remove(key);
        if(TRACE){
            long n=SCORE_COUNT.incrementAndGet();
            if(n<=16||(n&(n-1))==0||admitted&&n<=256)emit("P121_UNRESOLVED_LOGIN_SCORE n="+n+" enabled="+ENABLED+
                " base="+base+" score="+value+" retained="+retained+" current="+current+
                " pending="+pending+" provider="+provider+" joining="+joining+" eligible="+admitted);
        }
        return value;
    }
    static <T> List<T> interleave(List<T> preferred,List<T> oldest,long start,int slots){
        List<T> result=ScopedViewReadinessPriority.interleave(preferred,oldest,start,slots);
        if(!HINTS.get().isEmpty()){
            INTERLEAVED.set(true);
            if(slots>PLAN_CAP&&TRACE)emit("P121_UNRESOLVED_LOGIN_PLAN_CAPPED");
            for(int i=0;i<Math.min(slots,PLAN_CAP);i++){
                PLAN.get().add(new WeakReference<Object>(result.get(i)));OLDEST.get().add(((start+i)&7)==7);
            }
        }
        return result;
    }
    public static void submit(Object candidate,Chunk c,ChunkGenerationTask task,Level level){
        if(!TRACE||task.stableState().getNativeId()!=0||c.isDiscarded()||c.isStorageResolved()
                ||c.getGenerationState().getNativeId()!=1||level.isClosing())return;
        long key=ScopedViewReadinessPriority.key(c.getX(),c.getZ());
        Hint hint=HINTS.get().get(key);long now=System.nanoTime();
        if(hint==null||hint.identity().get()!=c||now-hint.at()<0||now-hint.at()>TTL_NS||
                !level.isChunkViewRetained(key)||level.getPhysicalChunkIfLoaded(c.getX(),c.getZ())!=c||
                !(c.getProvider() instanceof LevelDBProvider)||!nearJoining(level,key))return;
        String lane=INTERLEAVED.get()?"overflow":"ordinary";int slot=-1;
        for(int i=0;i<PLAN.get().size();i++)if(PLAN.get().get(i).get()==candidate){
            lane=OLDEST.get().get(i)?"oldest":"preferred";slot=i;break;
        }
        long n=SUBMIT_COUNT.incrementAndGet();
        if(n<=SUBMIT_CAP)emit("P121_UNRESOLVED_LOGIN_SUBMIT n="+n+" enabled="+ENABLED+" x="+c.getX()+" z="+c.getZ()+
            " id="+System.identityHashCode(c)+" base="+hint.base()+" score="+hint.score()+" lane="+lane+" slot="+slot+
            " ns="+now+" ageNs="+(now-hint.at()));
        else if(n==SUBMIT_CAP+1)emit("P121_UNRESOLVED_LOGIN_SUBMIT_CAPPED");
    }
}
