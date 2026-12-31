package org.powernukkitx.terra.crosschunk.journal;
final class TargetDigestEnvelopeContracts{
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  long before=JournalHeapBudget.reservedBytesForTest();
  try(var scope=JournalHeapBudget.openTargetDigestScope()){
   must(scope!=null&&JournalHeapBudget.reservedBytesForTest()==before+32L*1024*1024,"one retained target lease");
   for(int i=0;i<128;i++){
    try(var child=JournalHeapBudget.openSelectedLookupEnvelope()){
     try(var phase=JournalHeapBudget.lookupPhase(child,24L*1024*1024)){
      must(JournalHeapBudget.reservedBytesForTest()==before+32L*1024*1024,"child exact no additional reserve");
      try{JournalHeapBudget.targetDigestPhase(1);throw new AssertionError("overlap");}catch(IllegalStateException expected){}
     }
     try(var phase=JournalHeapBudget.lookupPhase(child,16L*1024*1024)){
      must(JournalHeapBudget.reservedBytesForTest()==before+32L*1024*1024,"frame phase");
     }
    }
    try(var raw=JournalHeapBudget.targetDigestPhase(2L*1024*1024)){
     must(JournalHeapBudget.reservedBytesForTest()==before+32L*1024*1024,"raw digest phase");
    }
   }
   try(var child=JournalHeapBudget.openSelectedLookupEnvelope()){
    try(var phase=JournalHeapBudget.lookupPhase(child,40L*1024*1024)){
     must(JournalHeapBudget.reservedBytesForTest()==before+40L*1024*1024,"large fallback exact original");
    }
   }
   must(JournalHeapBudget.reservedBytesForTest()==before,"optional released on large phase");
   try(var child=JournalHeapBudget.openSelectedLookupEnvelope()){
    must(JournalHeapBudget.reservedBytesForTest()==before+32L*1024*1024,"ordinary selected lookup resumes");
   }
  }
  must(JournalHeapBudget.reservedBytesForTest()==before,"all target lease returned");
  try(var scope=JournalHeapBudget.openTargetDigestScope()){
   try{JournalHeapBudget.openTargetDigestScope();throw new AssertionError("nested");}catch(IllegalStateException expected){}
  }
  must(JournalHeapBudget.reservedBytesForTest()==before,"no nested lease retained");
  // reserveWithSamples normally attaches its first exact typed admission
  // observation as suppressed; this must not mask a safe read-only retry
  // after complete scope release. A leaked-phase/other I/O failure must fail.
  try(var scope=JournalHeapBudget.openTargetDigestScope()){
   try(var impossible=JournalHeapBudget.reserveWithSamples(1,()->0L,()->{})){throw new AssertionError("impossible admission");}
  }catch(JournalHeapBudget.HeapAdmissionDeniedException denied){
   must(denied.getSuppressed().length>0&&JournalHeapBudget.canRetryTargetDigestPressure(denied),"ordinary typed denial chain");
   must(JournalHeapBudget.reservedBytesForTest()==before,"scope released before exact retry");
   try(var retry=JournalHeapBudget.reserve(1)){must(JournalHeapBudget.reservedBytesForTest()==before+1,"exact fallback admission");}
   denied.addSuppressed(new IllegalStateException("non-admission close failure"));
   must(!JournalHeapBudget.canRetryTargetDigestPressure(denied),"never hide unrelated suppressed close failure");
  }
  System.out.println("P121_TARGET_DIGEST_CONTRACTS children=128 phases=384 overlapRejected=true largeFallback=true allReturned=true typedChain=true");
 }
}
