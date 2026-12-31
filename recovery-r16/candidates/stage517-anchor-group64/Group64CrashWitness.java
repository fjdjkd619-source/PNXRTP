package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.util.*;import java.nio.charset.StandardCharsets;import java.security.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
/** Actual native composite force/derived crash with 64 exact cross-target records.
 * Byte/retained bounds unchanged; independently reopen, dedup, settle and reopen. */
final class Group64CrashWitness{
 static final int PREFIX=96,PER=64;static final String W=NativeScaleWitness.W;
 static void req(boolean x,String reason){if(!x)throw new AssertionError(reason);}
 static ChunkPos anchor(int n){return NativeScaleWitness.anchor(n);}
 static ChunkPos special(){return anchor(10000);}
 static ChunkPos other(){return new ChunkPos(special().x()+1,special().z());}
 static List<PlacementRecord> records(int n,boolean cross){
  var a=anchor(n);var rows=new ArrayList<PlacementRecord>(PER);
  for(int i=0;i<PER;i++){
   int x=a.x()*16+i%16,z=a.z()*16+i/16;var k=new PlacementKey(W,999,a,"group64","fixture"+n,x,64,z,0,i);
   byte[] b=new byte[32];new SplittableRandom(n*1000L+i).nextBytes(b);
   var w=new ArrayList<BlockWrite>();w.add(new BlockWrite(x,66,z,0,b));
   if(cross)w.add(new BlockWrite(x+16,67,z,1,b));
   rows.add(new PlacementRecord(k,w));
  }return List.copyOf(rows);
 }
 static void exact(PlacementJournal j,ChunkPos t,List<PlacementRecord> expected)throws Exception{
  var got=j.placementsFor(t);req(got.size()==expected.size(),"record count "+t);
  var map=new TreeMap<String,PlacementRecord>();for(var r:expected)map.put(r.key().stableId(),r);
  for(var r:got)req(r.equals(map.remove(r.key().stableId())),"exact native record");
  req(map.isEmpty()&&j.placementDigestFor(t).equals(PlacementDigest.compute(expected,t)),"exact native digest");
 }
 static void settled(PlacementJournal j,ChunkPos t,List<PlacementRecord> rows)throws Exception{
  exact(j,t,rows);req(j.isChunkApplied(W,t,j.placementDigestFor(t)),"exact native ACK");
 }
 static void finalProof(PlacementJournal j)throws Exception{
  var md=MessageDigest.getInstance("SHA-256");
  for(int n=0;n<PREFIX;n++){var a=anchor(n);settled(j,a,records(n,false));req(j.isAnchorCompleted(W,a),"prefix complete");md.update(j.placementDigestFor(a).getBytes(StandardCharsets.US_ASCII));}
  for(var a:List.of(special(),other())){settled(j,a,records(10000,true));md.update(j.placementDigestFor(a).getBytes(StandardCharsets.US_ASCII));}
  req(j.isAnchorCompleted(W,special())&&j.lastSequence()==PREFIX*(PER+3L)+PER+4,"watermark");
  System.out.printf("P121_GROUP64_FINAL placements=%d seq=%d digest=%s%n",(PREFIX+1)*PER,j.lastSequence(),HexFormat.of().formatHex(md.digest()));
 }
 public static void main(String[] args)throws Exception{
  String phase=args[0];Path root=Path.of(".").toRealPath();var policy=NativeScaleWitness.policy();Path dir=root.resolve("journal");Files.createDirectories(dir);Path logical=dir.resolve(policy.worldKeySha256()+".pnxterra.wal");
  if(phase.equals("prefix")){req(!Files.exists(logical),"fresh only");GenerationPolicyReceipt.bind(logical,policy,true);}
  try(var j=PlacementJournal.openCompositeRuntimeFixture(logical,policy,W)){
   if(phase.equals("prefix")){
    for(int n=0;n<PREFIX;n++){var a=anchor(n);j.appendAnchorStarted(W,a);req(j.appendPlacementGroupForTest(records(n,false)).size()==PER,"native group64");j.appendAnchorCompleted(W,a);j.appendChunkApplied(W,a,j.placementDigestFor(a));}
    req(j.lastSequence()==PREFIX*(PER+3L),"prefix watermark");return;
   }
   if(phase.equals("crash")||phase.equals("control")){
    req(j.lastSequence()==PREFIX*(PER+3L),"before new group");j.appendAnchorStarted(W,special());
    req(j.appendPlacementGroupForTest(records(10000,true)).size()==PER,"new group64");
    if(phase.equals("crash"))throw new AssertionError("expected halt before derived");
   }else if(phase.equals("resume")){
    req(j.lastSequence()==PREFIX*(PER+3L)+PER+1,"forced group exact");
    req(j.isAnchorStarted(W,special())&&!j.isAnchorCompleted(W,special()),"no fake completion");
    for(var a:List.of(special(),other())){exact(j,a,records(10000,true));req(!j.isChunkApplied(W,a,j.placementDigestFor(a)),"no fake applied");}
    long prev=j.lastSequence();var dedup=j.appendPlacementGroupForTest(records(10000,true));req(dedup.size()==PER&&j.lastSequence()==prev,"dedup exact");
    for(int i=0;i<PER;i++)req(dedup.get(i)==PREFIX*(PER+3L)+2+i,"original sequence");
    System.out.println("P121_GROUP64_RESUME exact=64 prior_ack=false dedup=true");
   }else if(phase.equals("verify")){finalProof(j);return;}else throw new AssertionError("phase");
   j.appendAnchorCompleted(W,special());for(var a:List.of(special(),other()))j.appendChunkApplied(W,a,j.placementDigestFor(a));finalProof(j);
  }
 }
}
