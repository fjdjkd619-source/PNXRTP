package org.powernukkitx.terra.cloudbench;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.*;
import java.nio.file.*;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerationState;

/** Observes the native executor only. No injected command, pause, map writes or fabricated target. */
public final class Stage700CloseProbe extends PluginBase {
 private Level level;private Object runtime;private boolean requested,finished;
 private long started,ownerTid,runtimeWaitStart;private int waves=0,maxQueued=0,maxScheduled=0,maxPending=0;
 private final List<CompletableFuture<IChunk>> futures=new ArrayList<>();
 private static final String P="org.powernukkitx.terra.crosschunk.";
 private static void req(boolean b,String why){if(!b)throw new IllegalStateException(why);}
 private static void out(String s){System.out.println("P121_STAGE700 "+s);}
 private static Field field(Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f;}
 private static Object get(Object o,String n)throws Exception{return field(o.getClass(),n).get(o);}
 private static Object call(Object o,String n,Class<?>[] p,Object...args)throws Exception{Method m=o.getClass().getMethod(n,p);m.setAccessible(true);return m.invoke(o,args);}
 private static String coord(Object p)throws Exception{
  req(p.getClass().getName().equals(P+"journal.ChunkPos"),"foreign position");
  return call(p,"x",new Class<?>[0])+","+call(p,"z",new Class<?>[0]);
 }
 private static int axis(Object p,String n)throws Exception{return (int)call(p,n,new Class<?>[0]);}
 private void fail(Throwable e){if(finished)return;finished=true;out("ERROR "+e);e.printStackTrace();getServer().shutdown();}
 @Override public void onEnable(){
  try{
   req(Boolean.getBoolean("pnxterra.stage700.cloudOnly"),"explicit cloud-only probe flag");
   Path mark=Path.of(".stage700-cloud-only");req(Files.isRegularFile(mark,LinkOption.NOFOLLOW_LINKS)&&Files.readString(mark).equals("stage700-cloud-owner-v1\n"+Path.of("").toAbsolutePath().normalize()+"\n"),"exact cloud marker");
   var parsed=getServer().getSettings();
   var net=parsed.networkSettings();var nn=net.netherNetSettings();
   req("127.0.0.1".equals(parsed.baseSettings().ip())&&"builtin".equals(nn.signalingMode())
     &&nn.stunServers().isEmpty()&&nn.iceServers().isEmpty()&&nn.advertiseAddresses().equals(List.of("127.0.0.1"))
     &&!net.enableQuery()&&nn.signalingPort()==27052&&nn.udpPort()==27052&&!getServer().isLevelThreadMode(),
     "native parsed loopback/no STUN only ip="+parsed.baseSettings().ip()+" mode="+nn.signalingMode()+" stunCount="+nn.stunServers().size()+" iceCount="+nn.iceServers().size()+" advertise="+nn.advertiseAddresses()+" query="+net.enableQuery()+" levelThread="+getServer().isLevelThreadMode());
   out("NETWORK_CONFIG ip="+parsed.baseSettings().ip()+" mode="+nn.signalingMode()+" stun="+nn.stunServers().size()+" ice="+nn.iceServers().size()+" advertise="+String.join(",",nn.advertiseAddresses())+" query="+net.enableQuery()+" signaling="+nn.signalingPort()+" udp="+nn.udpPort()+" levelThread="+getServer().isLevelThreadMode());
   getServer().getScheduler().scheduleRepeatingTask(this,this::tick,1);
   out("ARMED arm="+System.getProperty("pnxterra.stage696.closeScheduled"));
  }catch(Exception e){fail(e);}
 }
 private void wave(){
  req(waves<3,"bounded regions");int baseX=4+waves*8,baseZ=-8-waves*8;
  for(int x=baseX;x<baseX+6;x++)for(int z=baseZ;z<baseZ+6;z++)futures.add(level.requestChunkGenerationToState(x,z,ChunkGenerationState.COMPLETE));
  waves++;out("REQUEST wave="+waves+" distinct="+futures.size()+" first="+baseX+","+baseZ);
 }
 private record Queued(Object pos,IChunk chunk){}
 private Queued callback(Runnable cmd)throws Exception{
  if(!cmd.getClass().getName().startsWith(P+"finalize.PnxCrossChunkFinalizer$$Lambda"))return null;
  Object target=null;IChunk chunk=null;boolean owner=false;
  for(Field f:cmd.getClass().getDeclaredFields()){
   f.setAccessible(true);Object v=f.get(cmd);
   if(v==runtime)owner=true;
   if(v!=null&&v.getClass().getName().equals(P+"journal.ChunkPos")){if(target!=null)return null;target=v;}
   if(v instanceof IChunk c){if(chunk!=null)return null;chunk=c;}
  }
  return target!=null&&chunk!=null&&owner?new Queued(target,chunk):null;
 }
 // Diagnostic snapshots intentionally combine independently observed native fields.
 // Never used for readiness, cancellation, acceptance or any server decision.
 private static void diag(String s){System.out.println("P121_STAGE708 "+s);}
 private static int atomicInt(Object x)throws Exception{return ((java.util.concurrent.atomic.AtomicInteger)x).get();}
 private static boolean atomicBool(Object x)throws Exception{return ((java.util.concurrent.atomic.AtomicBoolean)x).get();}
 private void startCloseObserver(String mode,Thread owner,long start){
  Thread observer=new Thread(()->{
   try{
    Object sched=get(runtime,"scheduler"),mgr=get(level,"chunkGenerationManager");
    var slock=(java.util.concurrent.locks.ReentrantLock)get(sched,"lock");
    var qlock=(java.util.concurrent.locks.ReentrantLock)get(mgr,"generationQueueLock");
    var demands=(Map<?,?>)get(mgr,"demands");
    var requests=(Map<?,?>)get(mgr,"requestsByState");
    // Native fastutil map itself is the exact synchronization monitor.
    var refs=(Map<?,?>)get(level,"generationTaskReferences");
    long begin=System.nanoTime();int seq=0;
    while(System.nanoTime()-begin<TimeUnit.SECONDS.toNanos(80)){
     long ms=(System.nanoTime()-start)/1_000_000L;
     boolean running=getServer().isRunning(),closing=level.isClosing();
     List<Object> anchors=null;Set<Object> submitting=null;int tickets=-1,calls=-1,sessions=-1;boolean schedulerClosed=false;
     if(slock.tryLock()){
      try{
       anchors=new ArrayList<>((Set<?>)get(sched,"requestedAnchors"));
       submitting=new HashSet<>(((Map<?,?>)get(sched,"submittingAnchors")).keySet());
       tickets=(int)get(sched,"activeTickets");calls=(int)get(sched,"activeRequesterCalls");sessions=((Map<?,?>)get(sched,"sessions")).size();schedulerClosed=(boolean)get(sched,"closed");
      }finally{slock.unlock();}
     }
     if(anchors==null){diag("MISSED mode="+mode+" elapsedMs="+ms+" reason=schedulerLock");Thread.sleep(100);continue;}
     req(anchors.size()<=4096,"diagnostic anchor bound");
     TreeMap<String,Integer> keys=new TreeMap<>();Map<String,Long> hashes=new HashMap<>();Map<String,Boolean> submittingById=new HashMap<>();
     for(Object a:anchors){String id=coord(a);int x=axis(a,"x"),z=axis(a,"z");keys.put(id,x);hashes.put(id,Level.chunkHash(x,z));submittingById.put(id,submitting.contains(a));}
     Map<Long,Integer> refsCopy=new HashMap<>();
     synchronized(refs){for(long hash:hashes.values()){Object n=refs.get(hash);refsCopy.put(hash,n==null?0:((Number)n).intValue());}}
     Map<Long,String> reqCopy=new HashMap<>();boolean queueObserved=qlock.tryLock();
     if(queueObserved){
      try{for(var entry:requests.entrySet()){
       Map<?,?> m=(Map<?,?>)entry.getValue();
       for(long hash:hashes.values()){Object v=m.get(hash);if(v!=null){String state=entry.getKey().toString()+":"+get(v,"queued");reqCopy.merge(hash,state,(a,b)->a+"+"+b);}}
      }}finally{qlock.unlock();}
     }
     String runtimeState;int pending,persisting,scheduled,activeFinal;
     synchronized(runtime){
      runtimeState=get(runtime,"state").toString();
      pending=((Map<?,?>)get(runtime,"pendingFinalizations")).size();
      persisting=((Set<?>)get(runtime,"persistingTargets")).size();
      scheduled=((Set<?>)get(runtime,"scheduledTargetPersistence")).size();
      activeFinal=((Map<?,?>)get(runtime,"activeTargetFinalizations")).size();
     }
     List<String> rows=new ArrayList<>();
     for(String id:keys.keySet()){
      long hash=hashes.get(id);Object demand=demands.get(hash);String d=demand==null?"-":Integer.toString(atomicInt(get(demand,"targetNativeId")));
      String[] axes=id.split(",");String state="UNAVAILABLE";boolean active=false;
      // Loaded-only inspection: a provider removed concurrently is explicitly unknown.
      try{IChunk physical=level.getPhysicalChunkIfLoaded(Integer.parseInt(axes[0]),Integer.parseInt(axes[1]));
       if(physical instanceof Chunk c){var st=c.getGenerationState();state=st.toString();active=st.isActive();}
       else state="ABSENT";
      }catch(RuntimeException unavailable){state="UNKNOWN";}
      rows.add(id+":"+d+":"+state+":"+active+":"+refsCopy.get(hash)+":"+(queueObserved?reqCopy.getOrDefault(hash,"-"):"?")+":"+submittingById.get(id));
     }
     StackTraceElement[] frames=owner.getStackTrace();boolean inScheduler=false,inRuntime=false,inGlobal=false;
     for(var f:frames){inScheduler|=f.getClassName().equals(P+"scheduler.CrossChunkDependencyScheduler")&&f.getMethodName().equals("close");inRuntime|=f.getClassName().equals(P+"runtime.PnxGenerationJournalRuntime")&&f.getMethodName().equals("close");inGlobal|=f.getClassName().equals("org.powernukkitx.Server")&&f.getMethodName().equals("forceShutdown");}
     diag("SNAP mode="+mode+" seq="+(++seq)+" elapsedMs="+ms+" serverRunning="+running+" levelClosing="+closing+" runtimeState="+runtimeState+" schedulerClosed="+schedulerClosed+" tickets="+tickets+" requesterCalls="+calls+" sessions="+sessions+" accepted="+anchors.size()+" submitting="+submitting.size()+" queueObserved="+queueObserved+" nativeInFlight="+atomicInt(get(mgr,"inFlight"))+" nativeSuspended="+atomicInt(get(mgr,"suspendedTasks"))+" nativePending="+atomicInt(get(mgr,"pendingCount"))+" managerRunning="+atomicBool(get(mgr,"schedulerRunning"))+" finalPending="+pending+" finalPersisting="+persisting+" finalScheduled="+scheduled+" finalActive="+activeFinal+" ownerInSchedulerClose="+inScheduler+" ownerInRuntimeClose="+inRuntime+" ownerInGlobal="+inGlobal+" rows="+(rows.isEmpty()?"-":String.join(";",rows)));
     if(inScheduler&&ms>=39000){
      List<String> st=new ArrayList<>();for(var f:frames)st.add(f.getClassName()+"#"+f.getMethodName()+":"+f.getLineNumber());
      diag("WAIT_STACK mode="+mode+" seq="+seq+" elapsedMs="+ms+" stack="+String.join(";",st));
     }
     if(runtimeState.equals("CLOSED")){diag("OBSERVER_END mode="+mode+" elapsedMs="+ms+" runtime=CLOSED");return;}
     Thread.sleep(ms<2000?200:ms>=39000?250:1000);
    }
    diag("OBSERVER_END mode="+mode+" runtime=TIME_BOUND");
   }catch(Throwable failure){diag("OBSERVER_ERROR mode="+mode+" type="+failure.getClass().getName()+" message="+String.valueOf(failure.getMessage()).replaceAll("[\\r\\n]+"," "));}
  },"PNX-stage708-close-observer");observer.setDaemon(true);observer.start();
 }
 @SuppressWarnings("unchecked")
 private void tick(){
  if(finished)return;
  try{
   req(getServer().isPrimaryThread(),"main owner only");req(getServer().getOnlinePlayers().isEmpty(),"no real players");
   if(!requested){
    if(!Files.isRegularFile(Path.of(".stage700-start"),LinkOption.NOFOLLOW_LINKS))return;
    req(Files.readString(Path.of(".stage700-start")).equals("stage700-start\n"),"start marker");
    level=getServer().getDefaultLevel();if(level==null)return;
    req(level.getName().equals("world")&&level.getSeed()==20261228L&&level.getPlayers().isEmpty()&&level.getGenerator().requiresDurableChunkPublication(),"exact native headless world");
    req(!level.isClosing()&&!getServer().isLevelThreadMode()&&!level.hasTickingAreas()&&getServer().getComputeThreadPool().getParallelism()==2,"native 2 workers, no independent Level thread");
    Object generator=level.getGenerator();req(generator.getClass().getName().equals("org.powernukkitx.terra.TerraGenerator"),"exact Terra generator");
    runtime=get(generator,"journalRuntime");
    if(runtime==null){
     if(runtimeWaitStart==0){runtimeWaitStart=System.nanoTime();out("WAIT_RUNTIME native lazy spawn terrain, read-only");}
     req(System.nanoTime()-runtimeWaitStart<TimeUnit.SECONDS.toNanos(60),"native journal did not naturally open within 60s");
     return;
    }
    req(runtime.getClass().getName().equals(P+"runtime.PnxGenerationJournalRuntime"),"exact runtime class");
    req(("world|"+level.getSeed()+"|dimension=0").equals(call(runtime,"worldKey",new Class<?>[0])),"exact runtime world identity");
    long waitMs=runtimeWaitStart==0?0:(System.nanoTime()-runtimeWaitStart)/1_000_000L;req(waitMs<60000,"native runtime opened too late");
    out("RUNTIME_OPEN waitMs="+waitMs);
    boolean wanted=Boolean.parseBoolean(System.getProperty("pnxterra.stage696.closeScheduled","false"));
    req(field(runtime.getClass(),"CLOSE_SCHEDULED_696").getBoolean(null)==wanted,"actual Stage696 flag");
    ownerTid=Thread.currentThread().threadId();started=System.nanoTime();requested=true;wave();return;
   }
   req(Thread.currentThread().threadId()==ownerTid&&!level.isClosing()&&!getServer().isLevelThreadMode()&&!level.hasTickingAreas()&&level.getPlayers().isEmpty()&&((boolean)call(get(level,"chunkSendQueue"),"isEmpty",new Class<?>[0])),"unchanged running main owner and idle sub-tick");
   for(var f:futures)if(f.isCompletedExceptionally())throw new IllegalStateException("native pre-close request failure");
   Class<?> executorType=Class.forName(P+"runtime.PnxLevelExecutor",false,runtime.getClass().getClassLoader());
   Map<?,?> executors=(Map<?,?>)field(executorType,"EXECUTORS").get(null);Object executor;
   synchronized(executors){executor=executors.get(level);}
   if(executor!=null){
    Map<Object,Object> pending=new LinkedHashMap<>();Set<Object> scheduled;Set<Object> persisting;List<Runnable> fifo;
    synchronized(runtime){
     // No owner tick can execute a command while this main scheduler callback runs.
     // Reconstruct native map iteration order exactly, not sorted order.
     for(var e:((Map<Object,Object>)get(runtime,"pendingFinalizations")).entrySet())pending.put(e.getKey(),e.getValue());
     scheduled=new HashSet<>((Set<Object>)get(runtime,"scheduledTargetPersistence"));
     persisting=new HashSet<>((Set<Object>)get(runtime,"persistingTargets"));
     req(((Set<?>)get(runtime,"preparedGroupClaims")).isEmpty()&&((Set<?>)get(runtime,"fixtureGroupTargets")).isEmpty()&&((Set<?>)get(runtime,"preparedGroupTargets")).isEmpty()&&((Set<?>)get(runtime,"preparedBoundaryTargets")).isEmpty(),"no group/fixture publication path");
     req(((Map<?,?>)get(runtime,"activeTargetFinalizations")).keySet().containsAll(scheduled),"scheduled callback has native active owner");
     synchronized(executor){
      req(!((boolean)get(executor,"draining"))&&field(executor.getClass(),"BATCH").getInt(null)==4,"exact native BATCH4 and no concurrent Level owner drain");
      fifo=new ArrayList<>((Collection<Runnable>)get(executor,"pending"));
     }
    }
    maxQueued=Math.max(maxQueued,fifo.size());maxScheduled=Math.max(maxScheduled,scheduled.size());maxPending=Math.max(maxPending,pending.size());
    if(persisting.isEmpty()&&scheduled.size()>=5&&pending.keySet().containsAll(scheduled)&&fifo.size()>=5){
     List<Queued> callbacks=new ArrayList<>();Set<Object> unique=new HashSet<>();
     boolean prefix=true;
     for(int i=0;i<fifo.size();i++){Queued q=callback(fifo.get(i));if(q==null||!scheduled.contains(q.pos)||!unique.add(q.pos)){if(i<4)prefix=false;continue;}callbacks.add(q);}
     // All queued scheduled targets are genuine. Regardless of whether the
     // native BATCH drains 0..4, the original close scan's first remaining
     // pending entry must be a scheduled callback, not an unscheduled target.
     boolean scanMustSteal=prefix&&callbacks.size()>=5&&unique.equals(scheduled);
     if(scanMustSteal)for(int drained=0;drained<=4;drained++){
       Set<Object> consumed=new HashSet<>();for(int i=0;i<drained;i++)consumed.add(callbacks.get(i).pos);
       Object first=pending.keySet().stream().filter(p->!consumed.contains(p)).findFirst().orElse(null);
       if(first==null||!scheduled.contains(first)){scanMustSteal=false;break;}
     }
     if(scanMustSteal){
      List<String> rows=new ArrayList<>();boolean exact=true;
      for(Queued q:callbacks){
       Object prepared=pending.get(q.pos);Object handle=call(prepared,"chunk",new Class<?>[0]);
       Object chunk=call(handle,"chunk",new Class<?>[0]);String digest=(String)call(prepared,"digest",new Class<?>[0]);
       if(!digest.matches("[a-f0-9]{64}")||((boolean)call(prepared,"alreadyApplied",new Class<?>[0]))||chunk!=q.chunk
        ||level.getPhysicalChunkIfLoaded(axis(q.pos,"x"),axis(q.pos,"z"))!=chunk||!(chunk instanceof Chunk c)
        ||c.getGenerationState()!=ChunkGenerationState.COMPLETE||!c.isGenerationPublicationPending()||c.isAvailable()){exact=false;break;}
       rows.add(coord(q.pos)+":"+digest);
      }
      if(exact){
       // The original Stage700 trigger is retained. Explicit unload has no intervening
       // Level heartbeat; ordinary server shutdown may execute native teardown steps first.
       finished=true;long closeStart=System.nanoTime();
       out("TRIGGER arm="+System.getProperty("pnxterra.stage696.closeScheduled")+" fifo="+String.join(";",rows)+" pending="+pending.size()+" queue="+fifo.size()+" scheduled="+scheduled.size()+" prefix4=true scanMustSteal=true ownerPrimary=true storageComplete=true publicationPending=true");
       String mode=System.getProperty("pnxterra.stage708.closeMode");
       req(Set.of("explicit","global").contains(mode)&&getServer().isRunning(),"exact native running mode");
       diag("MODE mode="+mode+" closeOwner=true runningBefore=true");
       startCloseObserver(mode,Thread.currentThread(),closeStart);
       if(mode.equals("explicit")){
        boolean unloaded=getServer().unloadLevel(level,true);
        out("CLOSE_RESULT unloaded="+unloaded+" closing="+level.isClosing()+" elapsedMs="+((System.nanoTime()-closeStart)/1_000_000L));
        getServer().shutdown();
       }else{
        // Native ordinary shutdown; no direct unload or manually induced closing batch.
        getServer().shutdown();
        diag("GLOBAL_REQUEST_RETURN serverRunning="+getServer().isRunning()+" levelClosing="+level.isClosing());
       }
       return;
      }
     }
    }
   }
   if(futures.stream().allMatch(CompletableFuture::isDone)&&waves<3)wave();
   if(System.nanoTime()-started>TimeUnit.SECONDS.toNanos(300)||waves==3&&futures.stream().allMatch(CompletableFuture::isDone)){
    finished=true;out("NO_CONDITION maxQueued="+maxQueued+" maxScheduled="+maxScheduled+" maxPending="+maxPending+" requests="+futures.size());getServer().shutdown();
   }
  }catch(Throwable e){finished=false;fail(e);}
 }
}
