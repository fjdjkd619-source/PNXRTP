package org.powernukkitx.level.generator;

import java.lang.ref.WeakReference;
import java.util.*;
import java.util.concurrent.atomic.*;
import org.powernukkitx.level.format.Chunk;

/** Stage628 minimal native exact accepted lighting closure score-delta proof only. No state5/source/worker/projection trace, no new ownership.
 * All original score/interleave calls execute exactly once and only actual post-CAS submit is logged.
 * At most 4096 primitive proof rows per current refill; weak candidate references cleared on exit. */
public final class ExactLightingTrace {
 private static final AtomicBoolean EFFECTIVE=new AtomicBoolean();
 private static final AtomicLong COUNT=new AtomicLong();
 private static final int CAP=512,PLAN_CAP=64;
 private static final ThreadLocal<HashMap<Long,ScopedViewReadinessPriority.LightHint>> CRITICAL=ThreadLocal.withInitial(HashMap::new);
 private static final ThreadLocal<HashMap<Long,Long>> SOURCE=ThreadLocal.withInitial(HashMap::new);
 private static final ThreadLocal<HashMap<Long,Integer>> STATES=ThreadLocal.withInitial(HashMap::new);
 private static final ThreadLocal<HashMap<Long,Integer>> BASES=ThreadLocal.withInitial(HashMap::new);
 private static final ThreadLocal<HashMap<Long,Integer>> SCORES=ThreadLocal.withInitial(HashMap::new);
 private static final ThreadLocal<ArrayList<WeakReference<Object>>> PLAN=ThreadLocal.withInitial(ArrayList::new);
 private static final ThreadLocal<ArrayList<Boolean>> OLDEST=ThreadLocal.withInitial(ArrayList::new);
 private static final ThreadLocal<Boolean> INTERLEAVED=ThreadLocal.withInitial(()->false);
 private ExactLightingTrace(){}
 private static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
 public static void resetPlan(){
  if(!EFFECTIVE.get()&&EFFECTIVE.compareAndSet(false,true))
   System.out.println("P121_EXACT_LIGHT_EFFECTIVE enabled="+ScopedViewReadinessPriority.EXACT_LIGHT_ENABLED);
  CRITICAL.get().clear();SOURCE.get().clear();STATES.get().clear();SCORES.get().clear();BASES.get().clear();PLAN.get().clear();OLDEST.get().clear();INTERLEAVED.set(false);
 }
 static int score(ScopedViewReadinessPriority.Snapshot snapshot,int state,int x,int z,int sourceRadius){
  int base=snapshot.baseScore(state,x,z,sourceRadius);
  int value=snapshot.adjustExactScore(base,state,x,z);
  if(value<base&&(state==0||state==2)){
   long k=key(x,z);
   var proof=snapshot.lightHints().get(k);
   if(proof!=null&&proof.nativeState()==state&&proof.sources().size()==1&&CRITICAL.get().size()<4096){
    long source=proof.sources().iterator().next();
    CRITICAL.get().put(k,proof);SOURCE.get().put(k,source);STATES.get().put(k,state);SCORES.get().put(k,value);BASES.get().put(k,base);
   }
  }
  return value;
 }
 static <T> List<T> interleave(List<T> preferred,List<T> oldest,long start,int slots){
  List<T> result=ScopedViewReadinessPriority.interleave(preferred,oldest,start,slots);
  if(!CRITICAL.get().isEmpty()){
   INTERLEAVED.set(true);
   if(slots>PLAN_CAP)System.out.println("P121_EXACT_LIGHT_PLAN_CAPPED");
   for(int i=0;i<Math.min(slots,PLAN_CAP);i++){
    PLAN.get().add(new WeakReference<Object>(result.get(i)));OLDEST.get().add(((start+i)&7)==7);
   }
  }
  return result;
 }
 public static void submit(Object candidate,Chunk c,ChunkGenerationTask task){
  int state=task.stableState().getNativeId();
  if((state!=0&&state!=2)||CRITICAL.get().isEmpty())return;
  int x=c.getX(),z=c.getZ();long k=key(x,z);var proof=CRITICAL.get().get(k);
  if(proof==null||STATES.get().get(k)!=state)return;long source=SOURCE.get().get(k);
  String lane=INTERLEAVED.get()?"overflow":"ordinary";int slot=-1;
  for(int i=0;i<PLAN.get().size();i++)if(PLAN.get().get(i).get()==candidate){
   lane=OLDEST.get().get(i)?"oldest":"preferred";slot=i;break;
  }
  long n=COUNT.incrementAndGet();
  if(n<=CAP){
   byte[] record=String.format(Locale.ROOT,"P121_EXACT_LIGHT_SUBMIT n=%d enabled=%b state=%d work=%d,%d source=%d,%d target=%d,%d votes=%d lane=%s slot=%d score=%d base=%d remaining=%d sampleAgeUs=%d%n",
    n,ScopedViewReadinessPriority.EXACT_LIGHT_ENABLED,state,x,z,(int)(source>>32),(int)source,(int)(proof.target()>>32),(int)proof.target(),proof.votes(),lane,slot,SCORES.get().get(k),BASES.get().get(k),proof.remaining(),(System.nanoTime()-proof.sampledAt())/1000).getBytes(java.nio.charset.StandardCharsets.UTF_8);
   System.out.write(record,0,record.length);
   if(lane.equals("preferred"))ClosureFollowTrace.track(c,(int)(source>>32),(int)source,(int)(proof.target()>>32),(int)proof.target(),n);
  }
  else if(n==CAP+1)System.out.println("P121_EXACT_LIGHT_CAPPED");
 }
}
