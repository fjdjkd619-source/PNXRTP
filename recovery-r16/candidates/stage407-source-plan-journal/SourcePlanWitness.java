package org.powernukkitx.terra.crosschunk.journal;
import java.nio.*;import java.nio.file.*;import java.security.*;import java.util.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public final class SourcePlanWitness{
 static final String W=NativeScaleWitness.W;
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 interface Attempt{void run()throws Exception;}
 static void reject(Attempt a)throws Exception{try{a.run();throw new AssertionError("unexpected success");}catch(java.io.IOException|IllegalArgumentException|IllegalStateException good){}}
 static ChunkPos a(int n){return NativeScaleWitness.anchor(n);}
 static List<PlacementRecord> records(int n){
  var list=new ArrayList<>(NativeScaleWitness.records(n));var anchor=a(n);int x=(anchor.x()+1)*16,z=anchor.z()*16;
  var key=new PlacementKey(W,999,anchor,"remote-only-source","synthetic-plan",anchor.x()*16,68,z,0,32);
  list.add(new PlacementRecord(key,List.of(new BlockWrite(x,68,z,0,new byte[]{1,2,3})),List.of(new BlockEntityIntent(x,68,z,"synthetic-tile",new byte[]{9})),List.of(new PhysicsIntent(x,68,z,true)),List.of(new EntitySpawnIntent(UUID.nameUUIDFromBytes(("actor"+n).getBytes(java.nio.charset.StandardCharsets.UTF_8)),"minecraft:armor_stand",x+.5,68,z+.5,0,0,new byte[]{7}))));
  return List.copyOf(list);
 }
 static String transcript(List<PlacementRecord> records)throws Exception{
  var d=MessageDigest.getInstance("SHA-256");for(var r:records){byte[] raw=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,r));d.update(ByteBuffer.allocate(4).putInt(raw.length).array());d.update(raw);}return HexFormat.of().formatHex(d.digest());
 }
 static String local(int n)throws Exception{return NativeScaleWitness.sha("synthetic staged map "+n);}
 static void check(PlacementJournal j,int n,boolean physicallyCompleted)throws Exception{
  var pos=a(n);var p=j.sourcePlanFixture(W,pos);var rec=records(n);
  must(p!=null&&p.rootCount()==rec.size()&&p.lastOrdinal()==32&&p.transcriptSha256().equals(transcript(rec))&&p.localSha256().equals(local(n)),"exact source proof "+n);
  must(j.isAnchorStarted(W,pos)&&j.isAnchorCompleted(W,pos)==physicallyCompleted,"separate physical marker "+n);
  var found=new HashMap<String,PlacementRecord>();for(var r:j.placementsFor(pos))if(r.key().anchor().equals(pos))found.put(r.key().stableId(),r);
  var remote=new ChunkPos(pos.x()+1,pos.z());for(var r:j.placementsFor(remote))if(r.key().anchor().equals(pos))found.put(r.key().stableId(),r);
  must(found.size()==rec.size(),"exact local+remote-only records");
  for(var r:rec)must(Arrays.equals(PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,r)),PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,found.get(r.key().stableId())))),"exact record");
  long seq=j.lastSequence();reject(()->j.appendPlacement(rec.getFirst()));reject(()->j.appendPlacementGroupForTest(rec.subList(0,2)));must(j.lastSequence()==seq,"late placement refusal before WAL");
  var bytes=PlacementJournal.encodeCurrentEvent(p);must(PlacementJournal.decode(bytes).equals(p),"new native event codec");
  try(var in=new java.io.DataInputStream(new java.io.ByteArrayInputStream(Arrays.copyOfRange(bytes,1,bytes.length)))){must(JournalCheckpoint.readEvent(in).equals(p)&&in.available()==0,"checkpoint codec");}
  byte[] trailing=Arrays.copyOf(bytes,bytes.length+1);reject(()->PlacementJournal.decode(trailing));byte[] old=bytes.clone();old[0]=3;reject(()->PlacementJournal.decode(old));
  var region=RegionalEventRouting.route(p);must(region.sequence()==p.sequence()&&region.owner().equals(RegionalEventRouting.region(W,pos)),"exact source region");
 }
 static void write(PlacementJournal j,int n)throws Exception{
  var pos=a(n);var rec=records(n);var t=j.beginFreshSourcePlanFixture(W,pos);long start=j.lastSequence();
  reject(()->j.appendAnchorCompleted(W,pos));reject(()->j.beginFreshSourcePlanFixture(W,pos));
  reject(()->j.appendPlacementGroupForTest(List.of(rec.get(1),rec.get(0))));must(j.lastSequence()==start,"rejected plan input no WAL");
  var foreign=new java.util.concurrent.atomic.AtomicReference<Throwable>();Thread other=new Thread(()->{try{j.appendPlacement(rec.getFirst());}catch(Throwable ex){foreign.set(ex);}});other.start();other.join();must(foreign.get() instanceof IllegalStateException&&j.lastSequence()==start,"foreign plan owner");
  j.appendPlacement(rec.getFirst());j.appendPlacementGroupForTest(rec.subList(1,33));
  must(j.sourcePlanFixture(W,pos)==null&&!j.isAnchorCompleted(W,pos),"partial source not ready");
  var p=j.finishFreshSourcePlanFixture(t,local(n));must(p.startSequence()==start&&p.sequence()==j.lastSequence(),"marker ordering");
  reject(()->j.finishFreshSourcePlanFixture(t,local(n)));check(j,n,false);
 }
 public static void main(String[] args)throws Exception{
  String phase=args[0];Path root=Path.of(".").toRealPath();var id=NativeScaleWitness.policy();Path dir=root.resolve("journal");Files.createDirectories(dir);Path logical=dir.resolve(id.worldKeySha256()+".pnxterra.wal");
  if(phase.equals("write")){must(!Files.exists(logical,LinkOption.NOFOLLOW_LINKS),"fresh fixture");GenerationPolicyReceipt.bind(logical,id,true);}
  try(var j=PlacementJournal.openCompositeRuntimeFixture(logical,id,W)){
   if(phase.equals("write")){
    // Ordinary legacy-type frames and plan events coexist.
    var regular=a(9000);j.appendAnchorStarted(W,regular);j.appendPlacementGroupForTest(NativeScaleWitness.records(9000));j.appendAnchorCompleted(W,regular);
    write(j,1);write(j,2);
    var empty=a(4);var t=j.beginFreshSourcePlanFixture(W,empty);var p=j.finishFreshSourcePlanFixture(t,local(4));must(p.rootCount()==0&&p.lastOrdinal()==-1&&p.transcriptSha256().equals(transcript(List.of())),"empty proof");
    var abort=a(6);var aborted=j.beginFreshSourcePlanFixture(W,abort);j.appendPlacement(records(6).getFirst());j.abortFreshSourcePlanFixture(aborted);must(j.sourcePlanFixture(W,abort)==null&&!j.isAnchorCompleted(W,abort),"aborted plan");
    must(j.isAnchorCompleted(W,regular),"ordinary completion unchanged");
   }else if(phase.equals("crash")){
    check(j,1,false);check(j,2,false);must(j.sourcePlanFixture(W,a(4)).rootCount()==0,"empty proof cold");
    var t=j.beginFreshSourcePlanFixture(W,a(3));j.appendPlacement(records(3).getFirst());must(j.sourcePlanFixture(W,a(3))==null,"partial not ready");
    System.out.println("SOURCE_PLAN_PARTIAL_CRASH_READY");System.out.flush();Runtime.getRuntime().halt(23);
   }else if(phase.equals("resume")){
    check(j,1,false);check(j,2,false);must(j.isAnchorStarted(W,a(3))&&!j.isAnchorCompleted(W,a(3))&&j.sourcePlanFixture(W,a(3))==null,"crash before marker incomplete");
    reject(()->j.beginFreshSourcePlanFixture(W,a(3)));
    // Fixture demonstrates ordinary WAL retry; this is not a native physical chunk.
    j.appendPlacementGroupForTest(records(3).subList(0,32));j.appendPlacement(records(3).getLast());j.appendAnchorCompleted(W,a(3));
    must(j.sourcePlanFixture(W,a(3))==null&&j.isAnchorCompleted(W,a(3)),"ordinary fallback remains distinct");
    write(j,5);j.appendAnchorCompleted(W,a(1));check(j,1,true);
   }else if(phase.equals("verify")){
    check(j,1,true);check(j,2,false);check(j,5,false);
    must(j.sourcePlanFixture(W,a(4)).rootCount()==0&&j.sourcePlanFixture(W,a(6))==null&&j.sourcePlanFixture(W,a(3))==null&&j.isAnchorCompleted(W,a(3)),"separate durable states");
   }else throw new IllegalArgumentException("unknown phase");
   System.out.printf("SOURCE_PLAN_PHASE_PASS phase=%s seq=%d%n",phase,j.lastSequence());
  }
  System.out.println("SOURCE_PLAN_CLEAN_CLOSE "+phase);
 }
}
