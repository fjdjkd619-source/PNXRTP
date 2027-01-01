package org.powernukkitx.level.generator;

import java.lang.ref.WeakReference;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicLong;
import org.powernukkitx.level.format.Chunk;

/** Fixture only. Bounded exact native snapshots for actual sole missing certified sources.
 * No requests, priorities, stages, queue ownership, deadlines or original calls changed. */
public final class SourceTrace {
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.state5Trace");
 private static final int WATCH_CAP=512, EVENT_CAP=4096, PLAN_CAP=64;
 private static final long SAMPLE_NS=500_000_000L;
 private static final ConcurrentHashMap<Long,Long> WATCH=new ConcurrentHashMap<>();
 private static final AtomicLong SEQ=new AtomicLong();
 private static boolean watchCapLogged;
 private static final ThreadLocal<ArrayList<WeakReference<Object>>> PLAN=ThreadLocal.withInitial(ArrayList::new);
 private static final ThreadLocal<ArrayList<String>> CLASS=ThreadLocal.withInitial(ArrayList::new);
 private static final ThreadLocal<Boolean> INTERLEAVED=ThreadLocal.withInitial(()->false);
 private static final ThreadLocal<HashMap<Long,Integer>> TERRAIN_SCORE=ThreadLocal.withInitial(HashMap::new);
 private static final ThreadLocal<HashMap<Long,ScopedViewReadinessPriority.Critical>> CRITICAL_PLAN=ThreadLocal.withInitial(HashMap::new);
 private static final AtomicLong CRITICAL_COUNT=new AtomicLong();
 private static final java.util.concurrent.atomic.AtomicBoolean CRITICAL_MARKED=new java.util.concurrent.atomic.AtomicBoolean();
 private static final ThreadLocal<HashMap<Long,Integer>> ANCHOR_SCORE=ThreadLocal.withInitial(HashMap::new);
 private SourceTrace(){}
 private static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
 private static boolean watched(int x,int z){return ENABLED&&WATCH.containsKey(key(x,z));}
 public static synchronized boolean shouldSample(int x,int z){
  if(!ENABLED)return false;
  long k=key(x,z),now=System.nanoTime();Long prior=WATCH.get(k);
  if(prior!=null&&now-prior<SAMPLE_NS)return false;
  if(prior==null&&WATCH.size()>=WATCH_CAP){if(!watchCapLogged){watchCapLogged=true;System.out.println("P121_SOURCE_WATCH_CAPPED");}return false;}
  WATCH.put(k,now);return true;
 }
 private static void event(String kind,int x,int z,String detail){
  if(!watched(x,z))return;
  long at=System.nanoTime(),n=SEQ.incrementAndGet();
  if(n<=EVENT_CAP)System.out.println("P121_SOURCE_EVENT n="+n+" kind="+kind+" x="+x+" z="+z+" at="+at+" detail="+detail);
  else if(n==EVENT_CAP+1)System.out.println("P121_SOURCE_DROPPED");
 }
 public static void snapshot(int x,int z,long begin,long end,String detail){
  event("SNAPSHOT",x,z,begin+"/"+end+"/"+Base64.getUrlEncoder().withoutPadding().encodeToString(detail.getBytes(StandardCharsets.UTF_8)));
 }
 public static void snapshotFailed(int x,int z,String kind){event("SNAPSHOT_ERROR",x,z,kind);}
 public static void resetPlan(){
  if(ENABLED&&CRITICAL_MARKED.compareAndSet(false,true))System.out.println("P121_CRITICAL_TERRAIN_EFFECTIVE enabled="+ScopedViewReadinessPriority.CRITICAL_ENABLED);
  PLAN.get().clear();CLASS.get().clear();INTERLEAVED.set(false);TERRAIN_SCORE.get().clear();ANCHOR_SCORE.get().clear();CRITICAL_PLAN.get().clear();
 }
 // Actual score call is forwarded once; retain only a watched coordinate's score for this refill.
 static int score(ScopedViewReadinessPriority.Snapshot snapshot,int state,int x,int z,int sourceRadius){
  int value=snapshot.score(state,x,z,sourceRadius);
  if(state==0&&snapshot.critical().containsKey(key(x,z))){CRITICAL_PLAN.get().put(key(x,z),snapshot.critical().get(key(x,z)));TERRAIN_SCORE.get().put(key(x,z),value);}
  if(watched(x,z)){if(state==0)TERRAIN_SCORE.get().put(key(x,z),value);else if(state==2)ANCHOR_SCORE.get().put(key(x,z),value);}
  return value;
 }
 // Exact returned list from original; actual class for the original first slots, not a new order.
 static <T> List<T> interleave(List<T> preferred,List<T> oldest,long start,int slots){
  List<T> result=ScopedViewReadinessPriority.interleave(preferred,oldest,start,slots);
  if(ENABLED){
   INTERLEAVED.set(true);ArrayList<WeakReference<Object>> plan=PLAN.get();ArrayList<String> classes=CLASS.get();
   if(slots>PLAN_CAP)System.out.println("P121_SOURCE_PLAN_CAPPED");
   for(int i=0;i<Math.min(slots,PLAN_CAP);i++){plan.add(new WeakReference<Object>(result.get(i)));classes.add(((start+i)&7)==7?"oldest":"preferred");}
  }
  return result;
 }
 public static void submit(Object candidate,Chunk c,ChunkGenerationTask task,int ordinaryScore){
  State5Trace.submit(c,task);
  int x=c.getX(),z=c.getZ(),state=task.stableState().getNativeId();
  var critical=state==0?CRITICAL_PLAN.get().get(key(x,z)):null;
  if(critical==null&&(!watched(x,z)||(state!=0&&state!=2)))return;
  String lane=INTERLEAVED.get()?"overflow":"ordinary";int slot=-1;
  ArrayList<WeakReference<Object>> plan=PLAN.get();for(int i=0;i<plan.size();i++)if(plan.get(i).get()==candidate){lane=CLASS.get().get(i);slot=i;break;}
  Integer debt=(state==0?TERRAIN_SCORE:ANCHOR_SCORE).get().get(key(x,z));
  if(critical!=null){
   long n=CRITICAL_COUNT.incrementAndGet();
   if(n<=512)System.out.printf("P121_CRITICAL_TERRAIN_SUBMIT n=%d enabled=%b terrain=%d,%d source=%d,%d target=%d,%d lane=%s slot=%d score=%d sampleAgeUs=%d%n",n,ScopedViewReadinessPriority.CRITICAL_ENABLED,x,z,(int)(critical.source()>>32),(int)critical.source(),(int)(critical.target()>>32),(int)critical.target(),lane,slot,debt,(System.nanoTime()-critical.sampledAt())/1000);
   else if(n==513)System.out.println("P121_CRITICAL_TERRAIN_CAPPED");
  }
  event("SUBMIT",x,z,state+"/"+task.activeState().getNativeId()+"/"+lane+"/"+slot+"/"+ordinaryScore+"/"+(debt==null?"none":debt));
 }
 public static void entry(Chunk c,ChunkGenerationTask task){
  State5Trace.entry(c,task);
  int state=task.stableState().getNativeId();
  if(state==0||state==2)event("ENTRY",c.getX(),c.getZ(),state+"/"+task.activeState().getNativeId());
 }
 public static boolean isDone(CompletableFuture<?> future,Chunk c,ChunkGenerationTask task){
  boolean result=State5Trace.isDone(future,c,task);int state=task.stableState().getNativeId();
  if(state==0||state==2)event("FUTURE",c.getX(),c.getZ(),state+"/"+result);
  return result;
 }
 public static boolean stateCAS(Chunk c,ChunkGenerationState old,ChunkGenerationState next){
  boolean result=State5Trace.stateCAS(c,old,next);
  int state=old.getNativeId();if(result&&(state==1||state==3))event("STATE",c.getX(),c.getZ(),state+"/"+next.getNativeId());
  return result;
 }
}
