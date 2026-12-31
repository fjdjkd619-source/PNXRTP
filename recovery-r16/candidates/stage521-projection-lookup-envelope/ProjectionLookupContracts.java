package org.powernukkitx.terra.crosschunk.journal;
final class ProjectionLookupContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception {
  long before=JournalHeapBudget.reservedBytesForTest();
  try(var scope=JournalHeapBudget.openProjectionLookupScope()){
   must(scope!=null&&JournalHeapBudget.reservedBytesForTest()==before+32L*1024*1024,"one fresh");
   for(int i=0;i<128;i++){
    try(var child=JournalHeapBudget.openSelectedLookupEnvelope();var page=JournalHeapBudget.lookupPhase(child,24L*1024*1024)){
     must(JournalHeapBudget.reservedBytesForTest()==before+32L*1024*1024,"borrowed scratch");
    }
    try(var decode=JournalHeapBudget.reserve(2L*1024*1024)){
     must(JournalHeapBudget.reservedBytesForTest()==before+34L*1024*1024,"decoded data independently admitted");
    }
   }
   try(var child=JournalHeapBudget.openSelectedLookupEnvelope();var big=JournalHeapBudget.lookupPhase(child,40L*1024*1024)){
    must(JournalHeapBudget.reservedBytesForTest()==before+40L*1024*1024,"large exact fallback");
   }
  }
  must(JournalHeapBudget.reservedBytesForTest()==before,"all returned");
  try(var scope=JournalHeapBudget.openProjectionLookupScope()){
   try(var impossible=JournalHeapBudget.reserveWithSamples(1,()->0L,()->{})){throw new AssertionError("missing denial");}
  }catch(JournalHeapBudget.HeapAdmissionDeniedException denied){
   var wrapped=new IllegalStateException("read target",denied);
   must(JournalHeapBudget.canRetryProjectionPressure(wrapped),"pure typed");
   wrapped.addSuppressed(new IllegalStateException("leak"));
   must(!JournalHeapBudget.canRetryProjectionPressure(wrapped),"close error");
   must(JournalHeapBudget.reservedBytesForTest()==before,"released before retry");
  }
  must(!JournalHeapBudget.canRetryProjectionPressure(new IllegalStateException("bad data",new java.io.IOException("bad sha"))),"generic forbidden");
  System.out.println("P121_PROJECTION_LOOKUP_CONTRACTS PASS selected=128 independentDecode=128 allReturned=true");
 }
}
