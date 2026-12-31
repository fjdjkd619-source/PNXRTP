package org.powernukkitx.level.generator;
import java.util.concurrent.*;import java.util.concurrent.atomic.*;
public final class CompletionDispatchContracts{
 public static void main(String[] args)throws Exception{
  System.setProperty("pnxterra.completion.lane","true");
  ForkJoinPool fallback=new ForkJoinPool(2);
  CountDownLatch blocked=new CountDownLatch(1),started=new CountDownLatch(1),finished=new CountDownLatch(19);
  AtomicIntegerArray calls=new AtomicIntegerArray(19);
  try{
   CompletionDispatch.route(fallback,()->{started.countDown();try{blocked.await();}catch(InterruptedException e){throw new AssertionError(e);}finally{calls.incrementAndGet(0);finished.countDown();}},true,0,0);
   if(!started.await(5,TimeUnit.SECONDS))throw new AssertionError("lane did not start");
   for(int i=1;i<18;i++){int id=i;CompletionDispatch.route(fallback,()->{calls.incrementAndGet(id);finished.countDown();},true,i,0);}
   CompletionDispatch.route(fallback,()->{calls.incrementAndGet(18);finished.countDown();},false,18,0);
   if(CompletionDispatch.ON_LANE.get()!=17||CompletionDispatch.FALLBACK.get()!=1)throw new AssertionError("bounded one lane and fallback");
   blocked.countDown();
   if(!finished.await(10,TimeUnit.SECONDS))throw new AssertionError("lost task");
   for(int i=0;i<19;i++)if(calls.get(i)!=1)throw new AssertionError("callback exactly once "+i);
   System.out.println("P121_COMPLETION_DISPATCH_CONTRACT_PASS");
  }finally{blocked.countDown();CompletionDispatch.LANE.shutdownNow();fallback.shutdownNow();}
 }
}
