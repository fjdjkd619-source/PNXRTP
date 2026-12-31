package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
final class RollHeapPressureContracts{
 static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  long before=JournalHeapBudget.reservedBytesForTest();
  try(var lease=JournalHeapBudget.tryRetainThinEnvelope(8L*1024*1024)){
   req(JournalHeapBudget.reservedBytesForTest()==before+8L*1024*1024,"initial reserve");
   lease.shrinkIndependentTo(3L*1024*1024);req(JournalHeapBudget.reservedBytesForTest()==before+3L*1024*1024,"exact shrink");
   try{lease.shrinkIndependentTo(4L*1024*1024);throw new AssertionError("growth allowed");}catch(IllegalStateException expected){}
  }
  req(JournalHeapBudget.reservedBytesForTest()==before,"release exact after shrink");
  try{JournalHeapBudget.reserveWithSamples(8L,()->0L,()->{});throw new AssertionError("denial bypass");}
  catch(JournalHeapBudget.HeapAdmissionDeniedException expected){req(expected.getMessage().contains("requested=8"),"diagnostic");}
  System.out.println("P121_ROLL_HEAP_CONTRACTS exact_global_shrink=true growth_refused=true typed_denial=true");
 }
}
