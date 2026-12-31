package org.powernukkitx.terra.crosschunk.journal;
final class LookupEnvelopeContracts{
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  long before=JournalHeapBudget.reservedBytesForTest();
  try(var e=JournalHeapBudget.openSelectedLookupEnvelope()){
   must(JournalHeapBudget.reservedBytesForTest()==before+32L*1024*1024,"outer exact lease");
   try(var phase=JournalHeapBudget.lookupPhase(e,24L*1024*1024)){
    must(JournalHeapBudget.reservedBytesForTest()==before+32L*1024*1024,"borrow no double count");
    try{JournalHeapBudget.lookupPhase(e,1);throw new AssertionError("overlap accepted");}catch(IllegalStateException expected){}
   }
   try(var phase=JournalHeapBudget.lookupPhase(e,16L*1024*1024)){must(JournalHeapBudget.reservedBytesForTest()==before+32L*1024*1024,"second phase");}
   try(var phase=JournalHeapBudget.lookupPhase(e,40L*1024*1024)){must(JournalHeapBudget.reservedBytesForTest()==before+40L*1024*1024,"large exact fallback");}
   must(JournalHeapBudget.reservedBytesForTest()==before,"fallback release");
   try(var phase=JournalHeapBudget.lookupPhase(e,2L*1024*1024)){must(JournalHeapBudget.reservedBytesForTest()==before+2L*1024*1024,"subsequent normal phase");}
  }
  must(JournalHeapBudget.reservedBytesForTest()==before,"all returned");
  System.out.println("P121_LOOKUP_ENVELOPE_CONTRACTS exact_outer=true no_overlap=true exact_large_fallback=true returned=true");
 }
}
