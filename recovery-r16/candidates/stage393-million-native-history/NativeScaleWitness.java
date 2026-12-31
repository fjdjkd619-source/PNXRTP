package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.nio.file.*;import java.nio.charset.StandardCharsets;import java.security.MessageDigest;import java.util.*;
/** Uses native PlacementJournal grouped writes and exact automatic runtime COW roll,
 * not generated terrain or LevelDB. Every phase runs in a new JVM and reopens the same
 * marked disposable logical world. No synthetic COMPLETE or user files. */
public final class NativeScaleWitness {
 static final String W="stress|20261231|dimension=0";
 static final int PER=32;
 static String sha(String v)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(v.getBytes(StandardCharsets.UTF_8)));}
 static GenerationPolicyReceipt.Identity policy()throws Exception{return new GenerationPolicyReceipt.Identity(sha(W),sha("scale synthetic pack"),sha("scale synthetic addons"),sha("scale synthetic config"),sha("scale exact native placement semantics"));}
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static ChunkPos anchor(int n){return new ChunkPos(n%256-128,n/256-128);}
 static List<PlacementRecord> records(int n){
  var a=anchor(n);var list=new ArrayList<PlacementRecord>(PER);
  for(int i=0;i<PER;i++){
   int x=a.x()*16+i%16,z=a.z()*16+i/16;
   var key=new PlacementKey(W,999L,a,"scale_fixture_feature","native_scale",x,66,z,0,i);
   byte[] v=new byte[32];new SplittableRandom((long)n*PER+i).nextBytes(v);
   list.add(new PlacementRecord(key,List.of(new BlockWrite(x,66,z,0,v))));
  }return List.copyOf(list);
 }
 static void check(PlacementJournal j,int n)throws Exception{
  var a=anchor(n);var expected=records(n);var found=j.placementsFor(a);
  must(found.size()==PER,"exact placement count "+n);
  var map=new HashMap<String,byte[]>();for(var p:expected)map.put(p.key().stableId(),PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,p)));
  for(var p:found)must(Arrays.equals(map.remove(p.key().stableId()),PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,p))),"native historical exact bytes "+n);
  must(map.isEmpty(),"missing historical identity "+n);
  var digest=PlacementDigest.compute(expected,a);
  must(digest.equals(j.placementDigestFor(a))&&j.isChunkApplied(W,a,digest)&&j.isAnchorStarted(W,a)&&j.isAnchorCompleted(W,a),"native settled historical target "+n);
 }
 static void sample(PlacementJournal j,int count)throws Exception{
  if(count==0)return;
  var targets=new TreeSet<Integer>();targets.add(0);targets.add(count-1);targets.add(count/2);
  var rand=new SplittableRandom(count);for(int i=0;i<24;i++)targets.add(rand.nextInt(count));
  long start=System.nanoTime();for(int n:targets)check(j,n);
  System.out.printf(Locale.ROOT,"NATIVE_SCALE_SAMPLE anchors=%d checked=%d ms=%.3f%n",count,targets.size(),(System.nanoTime()-start)/1e6);
 }
 public static void main(String[] args)throws Exception{
  int before=Integer.parseInt(args[0]),after=Integer.parseInt(args[1]);must(before>=0&&after>=before&&after<=32768,"bounded phase");
  Path root=Path.of(".").toRealPath();var id=policy();Path dir=root.resolve("journal");
  Files.createDirectories(dir);Path logical=dir.resolve(id.worldKeySha256()+".pnxterra.wal");
  if(before==0&&after>0){must(!Files.exists(logical,LinkOption.NOFOLLOW_LINKS),"new isolated sentinel");GenerationPolicyReceipt.bind(logical,id,true);}
  long begin=System.nanoTime();
  try(var j=PlacementJournal.openCompositeRuntimeFixture(logical,id,W)){
   System.out.printf(Locale.ROOT,"NATIVE_SCALE_OPEN before=%d seq=%d wallMs=%.3f%n",before,j.lastSequence(),(System.nanoTime()-begin)/1e6);
   must(j.lastSequence()==(long)before*(PER+3),"exact prior prefix sequence");sample(j,before);
   long writing=System.nanoTime();
   for(int n=before;n<after;n++){
    var a=anchor(n);var list=records(n);
    j.appendAnchorStarted(W,a);var ids=j.appendPlacementGroupForTest(list);must(ids.size()==PER,"actual grouped write");
    j.appendAnchorCompleted(W,a);String digest=j.placementDigestFor(a);j.appendChunkApplied(W,a,digest);
    if((n+1)%256==0)System.out.printf(Locale.ROOT,"NATIVE_SCALE_PROGRESS anchors=%d seq=%d elapsedMs=%.3f%n",n+1,j.lastSequence(),(System.nanoTime()-writing)/1e6);
   }
   must(j.lastSequence()==(long)after*(PER+3),"exact appended watermark");sample(j,after);
   var stats=j.stats();must(stats.placementCount()==(long)after*PER&&stats.completedAnchorCount()==after&&stats.appliedChunkCount()==after,"actual aggregate counters");
   System.out.printf(Locale.ROOT,"NATIVE_SCALE_PHASE_PASS anchors=%d placements=%d seq=%d appendMs=%.3f%n",after,stats.placementCount(),j.lastSequence(),(System.nanoTime()-writing)/1e6);
  }
  System.out.printf(Locale.ROOT,"NATIVE_SCALE_CLEAN_CLOSE after=%d totalMs=%.3f%n",after,(System.nanoTime()-begin)/1e6);
 }
}
