package org.powernukkitx.level.generator;

import java.nio.charset.StandardCharsets;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.LongAdder;

/** Stage642 observation only. No queue, root, wake, state or task ownership retained. */
public final class ControllerChurnTrace {
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.controllerChurnTrace");
 private static final AtomicLong SEQ=new AtomicLong(), OUT=new AtomicLong();
 private static final LongAdder CALLS=new LongAdder(), CAS=new LongAdder(), DIRTY_ADDS=new LongAdder(), DIRTY_DUP=new LongAdder();
 private static final ConcurrentHashMap<String,LongAdder> ORIGINS=new ConcurrentHashMap<>();
 private static final ThreadLocal<Run> LOCAL=ThreadLocal.withInitial(Run::new);
 private static final class Run {
  boolean running,pass;
  long begin,runs,passes,activeGate,pendingGate,guarded,otherGate,polled,launches,dirty,stable,drive,enqueue,selfWake,zeroLaunch,zeroObserved,productive,aborted,runNs;
  int low,active,pending;
  long pPoll,pLaunch,pDirty,pStable,pDrive,pEnqueue,pSelf;
 }
 private static void emit(String line){byte[] b=(line+"\n").getBytes(StandardCharsets.UTF_8);System.out.write(b,0,b.length);}
 public static void origin(String method){if(ENABLED)ORIGINS.computeIfAbsent(method,k->new LongAdder()).increment();}
 public static void call(){if(ENABLED)CALLS.increment();}
 public static void acquired(boolean ok){if(ENABLED&&ok)CAS.increment();}
 public static void dirtyAdd(boolean added){if(ENABLED)(added?DIRTY_ADDS:DIRTY_DUP).increment();}
 public static void runBegin(){
  if(!ENABLED)return;
  Run r=LOCAL.get();
  // An exceptional scheduler return is not claimed to be a completed run.
  if(r.running){r.aborted++;r.pass=false;}
  r.running=true;r.begin=System.nanoTime();
 }
 public static void refillBegin(int low){
  if(!ENABLED)return;
  Run r=LOCAL.get();if(!r.running)return;
  if(r.pass){r.aborted++;r.pass=false;}
  r.pass=true;r.low=low;r.active=-1;r.pending=-1;
  r.pPoll=r.pLaunch=r.pDirty=r.pStable=r.pDrive=r.pEnqueue=r.pSelf=0;
 }
 public static void active(int n){if(ENABLED){Run r=LOCAL.get();if(r.pass)r.active=n;}}
 public static void pending(int n){if(ENABLED){Run r=LOCAL.get();if(r.pass)r.pending=n;}}
 public static void polled(Object o){if(ENABLED&&o!=null){Run r=LOCAL.get();if(r.pass)r.pPoll++;}}
 public static void launched(boolean ok){if(ENABLED&&ok){Run r=LOCAL.get();if(r.pass)r.pLaunch++;}}
 public static void removed(boolean ok){if(ENABLED&&ok){Run r=LOCAL.get();if(r.pass)r.pDirty++;}}
 public static void stable(){if(ENABLED){Run r=LOCAL.get();if(r.pass)r.pStable++;}}
 public static void drove(){if(ENABLED){Run r=LOCAL.get();if(r.pass)r.pDrive++;}}
 public static void enqueued(){if(ENABLED){Run r=LOCAL.get();if(r.pass)r.pEnqueue++;}}
 public static void selfWake(){if(ENABLED){Run r=LOCAL.get();if(r.pass)r.pSelf++;}}
 public static void refillEnd(){
  if(!ENABLED)return;
  Run r=LOCAL.get();if(!r.running||!r.pass)return;
  r.pass=false;r.passes++;
  if(r.active<0)r.guarded++;
  else if(r.active>=r.low)r.activeGate++;
  else if(r.pending==0)r.pendingGate++;
  else r.otherGate++;
  r.polled+=r.pPoll;r.launches+=r.pLaunch;r.dirty+=r.pDirty;r.stable+=r.pStable;r.drive+=r.pDrive;r.enqueue+=r.pEnqueue;r.selfWake+=r.pSelf;
  if(r.pLaunch==0)r.zeroLaunch++;else r.productive++;
  if(r.pPoll+r.pLaunch+r.pDirty+r.pStable+r.pDrive+r.pEnqueue+r.pSelf==0)r.zeroObserved++;
 }
 public static void runEnd(){
  if(!ENABLED)return;
  Run r=LOCAL.get();if(!r.running)return;
  if(r.pass){r.aborted++;r.pass=false;}
  long end=System.nanoTime();r.running=false;r.runs++;r.runNs+=end-r.begin;
  long n=SEQ.incrementAndGet();
  if(r.runs>8&&(r.runs&15L)!=0)return;
  long out=OUT.incrementAndGet();
  if(out>4096){if(out==4097)emit("P121_CONTROLLER_CHURN_CAPPED");return;}
  var origins=new java.util.TreeMap<String,Long>();
  ORIGINS.forEach((k,v)->origins.put(k,v.sum()));
  String originText=origins.entrySet().stream().map(e->e.getKey()+":"+e.getValue()).collect(java.util.stream.Collectors.joining(","));
  emit("P121_CONTROLLER_CHURN n="+n+" tid="+Thread.currentThread().threadId()+" beginNs="+r.begin+" endNs="+end+
   " runs="+r.runs+" passes="+r.passes+" activeGate="+r.activeGate+" pendingGate="+r.pendingGate+" guarded="+r.guarded+" otherGate="+r.otherGate+
   " polled="+r.polled+" launches="+r.launches+" dirty="+r.dirty+" stable="+r.stable+" drive="+r.drive+" enqueue="+r.enqueue+" selfWake="+r.selfWake+
   " zeroLaunch="+r.zeroLaunch+" zeroObserved="+r.zeroObserved+" productive="+r.productive+" aborted="+r.aborted+" runNs="+r.runNs+
   " schedule="+CALLS.sum()+" cas="+CAS.sum()+" dirtyAdds="+DIRTY_ADDS.sum()+" dirtyDup="+DIRTY_DUP.sum()+" origins="+(originText.isEmpty()?"-":originText));
 }
}
