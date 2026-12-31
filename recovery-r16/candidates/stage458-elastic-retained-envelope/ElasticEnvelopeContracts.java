package org.powernukkitx.terra.crosschunk.journal;
final class ElasticEnvelopeContracts{
 static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  long before=JournalHeapBudget.reservedBytesForTest();
  try(var lease=JournalHeapBudget.tryRetainThinEnvelope(2L*1024*1024)){
   req(lease.tryGrowIndependentTo(4L*1024*1024),"fresh growth admission");
   req(JournalHeapBudget.reservedBytesForTest()==before+4L*1024*1024,"exact growth accounting");
   req(!lease.tryGrowIndependentTo(Long.MAX_VALUE),"impossible growth rejected");
   req(JournalHeapBudget.reservedBytesForTest()==before+4L*1024*1024,"denied growth unchanged");
   lease.shrinkIndependentTo(1L*1024*1024);req(JournalHeapBudget.reservedBytesForTest()==before+1L*1024*1024,"exact shrink");
  }
  req(JournalHeapBudget.reservedBytesForTest()==before,"lease returned");
  System.out.println("P121_ELASTIC_ENVELOPE_CONTRACTS grow=true deny=true shrink=true release=true");
 }
}
