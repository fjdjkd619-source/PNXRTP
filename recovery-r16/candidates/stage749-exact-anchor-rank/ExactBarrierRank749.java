package org.powernukkitx.level.generator;

import org.powernukkitx.Player;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import java.lang.ref.WeakReference;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.locks.ReentrantLock;

/** Cloud-only rank hint. Does not register, wake, run, complete, save or change a dependency. */
final class ExactBarrierRank749 {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.stage749.anchorRank");
    private static final boolean TRACE=Boolean.getBoolean("pnxterra.stage749.anchorRankTrace");
    private static final boolean FIXTURE=(ENABLED||TRACE)&&fixture();
    private static final int CAP=16384, MIN_DEFERRALS=8, MAX_LOGS=128;
    private static final long MIN_AGE=10_000_000_000L;
    private static final AtomicInteger LOGS=new AtomicInteger();
    private static final ThreadLocal<Decision> DECISION=new ThreadLocal<>();
    private record Decision(WeakReference<Object> candidate,WeakReference<Object> request,String text){}
    private record Root(long key,Chunk physical){}
    private record Answer(Object barrier,CompletableFuture<?> ready,Set<Long> keys){}
    private record Fields(Field request,Field chunk,Field state,Field x,Field z,Field born,Field deferrals){}
    private record Eligible(Object candidate,Object request,Chunk chunk,long key,long born,int deferrals,int index){}
    private static final ClassValue<Fields> CANDIDATE=new ClassValue<>(){
        protected Fields computeValue(Class<?> c){
            try{
                require(c.getName().equals("org.powernukkitx.level.generator.ChunkGenerationManager$Candidate"));
                Field request=f(c,"request"),chunk=f(c,"chunk");Class<?> q=request.getType();
                return new Fields(request,chunk,f(q,"state"),f(q,"chunkX"),f(q,"chunkZ"),f(q,"createdNanos"),f(q,"deferrals"));
            }catch(ReflectiveOperationException e){throw new IllegalStateException(e);}
        }
    };
    private static final ClassValue<AdapterFields> ADAPTER=new ClassValue<>(){
        protected AdapterFields computeValue(Class<?> c){
            try{return new AdapterFields(c);}catch(ReflectiveOperationException e){throw new IllegalStateException(e);}
        }
    };
    private static void require(boolean x){if(!x)throw new IllegalStateException("Stage749 exact binding");}
    private static Field f(Class<?> c,String n)throws ReflectiveOperationException{Field q=c.getDeclaredField(n);q.setAccessible(true);return q;}
    private static boolean fixture(){
        try{
            Path root=Path.of(".").toRealPath();
            return root.getParent().getFileName().toString().equals("build705")
                &&Set.of("paired-off","paired-on").contains(root.getFileName().toString())
                &&marker(root,".pnxterra-stage695-cloud-test","PNXRTP-STAGE695-CLOUD-TEST-v1")
                &&marker(root,".pnxterra-local-protocol-fixture","pnxterra-local-protocol-fixture-v1")
                &&!Files.exists(root.resolve("start.sh"))&&!Files.exists(root.resolve("NEXUZ-root-start.sh"))
                &&Boolean.getBoolean("pnxterra.nearHoleFocus");
        }catch(Exception e){return false;}
    }
    private static boolean marker(Path root,String file,String label)throws Exception{
        Path p=root.resolve(file);return Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.readString(p).equals(label+"\n"+root+"\n");
    }
    private static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
    private static int x(long k){return (int)(k>>32);}
    private static int z(long k){return (int)k;}
    private static long dist(long a,long b){return Math.max(Math.abs((long)x(a)-x(b)),Math.abs((long)z(a)-z(b)));}
    static int replaceSlot(int limit,long opportunity){
        for(int i=limit-1;i>=0;i--)if(((opportunity+i)&7)!=7)return i;
        return -1;
    }
    static void swap(List<?> l,int slot,int old){Collections.swap(l,slot,old);}
    static void begin(){if(FIXTURE&&TRACE)DECISION.remove();}
    private static Chunk physical(Level level,long k,int state){
        var c=level.getPhysicalChunkIfLoaded(x(k),z(k));
        if(c instanceof Chunk q&&!q.isDiscarded()&&q.getGenerationState().getNativeId()==state)return q;
        return null;
    }
    private static Root root(Level level,ScopedViewReadinessPriority.Snapshot snap,long target){
        // No wider search: only existing snapshot roots adjacent to target AND within
        // live connected player radius 1. At most 2 connected players as existing focus.
        long[] centers=new long[2];int count=0,connected=0;
        for(Player p:level.getPlayers().values()){
            if(!p.isConnected())continue;
            if(++connected>2)return null;
            if(!p.spawned)continue;
            centers[count++]=key(p.getChunkX(),p.getChunkZ());
        }
        if(count==0)return null;
        long best=0;Chunk selected=null;
        for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
            if(dx==0&&dz==0)continue;
            Long k=NearHolePriority.offset(target,dx,dz);
            if(k==null||!snap.roots().contains(k)||!level.isChunkViewRetained(k))continue;
            boolean nearby=false;for(int i=0;i<count;i++)if(dist(k,centers[i])<=1){nearby=true;break;}
            if(!nearby)continue;
            Chunk q=physical(level,k,8);
            if(q!=null&&(selected==null||Long.compare(k,best)<0)){best=k;selected=q;}
        }
        return selected==null?null:new Root(best,selected);
    }
    private static Eligible candidate(Object c,int index,long now)throws ReflectiveOperationException{
        Fields f=CANDIDATE.get(c.getClass());Object q=f.request.get(c);
        if(f.state.get(q)!=ChunkGenerationState.NEEDS_GENERATION)return null;
        int def=f.deferrals.getInt(q);long born=f.born.getLong(q);
        if(def<MIN_DEFERRALS||now-born<MIN_AGE)return null;
        Chunk ch=(Chunk)f.chunk.get(c);
        if(ch.isDiscarded()||ch.getGenerationState()!=ChunkGenerationState.NEEDS_GENERATION)return null;
        return new Eligible(c,q,ch,key(f.x.getInt(q),f.z.getInt(q)),born,def,index);
    }

    /** Existing refill's already-validated candidate list; no queue lock held here.
     * Retain all fairness positions and change only one ordinary priority slot.
     * Candidate originally outside budget; existing request removal/CAS/launch still owns it.
     */
    static List<?> choose(List<?> ordered,ScopedViewReadinessPriority.Snapshot snap,Level level,ReentrantLock queueLock,long opportunity,int limit){
        if(!FIXTURE||queueLock.isHeldByCurrentThread()||ordered.getClass()!=ArrayList.class||ordered.size()>CAP||limit<=0||limit>=ordered.size()||snap.empty()||level.isClosing())return ordered;
        int slot=replaceSlot(limit,opportunity);if(slot<0)return ordered;
        try{
            long now=System.nanoTime();boolean any=false;
            for(int i=limit;i<ordered.size();i++)if(candidate(ordered.get(i),i,now)!=null){any=true;break;}
            if(!any)return ordered;
            long target=snap.focus();Chunk targetChunk=physical(level,target,5);
            if(targetChunk==null)return ordered;
            Root root=root(level,snap,target);if(root==null)return ordered;
            Object gen=level.getGenerator();
            AdapterFields a=ADAPTER.get(gen.getClass());
            Object runtime=a.generatorRuntime.get(gen);if(runtime==null)return ordered;
            Object scheduler=a.runtimeScheduler.get(runtime);if(scheduler==null)return ordered;
            if(a.runtimeLevel.get(runtime)!=level)return ordered;
            ReentrantLock lock=(ReentrantLock)a.lock.get(scheduler);
            if(lock.isHeldByCurrentThread()||!lock.tryLock())return ordered;
            Answer snap1;
            try{
                if(!a.owned(gen,runtime,scheduler,level))return ordered;
                snap1=a.copy(scheduler,target);
            }finally{lock.unlock();}
            if(snap1==null||snap1.keys.isEmpty())return ordered;
            Eligible best=null;
            for(int i=limit;i<ordered.size();i++){
                Eligible q=candidate(ordered.get(i),i,now);
                if(q==null||!snap1.keys.contains(q.key))continue;
                if(best==null||q.born<best.born||(q.born==best.born&&q.index<best.index))best=q;
            }
            if(best==null)return ordered;
            // Physical/level checks always OUTSIDE adapter lock.
            if(!current(level,gen,runtime,scheduler,a,root,target,targetChunk,best,snap1.ready))return ordered;
            // Revalidate same target object and still unfinished exact accepted anchor under tryLock.
            if(!lock.tryLock())return ordered;
            boolean valid;
            try{
                if(!a.owned(gen,runtime,scheduler,level))return ordered;
                Answer again=a.copy(scheduler,target);
                valid=again!=null&&again.barrier==snap1.barrier&&again.keys.contains(best.key);
            }finally{lock.unlock();}
            if(!valid||!current(level,gen,runtime,scheduler,a,root,target,targetChunk,best,snap1.ready))return ordered;
            if(TRACE){
                String t="enabled="+ENABLED+" target="+x(target)+","+z(target)+" root="+x(root.key)+","+z(root.key)+
                   " anchor="+x(best.key)+","+z(best.key)+" from="+best.index+" slot="+slot+" limit="+limit+
                   " opportunity="+opportunity+" ageMs="+((now-best.born)/1_000_000L)+" priorDeferrals="+best.deferrals+
                   " requestIdentity="+System.identityHashCode(best.request)+" chosenWallMs="+System.currentTimeMillis()+" nativeQueueUnlocked=true exactBarrier=true";
                DECISION.set(new Decision(new WeakReference<>(best.candidate),new WeakReference<>(best.request),t));
            }
            if(ENABLED)swap(ordered,slot,best.index);
        }catch(ReflectiveOperationException|RuntimeException e){
            // Any mismatch declines hint; never changes readiness, fail or retry. No log spam.
            if(TRACE&&LOGS.getAndIncrement()<MAX_LOGS)System.out.println("P121_STAGE749_BIND_DECLINED type="+e.getClass().getSimpleName());
        }
        return ordered;
    }
    private static boolean current(Level l,Object g,Object r,Object sc,AdapterFields a,Root root,long target,Chunk tc,Eligible best,CompletableFuture<?> ready)throws ReflectiveOperationException{
        return !l.isClosing()&&l.getGenerator()==g&&a.generatorRuntime.get(g)==r&&a.runtimeScheduler.get(r)==sc&&a.runtimeLevel.get(r)==l
            &&!a.runtimeShutdown.getBoolean(r)&&!a.schedulerClosed.getBoolean(sc)&&a.schedulerFailure.get(sc)==null&&!ready.isDone()
            &&l.isChunkViewRetained(root.key)&&physical(l,root.key,8)==root.physical&&physical(l,target,5)==tc
            &&physical(l,best.key,0)==best.chunk;
    }
    static void launched(Object c,boolean success){
        if(!FIXTURE||!TRACE)return;Decision d=DECISION.get();
        if(d!=null&&d.candidate.get()==c){emit(d,"launch",success);DECISION.remove();}
    }
    static void deferred(Object q){
        if(!FIXTURE||!TRACE)return;Decision d=DECISION.get();
        if(d!=null&&d.request.get()==q){emit(d,"defer",true);DECISION.remove();}
    }
    private static void emit(Decision d,String result,boolean success){
        if(LOGS.getAndIncrement()<MAX_LOGS)System.out.println("P121_STAGE749_RANK "+d.text+" action="+result+" success="+success+" wallMs="+System.currentTimeMillis());
    }
    private static final class AdapterFields {
        final Field generatorRuntime,runtimeScheduler,runtimeLevel,runtimeShutdown,schedulerClosed,schedulerFailure,lock,targets,requested,submitting,sessions;
        final Field barrierTarget,barrierEnvelope,barrierCompleted,barrierCount,barrierReady,envelopeSize,envelopeSparse;
        final Constructor<?> coord;final Method x,z;final Class<?> posClass,barrierClass,envelopeClass;
        AdapterFields(Class<?> gc)throws ReflectiveOperationException{
            require(gc.getName().equals("org.powernukkitx.terra.TerraGenerator"));
            ClassLoader cl=gc.getClassLoader();
            generatorRuntime=f(gc,"journalRuntime");Class<?> rt=generatorRuntime.getType();
            require(rt.getName().equals("org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime"));
            runtimeScheduler=f(rt,"scheduler");runtimeLevel=f(rt,"level");runtimeShutdown=f(rt,"shutdownStarted");
            Class<?> sc=runtimeScheduler.getType();require(sc.getName().equals("org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler"));
            require(rt.getClassLoader()==cl&&sc.getClassLoader()==cl);
            schedulerClosed=f(sc,"closed");schedulerFailure=f(sc,"journalFailure");lock=f(sc,"lock");
            targets=f(sc,"targets");requested=f(sc,"requestedAnchors");submitting=f(sc,"submittingAnchors");sessions=f(sc,"sessions");
            barrierClass=Class.forName(sc.getName()+"$TargetBarrier",false,cl);
            envelopeClass=Class.forName(sc.getName()+"$AnchorEnvelope",false,cl);
            barrierTarget=f(barrierClass,"target");barrierEnvelope=f(barrierClass,"envelope");barrierCompleted=f(barrierClass,"completedAnchors");
            barrierCount=f(barrierClass,"completedCount");barrierReady=f(barrierClass,"ready");
            envelopeSize=f(envelopeClass,"size");envelopeSparse=f(envelopeClass,"sparse");
            posClass=Class.forName("org.powernukkitx.terra.crosschunk.journal.ChunkPos",false,cl);
            coord=posClass.getConstructor(int.class,int.class);x=posClass.getMethod("x");z=posClass.getMethod("z");
            require(barrierClass.getClassLoader()==cl&&envelopeClass.getClassLoader()==cl&&posClass.getClassLoader()==cl);
        }
        boolean owned(Object gen,Object rt,Object sc,Level level)throws ReflectiveOperationException{
            return generatorRuntime.get(gen)==rt&&runtimeScheduler.get(rt)==sc&&runtimeLevel.get(rt)==level
                &&!runtimeShutdown.getBoolean(rt)&&!schedulerClosed.getBoolean(sc)&&schedulerFailure.get(sc)==null;
        }
        long position(Object o)throws ReflectiveOperationException{
            require(o!=null&&o.getClass()==posClass);
            return key((Integer)x.invoke(o),(Integer)z.invoke(o));
        }
        /** Only immutable key access and existing scheduler-owned state under its tryLock.
         * No level, queue, journal or async callbacks under this lock. */
        Answer copy(Object sc,long target)throws ReflectiveOperationException{
            Object key=coord.newInstance(ExactBarrierRank749.x(target),ExactBarrierRank749.z(target));
            Object t=((Map<?,?>)targets.get(sc)).get(key);
            if(t==null)return null;
            require(t.getClass()==barrierClass&&position(barrierTarget.get(t))==target);
            CompletableFuture<?> ready=(CompletableFuture<?>)barrierReady.get(t);
            if(ready.isDone())return null;
            Object env=barrierEnvelope.get(t);require(env.getClass()==envelopeClass);
            int size=envelopeSize.getInt(env),complete=barrierCount.getInt(t);
            if(size<=0||size>128||complete<0||complete>=size||size-complete>64)return null;
            BitSet done=(BitSet)barrierCompleted.get(t);
            require(done.cardinality()==complete&&done.length()<=size);
            List<?> actual=(List<?>)envelopeSparse.get(env);
            if(actual==null)return null;require(actual.size()==size);
            Set<?> req=(Set<?>)requested.get(sc);Map<?,?> sub=(Map<?,?>)submitting.get(sc),ses=(Map<?,?>)sessions.get(sc);
            Set<Long> accepted=new HashSet<>(),unique=new HashSet<>();
            for(int i=0;i<size;i++){
                Object p=actual.get(i);long k=position(p);require(unique.add(k));
                if(!done.get(i)&&req.contains(p)&&!sub.containsKey(p)&&!ses.containsKey(p))accepted.add(k);
            }
            return new Answer(t,ready,Set.copyOf(accepted));
        }
    }
}
