package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.nio.charset.StandardCharsets;import java.security.*;import java.util.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public final class NativeRollPressureWitness {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static String verify(PlacementJournal j)throws Exception{
  var a=NativeScaleWitness.anchor(0);NativeScaleWitness.check(j,0);
  must(j.lastSequence()==35L,"sequence");return j.placementDigestFor(a);
 }
 public static void main(String[] args)throws Exception{
  Path root=Path.of(".").toRealPath();var policy=NativeScaleWitness.policy();Path dir=root.resolve("journal");Files.createDirectories(dir);
  Path logical=dir.resolve(policy.worldKeySha256()+".pnxterra.wal");GenerationPolicyReceipt.bind(logical,policy,true);
  String before;
  try(var j=PlacementJournal.openCompositeRuntimeFixture(logical,policy,NativeScaleWitness.W)){
   var a=NativeScaleWitness.anchor(0);j.appendAnchorStarted(NativeScaleWitness.W,a);
   must(j.appendPlacementGroupForTest(NativeScaleWitness.records(0)).size()==32,"actual group");
   j.appendAnchorCompleted(NativeScaleWitness.W,a);j.appendChunkApplied(NativeScaleWitness.W,a,j.placementDigestFor(a));before=verify(j);
   System.gc();Thread.sleep(100);
   long maintenance=1060L*1024*1024;
   long target=maintenance-48L*1024*1024;
   long available=JournalHeapBudget.availableBytesForTest();
   long extra=Math.max(0,available-target);
   try(var other=JournalHeapBudget.tryRetainThinEnvelope(extra)){
    long at=JournalHeapBudget.availableBytesForTest();
    must(at<maintenance,"pressure not established before native roll");
    System.out.printf("P121_ACTUAL_PRESSURE available=%d requested=%d other=%d%n",at,maintenance,extra);
    j.rolloverCompositeInPlaceForFixture();
    must(verify(j).equals(before),"after pressure roll exact");
   }
  }
  try(var reopened=PlacementJournal.openCompositeRuntimeFixture(logical,policy,NativeScaleWitness.W)){
   must(verify(reopened).equals(before),"cold exact after pressure roll");
  }
  System.out.printf("P121_ROLL_PRESSURE_NATIVE_PASS seq=35 digest=%s%n",before);
 }
}
