package org.powernukkitx.terra.crosschunk.journal;
import java.io.IOException;
import java.util.concurrent.*;
public final class AnchorStagingWaitContracts{
 static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  long before=JournalHeapBudget.reservedBytesForTest(),size=8L*1024*1024,request=66310;
  var held=JournalHeapBudget.reserveWithSamples(size,()->before+size,()->{});
  JournalHeapBudget.HeapAdmissionDeniedException denial=null;
  try{JournalHeapBudget.reserveWithSamples(request,()->before+size,()->{});throw new AssertionError("expected exact typed refusal");}
  catch(JournalHeapBudget.HeapAdmissionDeniedException expected){denial=expected;}
  var ready=new CountDownLatch(1);Thread releaser=new Thread(()->{
   try{if(!ready.await(2,TimeUnit.SECONDS))throw new AssertionError();Thread.sleep(80);}catch(InterruptedException e){Thread.currentThread().interrupt();}finally{held.close();}
  });releaser.start();ready.countDown();
  try(var lease=JournalHeapBudget.waitForIndependentStaging(request,()->before+size,denial,1_000_000_000L)){
   req(JournalHeapBudget.reservedBytesForTest()==before+request,"exact fresh re-admission");
  }finally{releaser.join();held.close();}
  req(JournalHeapBudget.reservedBytesForTest()==before,"no leak");
  try{JournalHeapBudget.waitForIndependentStaging(request,()->before,denial,50_000_000L);throw new AssertionError("cap bypass");}
  catch(JournalHeapBudget.HeapAdmissionDeniedException expected){req(expected==denial,"original typed denial");}
  try{JournalHeapBudget.waitForIndependentStaging(request,()->{throw new IOException("control sample failure");},denial,50_000_000L);throw new AssertionError("generic I/O suppressed");}
  catch(IOException expected){req(expected.getMessage().equals("control sample failure"),"generic IO propagated");}
  Thread.currentThread().interrupt();
  try{JournalHeapBudget.waitForIndependentStaging(request,()->before+size,denial,50_000_000L);throw new AssertionError("interrupted wait admitted");}
  catch(JournalHeapBudget.HeapAdmissionDeniedException expected){req(expected==denial&&Thread.currentThread().isInterrupted(),"interruption preserved");}
  finally{Thread.interrupted();}
  req(JournalHeapBudget.reservedBytesForTest()==before,"no residual accounting");
  System.out.println("P121_ANCHOR_STAGING_WAIT_CONTRACT exact_lease_retry=true pressure_timeout=true io_fail_closed=true interrupt=true");
 }
}
