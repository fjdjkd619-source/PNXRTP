package org.powernukkitx.level.generator;

import java.nio.charset.StandardCharsets;
import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.atomic.AtomicLong;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.lighting.InitialLightingManager;

/** Exact post-launch native state8 task submission. No new worker, no inline
 * scheduler, no new requests, no change to task body or native authority. */
public final class ReadyLightingDispatch {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.readyLightingLane");
 static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.readyLightingLaneTrace");
 static final int CAP=4096;
 private static final AtomicLong SEQ=new AtomicLong();
 private record Proof(long n,int x,int z,int id,java.lang.ref.WeakReference<Chunk> chunk){}
 private static final ThreadLocal<Proof> CURRENT=new ThreadLocal<>();
 private static void emit(String line){
  byte[] b=(line+"\n").getBytes(StandardCharsets.UTF_8);System.out.write(b,0,b.length);
 }
 static boolean eligible(Chunk c,ChunkGenerationTask task){
  if(task.stableState()!=ChunkGenerationState.NEEDS_LIGHTING||c.getGenerationState()!=ChunkGenerationState.LIGHTING||c.isDiscarded())return false;
  Level l=c.getLevel();
  if(l==null||l.isClosing()||!l.usesScopedPlayerViewStages()||
     !l.isChunkViewRetained(c.getIndex())||l.getChunkViewProgressCeiling(c.getIndex())!=ChunkGenerationState.COMPLETE.getNativeId()||
     !l.hasCompleteChunkGenerationDemand(c.getX(),c.getZ())||l.getPhysicalChunkIfLoaded(c.getX(),c.getZ())!=c)return false;
  for(var p:l.getPlayers().values())if(p.isConnected()&&p.spawned&&
     Math.max(Math.abs((long)p.getChunkX()-c.getX()),Math.abs((long)p.getChunkZ()-c.getZ()))<=1)return true;
  return false;
 }
 private static boolean tryEligible(Chunk c,ChunkGenerationTask task){
  try{return eligible(c,task);}catch(RuntimeException failure){
   if(TRACE)emit("P121_READY_LIGHT_LANE_FAILED "+failure.getClass().getName());
   return false;
  }
 }
 public static void submit(ForkJoinPool original,Runnable nativeTask,Chunk c,ChunkGenerationTask task){
  if(!TRACE&&!ENABLED||!tryEligible(c,task)){original.execute(nativeTask);return;}
  long now=System.nanoTime(),n=TRACE?SEQ.incrementAndGet():0;
  if(TRACE&&n==CAP+1)emit("P121_READY_LIGHT_LANE_CAPPED");
  int x=c.getX(),z=c.getZ(),id=System.identityHashCode(c);
  var ref=new java.lang.ref.WeakReference<Chunk>(c);
  // Exact loaded identity and view checks above run outside the admission lock.
  // Repeat only atomic closing/state bits under the lane gate: native runTask
  // rechecks the physical identity on entry, just as on the original pool.
  Level level=c.getLevel();
  if(ENABLED&&CompletionDispatch.tryIdleLighting(wrap(nativeTask,now,n,true,x,z,id,ref),
      ()->level!=null&&!level.isClosing()&&!c.isDiscarded()&&c.getGenerationState()==ChunkGenerationState.LIGHTING))return;
  original.execute(wrap(nativeTask,now,n,false,x,z,id,ref));
 }
 private static Runnable wrap(Runnable nativeTask,long submitNs,long n,boolean lane,int x,int z,int id,java.lang.ref.WeakReference<Chunk> ref){
  if(!TRACE||n<=0||n>CAP)return nativeTask;
  return ()->{
   long entry=System.nanoTime();
   String route=lane?"idle-completion":"compute";
   String thread=Thread.currentThread().getName();
   emit("P121_READY_LIGHT_LANE_ENTRY n="+n+" enabled="+ENABLED+" route="+route+" x="+x+" z="+z+" id="+id+
        " submitNs="+submitNs+" entryNs="+entry+" thread="+thread);
   Proof previous=CURRENT.get();CURRENT.set(new Proof(n,x,z,id,ref));
   try{nativeTask.run();}
   finally{
    if(previous==null)CURRENT.remove();else CURRENT.set(previous);
    emit("P121_READY_LIGHT_LANE_DONE n="+n+" doneNs="+System.nanoTime());
   }
  };
 }
 /** Original native process exactly once. Positive lane proof requires real success
  * and native readiness on the same physical Chunk, not a merely submitted task. */
 public static boolean lighting(InitialLightingManager manager,Chunk c){
  Proof p=TRACE?CURRENT.get():null;
  if(p==null)return LastNeighborTrace.lighting(manager,c);
  long begin=System.nanoTime();
  boolean result=LastNeighborTrace.lighting(manager,c);
  long end=System.nanoTime();
  Level l=c.getLevel();
  boolean same=l!=null&&!c.isDiscarded()&&p.x()==c.getX()&&p.z()==c.getZ()&&
      p.chunk().get()==c&&p.id()==System.identityHashCode(c)&&l.getPhysicalChunkIfLoaded(c.getX(),c.getZ())==c;
  emit("P121_READY_LIGHT_LANE_NATIVE n="+p.n()+" beginNs="+begin+" endNs="+end+
       " success="+result+" ready="+c.isLightingReady()+" same="+same);
  return result;
 }
}
