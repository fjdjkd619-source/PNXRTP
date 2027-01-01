package org.powernukkitx.level.generator;

import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

public final class ReadyLightingLaneContracts {
 static void require(boolean b,String why){if(!b)throw new AssertionError(why);}
 static void await(CountDownLatch l){try{require(l.await(5,TimeUnit.SECONDS),"latch timeout");}catch(InterruptedException e){Thread.currentThread().interrupt();throw new AssertionError(e);}}
 static void join(Thread t)throws Exception{t.join(5000);require(!t.isAlive(),"producer hung");}
 static void idle()throws Exception{
  long end=System.nanoTime()+5_000_000_000L;
  while(System.nanoTime()<end){
   if(CompletionDispatch.OUTSTANDING.get()==0&&CompletionDispatch.LANE.getActiveCount()==0&&CompletionDispatch.LANE.getQueue().isEmpty())return;
   Thread.sleep(2);
  }
  throw new AssertionError("lane failed to drain");
 }
 public static void main(String[] args)throws Exception{
  require(CompletionDispatch.ENABLED&&CompletionDispatch.CAP==16,"existing enabled completion lane");
  require(CompletionDispatch.LANE.getCorePoolSize()==1&&CompletionDispatch.LANE.getMaximumPoolSize()==1,"existing one worker");
  try(var original=new ForkJoinPool(2)){
   idle();
   require(!CompletionDispatch.tryIdleLighting(()->{throw new AssertionError("closed root ran");},()->false),"closing/current predicate");
   CountDownLatch gateHeld=new CountDownLatch(1),gateRelease=new CountDownLatch(1);
   Thread holder=new Thread(()->{
    CompletionDispatch.ADMISSION.lock();try{gateHeld.countDown();await(gateRelease);}finally{CompletionDispatch.ADMISSION.unlock();}
   });holder.start();await(gateHeld);
   require(!CompletionDispatch.tryIdleLighting(()->{throw new AssertionError("contended root ran");},()->true),"nonblocking admission fallback");
   gateRelease.countDown();join(holder);
   // Two actual simultaneous lighting producers cannot both reserve an idle lane.
   CountDownLatch go=new CountDownLatch(1),entered=new CountDownLatch(1),release=new CountDownLatch(1),completed=new CountDownLatch(2);
   AtomicInteger wins=new AtomicInteger();AtomicLong laneId=new AtomicLong();List<Integer> order=Collections.synchronizedList(new ArrayList<>());
   Runnable lighting=()->{
    require(Thread.currentThread().getName().equals("PNX-Terra-completion-admission"),"wrong lane thread");
    laneId.set(Thread.currentThread().threadId());entered.countDown();await(release);
   };
   Runnable producer=()->{await(go);if(CompletionDispatch.tryIdleLighting(lighting,()->true))wins.incrementAndGet();};
   Thread a=new Thread(producer),b=new Thread(producer);a.start();b.start();go.countDown();join(a);join(b);await(entered);
   require(wins.get()==1&&CompletionDispatch.OUTSTANDING.get()==1,"single reservation");
   for(int i=1;i<=2;i++){int q=i;CompletionDispatch.route(original,()->{
    require(Thread.currentThread().threadId()==laneId.get(),"new worker or bypass");
    order.add(q);completed.countDown();
   },true,i,0);}
   require(CompletionDispatch.OUTSTANDING.get()==3,"tracked completion queue");
   require(!CompletionDispatch.tryIdleLighting(()->{throw new AssertionError("overtook completion");},()->true),"no lighting overtakes queued completion");
   release.countDown();await(completed);idle();require(order.equals(List.of(1,2)),"existing completion FIFO");
   // Race one ordinary completion producer against one lighting producer. At most
   // one opportunistic task; whichever admitted first completes before the other.
   CountDownLatch start=new CountDownLatch(1),bothDone=new CountDownLatch(2),racedRelease=new CountDownLatch(1),racedEnter=new CountDownLatch(1);
   AtomicBoolean accepted=new AtomicBoolean();AtomicInteger lightRuns=new AtomicInteger(),completionRuns=new AtomicInteger();
   Runnable l=()->{lightRuns.incrementAndGet();racedEnter.countDown();await(racedRelease);bothDone.countDown();};
   Runnable c=()->{completionRuns.incrementAndGet();racedEnter.countDown();await(racedRelease);bothDone.countDown();};
   Thread lp=new Thread(()->{await(start);if(CompletionDispatch.tryIdleLighting(l,()->true))accepted.set(true);else original.execute(l);});
   Thread cp=new Thread(()->{await(start);CompletionDispatch.route(original,c,true,0,1);});
   lp.start();cp.start();start.countDown();join(lp);join(cp);await(racedEnter);racedRelease.countDown();await(bothDone);idle();
   require(lightRuns.get()==1&&completionRuns.get()==1,"each admitted original runnable executed once");
   // Async completion shape: initial task returns after registration, does not
   // await future; later callback may submit completion to the very same lane.
   CompletableFuture<Void> prepared=new CompletableFuture<>();CountDownLatch registered=new CountDownLatch(1),published=new CountDownLatch(1);
   require(CompletionDispatch.tryIdleLighting(()->{
    prepared.whenComplete((v,e)->CompletionDispatch.route(original,published::countDown,true,0,2));registered.countDown();
   },()->true),"async hook admission");
   await(registered);idle();prepared.complete(null);await(published);idle();
   // Lane shutdown is never changed by candidate; it causes original fallback.
   CompletionDispatch.LANE.shutdown();require(!CompletionDispatch.tryIdleLighting(()->{throw new AssertionError("shutdown lane ran");},()->true),"shutdown fallback");
   CountDownLatch fallback=new CountDownLatch(1);CompletionDispatch.route(original,fallback::countDown,true,0,3);await(fallback);
   require(CompletionDispatch.OUTSTANDING.get()==0,"no rejected task retain");
  }
  System.out.println("P121_READY_LIGHT_LANE_CONTRACT_PASS concurrent=true fifo=true idle=true shutdown=true async=true");
 }
}
