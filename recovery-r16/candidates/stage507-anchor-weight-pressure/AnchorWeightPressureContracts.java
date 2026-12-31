package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.util.*;
/** Actual competing heap lease reproduces the original 2 MiB size-count admission denial;
 * new exact size-only path stages through native buffer, then durable WAL force after release. */
final class AnchorWeightPressureContracts{
 static void req(boolean ok,String m){if(!ok)throw new AssertionError(m);}
 public static void main(String[]args)throws Exception{
  Path root=Path.of(args[0]).toAbsolutePath();Files.createDirectories(root);
  JournalCommittedDiskUsage.registerRoot(root);JournalCommittedDiskUsage.reconcileRoot();
  Path path=root.resolve("anchor.wal");String world="weight-pressure|999|dimension=0";ChunkPos anchor=new ChunkPos(0,0);
  var k=new PlacementKey(world,999,anchor,"GRASS","fixture",0,64,0,0,0);
  var expected=new PlacementRecord(k,List.of(new BlockWrite(0,64,0,0,new byte[]{1,2,3})));
  long baseline=JournalHeapBudget.reservedBytesForTest(),weight=AnchorPlacementWeight.retained(expected);
  String digest;
  try(var journal=new PlacementJournal(path);var buffer=new DiagnosticAnchorPlacementBuffer(journal,world,anchor)){
   journal.appendAnchorStarted(world,anchor);
   boolean staged=false;
   for(int attempt=0;attempt<12&&!staged;attempt++){
    System.gc();Thread.sleep(50);
    long free=JournalHeapBudget.availableBytesForTest();
    long wanted=free-1200000L;
    if(wanted<=0)continue;
    boolean stageAttempted=false;
    try(var competing=JournalHeapBudget.reserve(wanted)){
     long remaining=JournalHeapBudget.availableBytesForTest();
     if(remaining<weight+100000||remaining>=2097152L)continue;
     boolean rejected=false;
     try(var impossible=JournalHeapBudget.reserve(2097152L)){}
     catch(JournalHeapBudget.HeapAdmissionDeniedException denial){rejected=true;}
     if(!rejected)continue;
     long actual=JournalHeapBudget.availableBytesForTest();
     if(actual<weight+100000||actual>=2097152L)continue;
     stageAttempted=true;buffer.stage(expected);staged=true;
     System.out.printf("P121_ANCHOR_WEIGHT_PRESSURE competing=%d available=%d old=2097152 new=%d%n",wanted,actual,weight);
    }catch(JournalHeapBudget.HeapAdmissionDeniedException race){
     if(stageAttempted)throw race;
    }
   }
   req(staged,"actual positive pressure old reserve denial required");
   req(journal.placementsFor(anchor).isEmpty(),"staging leaked durable visibility");
   try{buffer.requireReadyForChunkApply();throw new AssertionError("premature apply");}catch(IllegalStateException expectedFailure){}
   buffer.finish();buffer.requireReadyForChunkApply();
   req(journal.placementsFor(anchor).equals(List.of(expected)),"exact durable placement");
   journal.appendAnchorCompleted(world,anchor);req(journal.isAnchorCompleted(world,anchor),"anchor not complete");
   digest=journal.placementDigestFor(anchor);
  }
  try(var recovered=new PlacementJournal(path)){
   req(recovered.isAnchorCompleted(world,anchor),"cold completion");
   req(recovered.placementsFor(anchor).equals(List.of(expected)),"cold exact record");
   req(recovered.placementDigestFor(anchor).equals(digest),"cold digest");
  }
  req(JournalHeapBudget.reservedBytesForTest()==baseline,"retained pressure lease leak");
  System.out.printf("P121_ANCHOR_WEIGHT_PRESSURE_PASS durable=true cold=true digest=%s%n",digest);
 }
}
