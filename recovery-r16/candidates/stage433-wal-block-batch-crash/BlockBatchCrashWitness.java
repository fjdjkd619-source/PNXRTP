package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.nio.charset.StandardCharsets;import java.security.*;import java.util.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public final class BlockBatchCrashWitness {
 static final int PREFIX=192, SPECIAL=10000, PER=32;
 static final String W=NativeScaleWitness.W;
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static ChunkPos a(){return NativeScaleWitness.anchor(SPECIAL);}
 static ChunkPos b(){return new ChunkPos(a().x()+1,a().z());}
 static List<PlacementRecord> cross(){
   var out=new ArrayList<PlacementRecord>();
   for(int i=0;i<PER;i++){
    int x=a().x()*16+i%16,z=a().z()*16+i/16;
    var key=new PlacementKey(W,999,a(),"crash_fixture","cross_target",x,67,z,0,i);
    byte[] raw=new byte[32];new SplittableRandom(933000+i).nextBytes(raw);
    out.add(new PlacementRecord(key,List.of(new BlockWrite(x,67,z,0,raw),new BlockWrite(x+16,68,z,1,raw))));
   }return List.copyOf(out);
 }
 static long links(PlacementJournal j)throws Exception{var f=PlacementJournal.class.getDeclaredField("retainedTargetIndexEntries");f.setAccessible(true);return f.getLong(j);}
 static void exact(PlacementJournal j,ChunkPos t,List<PlacementRecord> want)throws Exception{
   var got=j.placementsFor(t);must(got.size()==want.size(),"target count "+t+" got "+got.size());
   var expected=new TreeMap<String,byte[]>();
   for(var p:want)expected.put(p.key().stableId(),PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,p)));
   for(var p:got)must(Arrays.equals(expected.remove(p.key().stableId()),PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,p))),"raw target record mismatch "+t);
   must(expected.isEmpty(),"missing target record");
   must(j.placementDigestFor(t).equals(PlacementDigest.compute(want,t)),"target digest mismatch");
 }
 static String finalDigest(PlacementJournal j)throws Exception{
   var md=MessageDigest.getInstance("SHA-256");
   for(int n=0;n<PREFIX;n++){NativeScaleWitness.check(j,n);md.update(j.placementDigestFor(NativeScaleWitness.anchor(n)).getBytes(StandardCharsets.US_ASCII));}
   exact(j,a(),cross());exact(j,b(),cross());
   for(var t:List.of(a(),b())){String d=j.placementDigestFor(t);must(j.isChunkApplied(W,t,d),"missing exact applied "+t);md.update(d.getBytes(StandardCharsets.US_ASCII));}
   must(j.isAnchorCompleted(W,a()),"completed");
   var s=j.stats();must(s.placementCount()==(PREFIX+1L)*PER&&s.completedAnchorCount()==PREFIX+1L&&s.appliedChunkCount()==PREFIX+2L&&s.lastSequence()==PREFIX*35L+36L,"exact aggregate stats "+s);
   long count=links(j);md.update(Long.toString(count).getBytes(StandardCharsets.US_ASCII));
   System.out.printf("P121_BLOCK_BATCH_FINAL positions=%d placements=%d links=%d seq=%d digest=%s%n",PREFIX+2,s.placementCount(),count,s.lastSequence(),HexFormat.of().formatHex(md.digest()));
   return "";
 }
 public static void main(String[] args)throws Exception{
  String phase=args[0];Path root=Path.of(".").toRealPath();var id=NativeScaleWitness.policy();Path dir=root.resolve("journal");Files.createDirectories(dir);
  Path logical=dir.resolve(id.worldKeySha256()+".pnxterra.wal");
  if(phase.equals("prefix")){must(!Files.exists(logical),"fresh fixture only");GenerationPolicyReceipt.bind(logical,id,true);}
  try(var j=PlacementJournal.openCompositeRuntimeFixture(logical,id,W)){
   if(phase.equals("prefix")){
    for(int n=0;n<PREFIX;n++){var t=NativeScaleWitness.anchor(n);j.appendAnchorStarted(W,t);must(j.appendPlacementGroupForTest(NativeScaleWitness.records(n)).size()==PER,"prefix group");j.appendAnchorCompleted(W,t);j.appendChunkApplied(W,t,j.placementDigestFor(t));}
    must(j.lastSequence()==PREFIX*35L,"prefix seq");NativeScaleWitness.sample(j,PREFIX);
    System.out.printf("P121_BLOCK_BATCH_PREFIX seq=%d links=%d%n",j.lastSequence(),links(j));return;
   }
   if(phase.equals("crash")||phase.equals("control")){
    must(j.lastSequence()==PREFIX*35L,"before crash");j.appendAnchorStarted(W,a());
    var rows=j.appendPlacementGroupForTest(cross());must(rows.size()==PER,"new group");
    if(phase.equals("crash"))throw new AssertionError("halt interstice not reached");
   }else if(phase.equals("resume")){
    must(j.lastSequence()==PREFIX*35L+33L,"exact forced prefix including group "+j.lastSequence());
    must(j.isAnchorStarted(W,a())&&!j.isAnchorCompleted(W,a()),"incorrect completion after partial derived mutation");
    exact(j,a(),cross());exact(j,b(),cross());
    must(!j.isChunkApplied(W,a(),j.placementDigestFor(a()))&&!j.isChunkApplied(W,b(),j.placementDigestFor(b())),"fake ack");
    long prev=j.lastSequence();var repeated=j.appendPlacementGroupForTest(cross());must(repeated.size()==PER&&j.lastSequence()==prev,"dedup after forced crash");
    for(int k=0;k<PER;k++)must(repeated.get(k)==PREFIX*35L+2L+k,"sequence dedup "+k);
    System.out.printf("P121_BLOCK_BATCH_RESUME exact=%d seq=%d links=%d%n",PER,j.lastSequence(),links(j));
   }else if(phase.equals("verify")){finalDigest(j);return;}else throw new AssertionError("unknown phase");
   j.appendAnchorCompleted(W,a());for(var t:List.of(a(),b()))j.appendChunkApplied(W,t,j.placementDigestFor(t));finalDigest(j);
  }
 }
}
