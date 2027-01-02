package org.powernukkitx.level.generator;

import it.unimi.dsi.fastutil.longs.Long2IntOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import org.powernukkitx.Player;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import java.lang.ref.WeakReference;
import java.lang.reflect.Field;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.*;
import java.util.concurrent.locks.ReentrantLock;

/** Cloud fixture only. Adds diagnostic observations; never changes native readiness, rank,
 * requests, flags, wakeups, slots, persistence, or any engine-owned object. */
public final class EarlyBarrierEvent760 {
    private static final String P="org.powernukkitx.level.PlayerChunkManager";
    private static final String C="org.powernukkitx.level.generator.ChunkGenerationManager";
    private static final String S="org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler";
    private static final String T="org.powernukkitx.terra.TerraGenerator";
    private static final String R="org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime";
    private static final int COMPLETE=11, POOL_CAP=8, MAX_CANDIDATES=16384;
    private static final long OWNER_TTL=750_000_000L, EVENT_TTL=2_500_000_000L, ATTEMPT_SPACING=200_000_000L;
    // No marker I/O, reflection binding, class lookup or output in class initialization.
    private static final AtomicBoolean INIT=new AtomicBoolean();
    private static final AtomicReferenceArray<Window> OWNERS=new AtomicReferenceArray<>(2);
    private static final AtomicReferenceArray<Adapter> ADAPTERS=new AtomicReferenceArray<>(3);
    private static final AtomicReference<Pending> PENDING=new AtomicReference<>();
    private static final AtomicReference<Event> EVENT=new AtomicReference<>();
    private static final AtomicInteger PRE_MOTION_USED=new AtomicInteger(), MOTION_USED=new AtomicInteger();
    private static final AtomicLong NEXT_MOTION_CHECK=new AtomicLong();
    private static volatile boolean nativeLayout,motionMarkerArmed;
    private static final ThreadLocal<Observation> OBS=new ThreadLocal<>();
    private static volatile boolean active;
    private static volatile Native n;
    private static volatile String disabledReason;
    private static volatile Path fixtureRoot;
    private EarlyBarrierEvent760(){}

