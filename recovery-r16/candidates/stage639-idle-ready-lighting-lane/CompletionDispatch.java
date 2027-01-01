package org.powernukkitx.level.generator;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;

/** Same native completion Runnable, optional narrow bounded dispatch lane.
 * Generation, lighting, intents, Level-owned durable save, ACK and all fences
 * remain native. Only real connected-player, retained, near FULL roots use lane. */
public final class CompletionDispatch {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.completion.lane");
 static final int CAP=16;
 static final ThreadPoolExecutor LANE=new ThreadPoolExecutor(1,1,10,TimeUnit.SECONDS,
     new ArrayBlockingQueue<Runnable>(CAP),r->{Thread t=new Thread(r,"PNX-Terra-completion-admission");t.setDaemon(true);return t;},
     new ThreadPoolExecutor.AbortPolicy());
 static {LANE.allowCoreThreadTimeOut(true);}
 static final AtomicLong ON_LANE=new AtomicLong(),FALLBACK=new AtomicLong(),LOGS=new AtomicLong(),TOTAL=new AtomicLong();
 // Exact logical queued/running count of every producer using this existing lane.
 // The gate serializes admission only, never task execution or completion.
 static final java.util.concurrent.locks.ReentrantLock ADMISSION=new java.util.concurrent.locks.ReentrantLock();
 static final AtomicInteger OUTSTANDING=new AtomicInteger();
 private static boolean executeTracked(Runnable task){
  OUTSTANDING.incrementAndGet();
  try{
   LANE.execute(()->{try{task.run();}finally{OUTSTANDING.decrementAndGet();}});
   return true;
  }catch(RejectedExecutionException full){
   OUTSTANDING.decrementAndGet();
   return false;
  }catch(RuntimeException|Error failure){
   OUTSTANDING.decrementAndGet();
   throw failure;
  }
 }
 /** Existing one-thread lane, admitted only when no prior completion or lighting task
  * is queued/running. Any contention or closure falls back to original compute path.
  * A completion arriving after a lighting reservation may wait behind that one task,
  * but no further lighting can overtake queued completions. */
 static boolean tryIdleLighting(Runnable nativeTask,java.util.function.BooleanSupplier current){
  if(!ENABLED||!ADMISSION.tryLock())return false;
  try{
   if(LANE.isShutdown()||OUTSTANDING.get()!=0||LANE.getActiveCount()!=0||!LANE.getQueue().isEmpty()||!current.getAsBoolean())return false;
   return executeTracked(nativeTask);
  }finally{ADMISSION.unlock();}
 }
 static boolean actualNear(Chunk c){
  Level l=c.getLevel();
  if(l==null||l.isClosing()||!l.usesScopedPlayerViewStages()||!l.isChunkViewRetained(c.getIndex())||
      l.getChunkViewProgressCeiling(c.getIndex())!=ChunkGenerationState.COMPLETE.getNativeId())return false;
  for(var pl:l.getPlayers().values())if(pl.isConnected()&&Math.max(Math.abs((long)pl.getChunkX()-c.getX()),Math.abs((long)pl.getChunkZ()-c.getZ()))<=1)return true;
  return false;
 }
 public static void submit(ForkJoinPool original,Runnable task,Chunk chunk){
  route(original,task,actualNear(chunk),chunk.getX(),chunk.getZ());
 }
 static void route(ForkJoinPool original,Runnable task,boolean near,int x,int z){
  long now=System.nanoTime();
  if(ENABLED&&near){
   ADMISSION.lock();
   try{
    if(executeTracked(wrap(task,now,true,near,x,z))){ON_LANE.incrementAndGet();return;}
    FALLBACK.incrementAndGet();
   }finally{ADMISSION.unlock();}
  }
  original.execute(wrap(task,now,false,near,x,z));
 }
 static Runnable wrap(Runnable task,long submitted,boolean lane,boolean near,int x,int z){
  return ()->{
   long begin=System.nanoTime();
   try{task.run();}
   finally{
    long end=System.nanoTime(),n=TOTAL.incrementAndGet();
    if((near||n<=16||(n&63L)==0)&&LOGS.incrementAndGet()<=1024)
      System.out.printf(java.util.Locale.ROOT,"P121_COMPLETION_DISPATCH n=%d x=%d z=%d near=%s lane=%s queueMs=%.3f callbackMs=%.3f laneAccepted=%d capFallback=%d%n",n,x,z,near,lane,(begin-submitted)/1e6,(end-begin)/1e6,ON_LANE.get(),FALLBACK.get());
   }
  };
 }
}
