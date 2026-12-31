package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.util.concurrent.atomic.AtomicInteger;
public final class JournalHeapAdmissionContracts {
 static void must(boolean ok){if(!ok)throw new AssertionError("heap admission contract");}
 static final class Samples implements JournalHeapBudget.HeadroomSampler{
  final long[] values;int next;Samples(long...v){values=v;}
  public long sample(){if(next>=values.length)throw new AssertionError("unexpected sample");return values[next++];}
 }
 public static void main(String[]args)throws IOException{
  long M=1024L*1024L;JournalHeapBudget.resetForTest();var gc=new AtomicInteger();
  var fluctuation=new Samples(0,0,2*M);
  try(var lease=JournalHeapBudget.reserveWithSamples(M,fluctuation,gc::incrementAndGet)){must(lease!=null&&JournalHeapBudget.reservedBytesForTest()==M&&gc.get()==0);}
  must(JournalHeapBudget.reservedBytesForTest()==0);
  var afterGc=new Samples(0,0,0,0,2*M);
  try(var lease=JournalHeapBudget.reserveWithSamples(M,afterGc,gc::incrementAndGet)){must(lease!=null&&gc.get()==1);}
  must(JournalHeapBudget.reservedBytesForTest()==0);
  var low=new Samples(0,0,0,0,0,M-1);
  try{JournalHeapBudget.reserveWithSamples(M,low,gc::incrementAndGet);throw new AssertionError("admitted above exact sample");}
  catch(IOException expected){must(expected.getMessage().contains("requested="+M+", available="+(M-1))&&expected.getSuppressed().length==1);}
  try(var parent=JournalHeapBudget.reserveWithSamples(M,new Samples(2*M),gc::incrementAndGet)){
   must(parent!=null);
   try{JournalHeapBudget.reserveWithSamples(M,new Samples(M,M,M,M,M,M),gc::incrementAndGet);throw new AssertionError("double-counted headroom");}
   catch(IOException e){must(e.getMessage().contains("available=0"));}
   must(JournalHeapBudget.reservedBytesForTest()==M);
  }
  must(JournalHeapBudget.reservedBytesForTest()==0);
  System.out.println("P121_HEAP_ADMISSION_CONTRACT_PASS fluctuating sample, post-reclaim sample, exact denial, concurrent reservation accounting, no leaked leases");
 }
}