    private static final String FROZEN_CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02";
    /** Exact separate build-link and native strict layout guards. Native keeps the original
     * root core identity and executes only the local overlay in engine/. No symlink alias,
     * no generic parent or launch path. The native driver pins file bytes before and after. */
    static Path fixtureExecutable(Path root,boolean flag) {
        if(!flag)return null;
        try{
            if(Files.isSymbolicLink(root))return null;
            root=root.toRealPath();
            if(root.getParent()==null||!Set.of("paired-off","paired-on").contains(root.getFileName().toString())
                ||!marker(root,".pnxterra-stage695-cloud-test","PNXRTP-STAGE695-CLOUD-TEST-v1")
                ||!marker(root,".pnxterra-local-protocol-fixture","pnxterra-local-protocol-fixture-v1")
                ||Files.exists(root.resolve("start.sh"),LinkOption.NOFOLLOW_LINKS)
                ||Files.exists(root.resolve("NEXUZ-root-start.sh"),LinkOption.NOFOLLOW_LINKS))return null;
            String parent=root.getParent().getFileName().toString();
            Path original=root.resolve("powernukkitx.jar"),engine=root.resolve("engine"),executable=engine.resolve("powernukkitx.jar");
            Path buildLink=root.resolve(".pnxterra-stage760-build-link"),nativeMarker=root.resolve(".pnxterra-stage760-native");
            if(!Files.isRegularFile(original,LinkOption.NOFOLLOW_LINKS))return null;
            if(parent.equals("build760")
                &&marker(root,".pnxterra-stage760-build-link","PNXRTP-STAGE760-BUILD-LINK-v1")
                &&!Files.exists(nativeMarker,LinkOption.NOFOLLOW_LINKS)
                &&!Files.exists(engine,LinkOption.NOFOLLOW_LINKS))return original;
            Path bench=root.resolve(".pnxterra-nexuz-bench");
            if(parent.equals("build705")
                &&Files.isRegularFile(nativeMarker,LinkOption.NOFOLLOW_LINKS)
                &&Files.readString(nativeMarker).equals("PNXRTP-STAGE760-NATIVE-v1\n"+root+"\n"+FROZEN_CORE+"\n")
                &&!Files.exists(buildLink,LinkOption.NOFOLLOW_LINKS)
                &&Files.isRegularFile(bench,LinkOption.NOFOLLOW_LINKS)
                &&Files.readString(bench).equals("PNXRTP-NEXUZ-BENCH-v1\n")
                &&Files.isDirectory(engine,LinkOption.NOFOLLOW_LINKS)
                &&Files.isRegularFile(executable,LinkOption.NOFOLLOW_LINKS)
                &&!Files.isSameFile(original,executable))return executable;
            return null;
        }catch(Exception e){return null;}
    }
    static boolean fixture(Path root,boolean flag){return fixtureExecutable(root,flag)!=null;}
    private static boolean marker(Path root,String file,String label)throws Exception{
        Path p=root.resolve(file);
        return Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)
            &&Files.readString(p).equals(label+"\n"+root+"\n");
    }
    private static void disable(Throwable e){
        active=false; disabledReason=e.getClass().getName();
    }
    static boolean activeForContract(){return active;}
    static boolean motionPool(boolean armed,boolean spawned){return armed&&spawned;}
    static boolean quotaAvailable(boolean moving,int pre,int motion){return (moving?motion:pre)<POOL_CAP;}
    private static boolean allUsed(){return PRE_MOTION_USED.get()>=POOL_CAP&&MOTION_USED.get()>=POOL_CAP;}
    private static boolean available(boolean moving){return quotaAvailable(moving,PRE_MOTION_USED.get(),MOTION_USED.get());}
    private static boolean reserve(boolean moving){
        AtomicInteger q=moving?MOTION_USED:PRE_MOTION_USED;
        for(int i=0;i<2;i++){int v=q.get();if(v>=POOL_CAP)return false;if(q.compareAndSet(v,v+1))return true;}
        return false;
    }
    static boolean motionMarker(Path root){
        try{Path p=root.resolve(".begin-native-motion");return Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)
                &&Files.size(p)=="ordinary native survival steps; no teleport\n".length()&&Files.readString(p).equals("ordinary native survival steps; no teleport\n");}
        catch(Exception e){return false;}
    }
    private static void pollMotionMarker(){
        if(!nativeLayout||motionMarkerArmed||fixtureRoot==null)return;
        long now=System.nanoTime(),next=NEXT_MOTION_CHECK.get();
        if((next==0||now-next>=0)&&NEXT_MOTION_CHECK.compareAndSet(next,now+250_000_000L)&&motionMarker(fixtureRoot))motionMarkerArmed=true;
    }
    public static void initialize(){
        // Injected only in the native manager constructor before publication; do not
        // run fixture marker I/O or native reflective binding under PCM/scheduler locks.
        try{
            if(!INIT.compareAndSet(false,true))return;
            if(!Boolean.getBoolean("pnxterra.stage760.earlyEvent")||!Boolean.getBoolean("pnxterra.nearHoleFocus"))return;
            Path root=Path.of(".").toRealPath();
            Path executable=fixtureExecutable(root,true);
            if(executable==null)return;
            require(source(EarlyBarrierEvent760.class).equals(executable.toRealPath()));
            fixtureRoot=root;
            nativeLayout=executable.getParent().equals(root.resolve("engine"));
            // Resolve helper value classes before any active hook under a native monitor.
            for(String suffix:List.of("Native","Window","OwnerRoot","Adapter","Pending","Event","Observation"))
                Class.forName(EarlyBarrierEvent760.class.getName()+"$"+suffix,true,EarlyBarrierEvent760.class.getClassLoader());
            n=new Native();
            active=true;
        }catch(Throwable e){disable(e);}
    }
    private static void require(boolean good){if(!good)throw new IllegalStateException("Stage760 exact binding");}
    private static Field f(Class<?> c,String name)throws ReflectiveOperationException{
        Field q=c.getDeclaredField(name);q.setAccessible(true);return q;
    }
    private static Path source(Class<?> c)throws Exception{
        return Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
    }
    private static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
    private static int x(long k){return (int)(k>>32);}
    private static int z(long k){return (int)k;}
    private static long dist(long a,long b){return Math.max(Math.abs((long)x(a)-x(b)),Math.abs((long)z(a)-z(b)));}
    static long[] rootKeys(LongOpenHashSet view,Long2IntOpenHashMap roles,LongOpenHashSet sent,int cx,int cz){
        long[] out=new long[9];int count=0;
        for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
            long xx=(long)cx+dx,zz=(long)cz+dz;
            if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
            long k=key((int)xx,(int)zz);
            // Missing role defaults COMPLETE, but missing serverView membership is NOT owned.
            if(view.contains(k)&&roles.getOrDefault(k,COMPLETE)==COMPLETE&&!sent.contains(k))out[count++]=k;
        }
        return Arrays.copyOf(out,count);
    }
    static boolean matchedToken(Map<?,?> submitting,Object anchor,Object token){return token!=null&&submitting.get(anchor)==token;}
    private record Window(WeakReference<Object> manager,WeakReference<Player> player,WeakReference<Level> level,
                          int cx,int cz,boolean spawned,int sentCount,int spawnThreshold,long captured,long[] roots){
        boolean has(long k){for(long q:roots)if(q==k)return true;return false;}
    }
    private static final class Native {
        final Class<?> pcm,candidate,request,manager;
        final Field player,view,roles,sent,connected,loggedIn,gamemode,chunkLoadCount,spawnThreshold;
        final Field managerLevel,queueLock,cRequest,cChunk,rState,rX,rZ,rBorn,rDef;
        Native()throws ReflectiveOperationException{
            ClassLoader l=EarlyBarrierEvent760.class.getClassLoader();
            pcm=Class.forName(P,false,l);manager=Class.forName(C,false,l);
            candidate=Class.forName(C+"$Candidate",false,l);request=Class.forName(C+"$GenerationRequest",false,l);
            player=f(pcm,"player");view=f(pcm,"serverViewChunks");roles=f(pcm,"scopedViewRoles");sent=f(pcm,"sentChunks");
            connected=f(Player.class,"connected");loggedIn=f(Player.class,"loggedIn");gamemode=f(Player.class,"gamemode");
            chunkLoadCount=f(Player.class,"chunkLoadCount");spawnThreshold=f(Player.class,"spawnThreshold");
            managerLevel=f(manager,"level");queueLock=f(manager,"generationQueueLock");
            cRequest=f(candidate,"request");cChunk=f(candidate,"chunk");
            rState=f(request,"state");rX=f(request,"chunkX");rZ=f(request,"chunkZ");rBorn=f(request,"createdNanos");rDef=f(request,"deferrals");
            require(player.getType()==Player.class&&managerLevel.getType()==Level.class&&cRequest.getType()==request
                &&view.getType()==LongOpenHashSet.class&&roles.getType()==Long2IntOpenHashMap.class&&sent.getType()==LongOpenHashSet.class
                &&connected.getType()==AtomicBoolean.class&&queueLock.getType()==ReentrantLock.class);
        }
        boolean connected(Player p)throws ReflectiveOperationException{return ((AtomicBoolean)connected.get(p)).get();}
    }

    /** Same symbolic Methodref is called first at PCM constructor return, before any monitor use.
     * mode0 resolves linkage only, mode1 invalidates diagnostic window before native mutation,
     * mode2 copies only PCM-owned sets and raw owner identity under the existing PCM monitor. */
    public static void owner(int mode,Object manager,int cx,int cz){
        if(mode==0||!active||(allUsed()&&EVENT.get()==null&&PENDING.get()==null))return;
        try{
            Native a=n;
            if(a==null||manager==null||manager.getClass()!=a.pcm||!Thread.holdsLock(manager))return;
            if(mode==1){
                for(int i=0;i<OWNERS.length();i++){Window w=OWNERS.get(i);if(w!=null&&w.manager.get()==manager)OWNERS.compareAndSet(i,w,null);}
                return;
            }
            if(mode!=2)return;
            Player p=(Player)a.player.get(manager);
            if(p==null||p.getClass()!=Player.class||p.level==null||!a.connected(p)||!a.loggedIn.getBoolean(p)||a.gamemode.getInt(p)!=0)return;
            long[] roots=rootKeys((LongOpenHashSet)a.view.get(manager),(Long2IntOpenHashMap)a.roles.get(manager),
                    (LongOpenHashSet)a.sent.get(manager),cx,cz);
            if(roots.length==0)return;
            long now=System.nanoTime();
            Window w=new Window(new WeakReference<>(manager),new WeakReference<>(p),new WeakReference<>(p.level),
                    cx,cz,p.spawned,a.chunkLoadCount.getInt(p),a.spawnThreshold.getInt(p),now,roots);
            // Two independent slots, no lock nesting and no read of other player mutable fields.
            for(int i=0;i<OWNERS.length();i++){
                Window old=OWNERS.get(i);
                if(old!=null&&old.manager.get()==manager){OWNERS.compareAndSet(i,old,w);return;}
            }
            for(int i=0;i<OWNERS.length();i++){
                Window old=OWNERS.get(i);
                if(old==null||old.manager.get()==null||now-old.captured>OWNER_TTL){
                    if(OWNERS.compareAndSet(i,old,w))return;
                }
            }
        }catch(Throwable e){disable(e);}
    }
    private record OwnerRoot(Window w,long root){}
    private static OwnerRoot root(Level l,long target,long now){
        for(int i=0;i<OWNERS.length();i++){
            Window w=OWNERS.get(i);
            if(w==null||w.level.get()!=l||w.manager.get()==null||w.player.get()==null||now-w.captured>OWNER_TTL)continue;
            for(long k:w.roots)if(k!=target&&dist(k,target)==1)return new OwnerRoot(w,k);
        }
        return null;
    }
    private static Window currentOwner(Window old,long root,long now){
        Object m=old.manager.get();Player p=old.player.get();Level l=old.level.get();
        if(m==null||p==null||l==null)return null;
        for(int i=0;i<OWNERS.length();i++){
            Window w=OWNERS.get(i);
            if(w!=null&&w.manager.get()==m&&w.player.get()==p&&w.level.get()==l&&w.cx==old.cx&&w.cz==old.cz&&w.spawned==old.spawned
                    &&now-w.captured<=OWNER_TTL&&w.has(root))return w;
        }
        return null;
    }

    private static final class Adapter {
        final WeakReference<Object> scheduler,runtime;
        final WeakReference<Level> level;
        final Class<?> sc,barrier,pos;
        final Field lock,targets,requested,submitting,sessions,closed,failure,runtimeLevel,runtimeScheduler,runtimeShutdown,generatorRuntime;
        final Field barrierTarget,barrierReady,barrierEnvelope,barrierCompleted,barrierCount,envelopeSparse,envelopeSize,posX,posZ;
        // ChunkPos is a record; exact coordinate fields cached, no method call under adapter lock.
        Adapter(Object s)throws Exception{
            sc=s.getClass();require(sc.getName().equals(S));
            ClassLoader cl=sc.getClassLoader();require(cl!=EarlyBarrierEvent760.class.getClassLoader());
            require(fixtureRoot!=null);
            Path plugins=fixtureRoot.resolve("plugins"),adapter=plugins.resolve("PNX-Terra-1.0.0.jar");
            require(Files.isDirectory(plugins,LinkOption.NOFOLLOW_LINKS)&&Files.isRegularFile(adapter,LinkOption.NOFOLLOW_LINKS)
                    &&source(sc).equals(adapter.toRealPath()));
            Object requester=f(sc,"requester").get(s);
            Class<?> rc=requester.getClass();require(rc.getName().equals(R+"$1")&&rc.getClassLoader()==cl);
            Object rt=f(rc,"this$0").get(requester);Level l=(Level)f(rc,"val$level").get(requester);
            Class<?> r=rt.getClass();require(r.getName().equals(R)&&r.getClassLoader()==cl&&l!=null);
            scheduler=new WeakReference<>(s);runtime=new WeakReference<>(rt);level=new WeakReference<>(l);
            lock=f(sc,"lock");targets=f(sc,"targets");requested=f(sc,"requestedAnchors");submitting=f(sc,"submittingAnchors");sessions=f(sc,"sessions");
            closed=f(sc,"closed");failure=f(sc,"journalFailure");
            runtimeLevel=f(r,"level");runtimeScheduler=f(r,"scheduler");runtimeShutdown=f(r,"shutdownStarted");
            generatorRuntime=f(Class.forName(T,false,cl),"journalRuntime");
            barrier=Class.forName(S+"$TargetBarrier",false,cl);
            Class<?> env=Class.forName(S+"$AnchorEnvelope",false,cl);
            pos=Class.forName("org.powernukkitx.terra.crosschunk.journal.ChunkPos",false,cl);
            barrierTarget=f(barrier,"target");barrierReady=f(barrier,"ready");barrierEnvelope=f(barrier,"envelope");
            barrierCompleted=f(barrier,"completedAnchors");barrierCount=f(barrier,"completedCount");
            envelopeSparse=f(env,"sparse");envelopeSize=f(env,"size");posX=f(pos,"x");posZ=f(pos,"z");
            require(runtimeLevel.get(rt)==l&&lock.getType()==ReentrantLock.class&&barrierTarget.getType()==pos
                    &&barrierReady.getType()==CompletableFuture.class&&barrierCompleted.getType()==BitSet.class);
        }
        long coordinate(Object p)throws ReflectiveOperationException{
            require(p!=null&&p.getClass()==pos);return key(posX.getInt(p),posZ.getInt(p));
        }
        boolean alive(Object s)throws ReflectiveOperationException{
            Object r=runtime.get();Level l=level.get();
            return scheduler.get()==s&&r!=null&&l!=null&&!closed.getBoolean(s)&&failure.get(s)==null&&!runtimeShutdown.getBoolean(r);
        }
        boolean identity(Level l,Object s)throws ReflectiveOperationException{
            Object r=runtime.get();return alive(s)&&level.get()==l&&runtimeLevel.get(r)==l&&runtimeScheduler.get(r)==s
                    &&l.getGenerator().getClass()==generatorRuntime.getDeclaringClass()&&generatorRuntime.get(l.getGenerator())==r;
        }
        // Only called while the existing adapter lock is held. No Level, native queue,
        // journal, future callbacks or player methods here.
        boolean exact(Object s,Object b,Object a,Object token,boolean before)throws ReflectiveOperationException{
            if(!alive(s)||b==null||b.getClass()!=barrier||a==null||a.getClass()!=pos)return false;
            Object target=barrierTarget.get(b);
            if(((Map<?,?>)targets.get(s)).get(target)!=b||((CompletableFuture<?>)barrierReady.get(b)).isDone())return false;
            Object envelope=barrierEnvelope.get(b);Object raw=envelopeSparse.get(envelope);
            if(!(raw instanceof List<?> sparse))return false;
            int size=envelopeSize.getInt(envelope),complete=barrierCount.getInt(b);
            if(size<1||size>128||sparse.size()!=size||complete<0||complete>size||size-complete>64)return false;
            BitSet bits=(BitSet)barrierCompleted.get(b);
            if(bits.length()>size||bits.cardinality()!=complete)return false;
            int i=sparse.indexOf(a);if(i<0||bits.get(i))return false;
            if(!((Set<?>)requested.get(s)).contains(a)||((Map<?,?>)sessions.get(s)).containsKey(a))return false;
            Map<?,?> in=(Map<?,?>)submitting.get(s);
            return before?matchedToken(in,a,token):!in.containsKey(a);
        }
    }
    private static Adapter binding(Object scheduler){
        for(int i=0;i<ADAPTERS.length();i++){Adapter a=ADAPTERS.get(i);if(a!=null&&a.scheduler.get()==scheduler)return a;}
        return null;
    }
    private static void addBinding(Object scheduler)throws Exception{
        if(binding(scheduler)!=null)return;
        Adapter a=new Adapter(scheduler);
        // Constructor mode0 only. No acquisition of scheduler/PCM/Level locks.
        for(int i=0;i<ADAPTERS.length();i++){
            Adapter old=ADAPTERS.get(i);
            if(old==null||old.scheduler.get()==null){if(ADAPTERS.compareAndSet(i,old,a))return;}
        }
    }
    private record Pending(Adapter a,WeakReference<Object> barrier,WeakReference<Object> anchor,WeakReference<Object> token,
                           OwnerRoot root,long target,long anchorKey,long started,boolean markerArmed,boolean movingPool){}
    private static final class Event {
        final Adapter a;final WeakReference<Object> barrier,anchor;final Window owner;final long root,target,anchorKey,nano,wall;final boolean markerArmed,movingPool;
        int attempts;long nextAttempt; // Only the owning native manager, serial refill, updates these.
        Event(Pending p,long n,long w){a=p.a;barrier=p.barrier;anchor=p.anchor;owner=p.root.w;root=p.root.root;
            target=p.target;anchorKey=p.anchorKey;nano=n;wall=w;markerArmed=p.markerArmed;movingPool=p.movingPool;nextAttempt=n;}
        String label(){return "phase="+(owner.spawned?"SPAWNED_VIEW":"PRESPAWN_VIEW")+" root="+coord(root)+" target="+coord(target)
                +" anchor="+coord(anchorKey)+" acceptedWallMs="+wall+" ownerSnapshotAgeMs="+((nano-owner.captured)/1_000_000L)
                +" ownerSent="+owner.sentCount+" ownerThreshold="+owner.spawnThreshold+" motionMarkerArmed="+markerArmed+" eventPool="+(movingPool?"MOTION":"PRE_MOTION");}
    }
    private static String coord(long k){return x(k)+","+z(k);}

    /** One exact Methodref warmed by the scheduler constructor before publication (mode0).
     * mode1/2 surround ONLY normal creator finishSubmission under its existing lock.
     * Capture requires matching submission token before the existing native call and actual
     * accepted/incomplete/requested/not-submitting/not-session afterward. */
    public static void adapter(int mode,Object s,Object b,Object anchor,Object token,boolean accepted,boolean created){
        if(!active)return;
        try{
            if(mode==0){
                // If a non-runtime test scheduler uses a different requester, decline it
                // without disabling unrelated actual fixture engines.
                if(s==null||!s.getClass().getName().equals(S))return;
                Object req=f(s.getClass(),"requester").get(s);
                if(req==null||!req.getClass().getName().equals(R+"$1"))return;
                addBinding(s);return;
            }
            if(!accepted||!created||allUsed())return;
            Adapter a=binding(s);if(a==null)return;
            ReentrantLock lock=(ReentrantLock)a.lock.get(s);
            if(!lock.isHeldByCurrentThread())return;
            long now=System.nanoTime();
            if(mode==1){
                if(EVENT.get()!=null||(OWNERS.get(0)==null&&OWNERS.get(1)==null)||(!motionMarkerArmed&&!available(false)))return;
                Pending previous=PENDING.get();
                if(previous!=null){
                    if(now-previous.started<=EVENT_TTL)return;
                    PENDING.compareAndSet(previous,null);
                }
                if(b==null||b.getClass()!=a.barrier)return;
                Level l=a.level.get();if(l==null)return;
                long target=a.coordinate(a.barrierTarget.get(b));
                OwnerRoot r=root(l,target,now);
                if(r==null)return;
                boolean armed=motionMarkerArmed,moving=motionPool(armed,r.w.spawned);
                if(!available(moving)||!a.exact(s,b,anchor,token,true))return;
                long ak=a.coordinate(anchor);
                PENDING.compareAndSet(null,new Pending(a,new WeakReference<>(b),new WeakReference<>(anchor),
                        new WeakReference<>(token),r,target,ak,now,armed,moving));
            }else if(mode==2){
                Pending p=PENDING.get();
                if(p==null||p.a!=a||p.barrier.get()!=b||p.anchor.get()!=anchor||p.token.get()!=token)return;
                if(!PENDING.compareAndSet(p,null))return;
                if(now-p.started>EVENT_TTL||!a.exact(s,b,anchor,token,false)||currentOwner(p.root.w,p.root.root,now)==null)return;
                // Reserve at most eight attempts in each phase pool before publishing. A race
                // losing the single slot consumes its diagnostic quota, never overruns it.
                if(EVENT.get()==null&&reserve(p.movingPool))EVENT.compareAndSet(null,new Event(p,now,System.currentTimeMillis()));
            }
        }catch(Throwable e){disable(e);}
    }
    private record Observation(Event e,WeakReference<Object> candidate,WeakReference<Object> request,long born,int prior,int index,int allowance,
                               long observedNanos,long ownerAge,int rootState,int anchorState,int rootIdentity,int targetIdentity,int barrierIdentity,int ownerIdentity){}
    private static Chunk physical(Level l,long k){
        var c=l.getPhysicalChunkIfLoaded(x(k),z(k));return c instanceof Chunk q&&!q.isDiscarded()?q:null;
    }
    private static boolean ownerLive(Level l,Window w,long root)throws ReflectiveOperationException{
        Player p=w.player.get();Native a=n;
        if(p==null||p.level!=l||!a.connected(p)||!a.loggedIn.getBoolean(p)||p.spawned!=w.spawned||a.gamemode.getInt(p)!=0
                ||p.getChunkX()!=w.cx||p.getChunkZ()!=w.cz||!w.has(root))return false;
        int seen=0;
        for(Player q:l.getPlayers().values())if(++seen>2)return false;
        return l.isChunkViewRetained(root)&&l.getChunkViewProgressCeiling(root)==COMPLETE;
    }
    public static void begin(){
        if(!active)return;
        try{
            // This injected refill entry is outside the actual queue/PCM/scheduler locks.
            // Coarse, existing-refill-only file check; never from an adapter/owner hook.
            pollMotionMarker();
            Observation o=OBS.get();if(o!=null){OBS.remove();emit(o,"NO_ACTION_PREVIOUS_REFILL",false,-1);}
        }catch(Throwable e){disable(e);}
    }
    public static void observe(Object manager,List<?> candidates,int allowance){
        if(!active||EVENT.get()==null)return;
        try{
            Native a=n;Event e=EVENT.get();if(e==null||manager.getClass()!=a.manager)return;
            Level l=(Level)a.managerLevel.get(manager);if(e.a.level.get()!=l)return;
            ReentrantLock q=(ReentrantLock)a.queueLock.get(manager);
            if(q.isHeldByCurrentThread()||l.isClosing())return;
            long now=System.nanoTime();
            if(now-e.nano>EVENT_TTL){decline(e,"EXPIRED");return;}
            if(now<e.nextAttempt)return;
            e.nextAttempt=now+ATTEMPT_SPACING;e.attempts++;
            String reason=inspect(a,e,l,candidates,allowance,now);
            if(reason!=null&&e.attempts>=3)decline(e,reason);
        }catch(Throwable e){disable(e);}
    }
    private static String inspect(Native a,Event e,Level l,List<?> cs,int allowance,long now)throws ReflectiveOperationException{
        if(cs==null||cs.size()>MAX_CANDIDATES||allowance<=0)return "CANDIDATE_CAP_OR_BUDGET";
        Window w=currentOwner(e.owner,e.root,now);
        if(w==null||!ownerLive(l,w,e.root))return "OWNER_CHANGED";
        Chunk root=physical(l,e.root),target=physical(l,e.target);
        if(root==null||target==null||root.getGenerationState().getNativeId()>=8||target.getGenerationState().getNativeId()!=5)return "EARLY_ROOT_OR_TARGET_CHANGED";
        Object s=e.a.scheduler.get(),b=e.barrier.get(),anchor=e.anchor.get();
        if(s==null||b==null||anchor==null||!e.a.identity(l,s))return "BINDING_CHANGED";
        for(int i=0;i<cs.size();i++){
            Object c=cs.get(i);if(c==null||c.getClass()!=a.candidate)return "CANDIDATE_TYPE";
            Object r=a.cRequest.get(c);
            if(r==null||r.getClass()!=a.request)return "REQUEST_TYPE";
            if(key(a.rX.getInt(r),a.rZ.getInt(r))!=e.anchorKey)continue;
            int state=((ChunkGenerationState)a.rState.get(r)).getNativeId();
            if(state!=0&&state!=2)continue;
            Chunk ch=(Chunk)a.cChunk.get(c);
            if(ch==null||physical(l,e.anchorKey)!=ch||ch.getGenerationState().getNativeId()!=state)return "ANCHOR_PHYSICAL_RACED";
            // Only a matching viable candidate triggers the independent adapter tryLock.
            // No queue/PCM/Level monitor acquired by this helper is held here.
            ReentrantLock lock=(ReentrantLock)e.a.lock.get(s);
            if(lock.isHeldByCurrentThread()||!lock.tryLock())return "ADAPTER_BUSY";
            boolean exact;
            try{exact=e.a.exact(s,b,anchor,null,false);}finally{lock.unlock();}
            if(!exact||!e.a.identity(l,s)||l.isClosing()||((CompletableFuture<?>)e.a.barrierReady.get(b)).isDone())
                return "ACCEPTED_EVENT_RACED";
            long observed=System.nanoTime();
            if(observed-e.nano>EVENT_TTL)return "EXPIRED_DURING_OBSERVE";
            if(currentOwner(e.owner,e.root,observed)!=w||!ownerLive(l,w,e.root)||physical(l,e.root)!=root||physical(l,e.target)!=target
                    ||target.getGenerationState().getNativeId()!=5||physical(l,e.anchorKey)!=ch||ch.getGenerationState().getNativeId()!=state)
                return "OWNER_OR_PHYSICAL_RACED";
            int rootState=root.getGenerationState().getNativeId();if(rootState>=8)return "ROOT_RACED";
            long born=a.rBorn.getLong(r);int prior=a.rDef.getInt(r);
            if(observed-born>=10_000_000_000L&&prior>=8)return "ONLY_OLD_REQUEST";
            if(!EVENT.compareAndSet(e,null))return "EVENT_REPLACED";
            OBS.set(new Observation(e,new WeakReference<>(c),new WeakReference<>(r),born,prior,i,allowance,observed,
                    observed-w.captured,rootState,state,System.identityHashCode(root),System.identityHashCode(target),
                    System.identityHashCode(b),System.identityHashCode(w.manager.get())));
            return null;
        }
        return "NO_MATCHING_VIABLE_CANDIDATE";
    }
    private static void decline(Event e,String why){
        if(EVENT.compareAndSet(e,null))System.out.println("P121_STAGE760_EVENT "+e.label()+" result="+why+" attempts="+e.attempts+" wallMs="+System.currentTimeMillis());
    }
    public static void launched(Object c,boolean success){
        if(!active)return;
        try{
            Observation o=OBS.get();
            if(o!=null&&o.candidate.get()==c){OBS.remove();emit(o,"LAUNCH",success,-1);}
        }catch(Throwable e){disable(e);}
    }
    public static void deferred(Object r){
        if(!active)return;
        try{
            Observation o=OBS.get();
            if(o!=null&&o.request.get()==r){
                OBS.remove();int after=n.rDef.getInt(r);
                emit(o,after==o.prior+1?"DEFER":"DEFER_COUNT_MISMATCH",after==o.prior+1,after);
            }
        }catch(Throwable e){disable(e);}
    }
    public static void end(){
        if(!active)return;
        try{
            Observation o=OBS.get();if(o!=null){OBS.remove();emit(o,"NO_ACTION",false,-1);}
        }catch(Throwable e){disable(e);}
    }
    private static void emit(Observation o,String action,boolean ok,int after){
        Object r=o.request.get(),c=o.candidate.get();
        System.out.println("P121_STAGE760_EVENT "+o.e.label()+" result="+action+" success="+ok+" requestIdentity="+(r==null?0:System.identityHashCode(r))
                +" candidateIdentity="+(c==null?0:System.identityHashCode(c))+" requestBornNanos="+o.born+" anchorState="+o.anchorState
                +" stateAgeMs="+((o.observedNanos-o.born)/1_000_000L)+" priorDeferrals="+o.prior+" afterDeferrals="+after
                +" candidateIndex="+o.index+" nativeAllowance="+o.allowance+" rootStateAtNative="+o.rootState
                +" rootIdentity="+o.rootIdentity+" targetIdentity="+o.targetIdentity+" barrierIdentity="+o.barrierIdentity+" ownerIdentity="+o.ownerIdentity
                +" eventToNativeMs="+((o.observedNanos-o.e.nano)/1_000_000L)+" currentOwnerAgeMs="+(o.ownerAge/1_000_000L)
                +" wallMs="+System.currentTimeMillis());
    }
}
