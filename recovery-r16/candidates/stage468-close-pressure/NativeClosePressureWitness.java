package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.security.*;import java.nio.charset.StandardCharsets;import java.util.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public final class NativeClosePressureWitness {
 static final long SOFT=1024L*1024,MAINTENANCE=1060L*1024*1024;
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static ChunkPos anchor(int n){return NativeScaleWitness.anchor(n);}
 static void group(PlacementJournal j,int n)throws Exception{
  j.appendAnchorStarted(NativeScaleWitness.W,anchor(n));
  must(j.appendPlacementGroupForTest(NativeScaleWitness.records(n)).size()==32,"actual group");
 }
 static void finish(PlacementJournal j,int n)throws Exception{
  j.appendAnchorCompleted(NativeScaleWitness.W,anchor(n));j.appendChunkApplied(NativeScaleWitness.W,anchor(n),j.placementDigestFor(anchor(n)));
  NativeScaleWitness.check(j,n);
 }
 static String verify(PlacementJournal j,int count)throws Exception{
  must(j.lastSequence()==35L*count,"sequence");
  var md=MessageDigest.getInstance("SHA-256");
  for(int n=0;n<count;n++){NativeScaleWitness.check(j,n);md.update(j.placementDigestFor(anchor(n)).getBytes(StandardCharsets.US_ASCII));}
  return HexFormat.of().formatHex(md.digest());
 }
 public static void main(String[] args)throws Exception{
  Path root=Path.of(".").toRealPath();var policy=NativeScaleWitness.policy();Path dir=root.resolve("journal");Files.createDirectories(dir);
  Path logical=dir.resolve(policy.worldKeySha256()+".pnxterra.wal");GenerationPolicyReceipt.bind(logical,policy,true);
  String digest=null;int count=0;
  try(var j=PlacementJournal.openCompositeRuntimeFixture(logical,policy,NativeScaleWitness.W)){
   for(int n=0;n<512;n++){
    group(j,n);
    if(Files.size(j.path())>=SOFT){
     Path active=j.path();long seq=j.lastSequence();System.gc();Thread.sleep(100);
     long available=JournalHeapBudget.availableBytesForTest(),target=MAINTENANCE-160L*1024*1024;
     long extra=Math.max(0,available-target);
     try(var other=JournalHeapBudget.tryRetainThinEnvelope(extra)){
      long at=JournalHeapBudget.availableBytesForTest();must(at<MAINTENANCE-80L*1024*1024,"sustained competing pressure missing");
      System.out.printf("P121_SOFT_PRESSURE available=%d requested=%d other=%d tail=%d%n",at,MAINTENANCE,extra,Files.size(active));
      finish(j,n);must(j.lastSequence()==seq+2,"durable completion and applied sequence");
      must(j.path().equals(active),"soft roll unexpectedly advanced under sustained reservation");
      System.out.printf("P121_SOFT_DEFER_DURABLE seq=%d tail=%d%n",j.lastSequence(),Files.size(active));
      count=n+1;digest=verify(j,count);
      long bytes=Files.size(active);
      byte[] before=MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(active));
      j.close();
      must(Files.size(active)==bytes,"active native tail size changed on deferred close");
      must(Arrays.equals(before,MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(active))),"active tail bytes changed on deferred close");
      System.out.printf("P121_CLOSE_DEFER_TAIL_EXACT seq=%d bytes=%d sha=%s%n",count*35,bytes,HexFormat.of().formatHex(before));
     }
     break;
    }
    finish(j,n);
   }
   must(count>0,"no soft rollover crossing between native group and completion");
  }
  try(var j=PlacementJournal.openCompositeRuntimeFixture(logical,policy,NativeScaleWitness.W)){
   must(verify(j,count).equals(digest),"exact cold after typed shutdown deferral");
  }
  System.out.printf("P121_CLOSE_PRESSURE_NATIVE_PASS count=%d seq=%d digest=%s%n",count,count*35,digest);
 }
}
