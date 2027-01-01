package org.powernukkitx.level.generator;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

public final class ScheduleReadBeforeCasContracts {
 public static void main(String[] args)throws Exception{
  for(boolean enabled:new boolean[]{false,true}){
   AtomicBoolean running=new AtomicBoolean();
   for(int i=0;i<100_000;i++){
    if(ScheduleReadBeforeCas.attempt(running,enabled)!=2||!running.get())throw new AssertionError("free owner");
    if(ScheduleReadBeforeCas.attempt(running,enabled)!=(enabled?0:1)||!running.get())throw new AssertionError("busy owner");
    running.set(false);
   }
   ExecutorService pool=Executors.newFixedThreadPool(8);
   try {
    for(int trial=0;trial<1000;trial++){
     running.set(false);
     AtomicBoolean requested=new AtomicBoolean();
     CountDownLatch start=new CountDownLatch(1);
     AtomicInteger winners=new AtomicInteger(),attempts=new AtomicInteger();
     Future<?>[] calls=new Future<?>[8];
     for(int i=0;i<calls.length;i++)calls[i]=pool.submit(()->{try{
       start.await();
       requested.set(true); // exact native protocol
       int outcome=ScheduleReadBeforeCas.attempt(running,enabled);
       if(outcome==2)winners.incrementAndGet();
       if(outcome!=0)attempts.incrementAndGet();
     }catch(InterruptedException e){Thread.currentThread().interrupt();throw new RuntimeException(e);}});
     start.countDown();
     for(Future<?> call:calls)call.get(5,TimeUnit.SECONDS);
     if(!requested.get()||!running.get()||winners.get()!=1||attempts.get()<1||attempts.get()>8||(!enabled&&attempts.get()!=8))throw new AssertionError("contention");
     // Existing owner's finally: release then retry when request outstanding.
     running.set(false);
     if(!requested.get()||ScheduleReadBeforeCas.attempt(running,enabled)!=2)throw new AssertionError("native finally retry");
    }
   }finally{pool.shutdownNow();}
  }
  System.out.println("P121_SCHEDULE_READ_CAS_CONTRACT exact=true contended=true wakeRetry=true");
 }
}
