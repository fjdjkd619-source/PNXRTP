package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.*;
import java.nio.file.*;
import java.util.*;

public final class BoundLocatorWitness {
 static final String W="test|20261231|dimension=0";
 static GenerationPolicyReceipt.Identity policy(){return new GenerationPolicyReceipt.Identity(BoundLocatorSeal.sha(W),BoundLocatorSeal.sha("fixture pack"),BoundLocatorSeal.sha("fixture addons"),BoundLocatorSeal.sha("fixture config"),BoundLocatorSeal.sha("fixture semantics"));}
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 interface IO{void run()throws IOException;}
 static void refuse(IO f)throws IOException{try{f.run();throw new AssertionError("expected rejection");}catch(IOException e){System.out.println("REFUSED "+e.getMessage());}}
 static PlacementRecord record(int n,UUID override){
  int x,z;if(n<2500){x=(n%32-16)*16;z=((n/32)%8-4)*16;}else if(n==3001||n==3004){x=1615;z=1600;}else if(n==3002){x=1632;z=1600;}else if(n==3003){x=1664;z=1600;}else{x=1696;z=1600;}
  var a=ChunkPos.fromBlock(x,z);var k=new PlacementKey(W,20261231L,a,"fixture_feature","bound_locator",x,66,z,0,n);
  byte[] v=new byte[512];new SplittableRandom(n).nextBytes(v);
  var writes=List.of(new BlockWrite(x,66,z,0,v),new BlockWrite(x+1,67,z,0,v));
  if(n%100!=0&&n<2500)return new PlacementRecord(k,writes);
  UUID uuid=override==null?EntitySpawnIntent.deterministicUuid(k.stableId(),0):override;
  return new PlacementRecord(k,writes,List.of(new BlockEntityIntent(x,66,z,"Chest",new byte[]{10,0,0,0})),List.of(new PhysicsIntent(x+1,67,z,true)),List.of(new EntitySpawnIntent(uuid,"minecraft:villager",x+.5,67,z+.5,0,0,new byte[]{10,0,0,0})));
 }
 static long generate(Path dest)throws IOException{
  var targets=new TreeMap<ChunkPos,List<PlacementRecord>>();var anchors=new TreeSet<ChunkPos>();long seq=0;
  try(var out=Files.newOutputStream(dest,StandardOpenOption.CREATE_NEW)){
   for(int i=0;i<2500;i++){
    var p=record(i,null);var a=p.key().anchor();
    if(anchors.add(a))out.write(SyntheticTailInput.frame(new JournalEvent.AnchorStarted(++seq,W,a)));
    out.write(SyntheticTailInput.frame(new JournalEvent.PlacementCommitted(++seq,p)));
    for(var t:p.targetChunks())targets.computeIfAbsent(t,z->new ArrayList<>()).add(p);
   }
   out.write(SyntheticTailInput.frame(new JournalEvent.PlacementCommitted(++seq,record(0,null))));
   for(var a:anchors)out.write(SyntheticTailInput.frame(new JournalEvent.AnchorCompleted(++seq,W,a)));
   for(var e:targets.entrySet())out.write(SyntheticTailInput.frame(new JournalEvent.ChunkApplied(++seq,W,e.getKey(),PlacementDigest.compute(e.getValue(),e.getKey()))));
  }return seq;
 }
 static Path freshBound(Path root,String name)throws IOException{
  Path dir=Files.createDirectory(root.resolve(name)),p=BoundLocatorSeal.wal(dir,policy());
  GenerationPolicyReceipt.bind(p,policy(),true);return p;
 }
 static void concat(Path a,Path b,Path dest)throws IOException{try(var out=Files.newOutputStream(dest,StandardOpenOption.CREATE_NEW)){Files.copy(a,out);Files.copy(b,out);}}
 static void mainChild(Path root,String prefix)throws IOException{try(var j=BoundLocatorSeal.open(root,W,prefix,policy())){j.appendPlacement(record(3003,null));throw new AssertionError("expected fixture halt");}}
 static void exportPrefix(Path root)throws IOException{
  Path prefix=BoundLocatorSeal.wal(root.resolve("prefix"),policy());
  PlacementJournal.PrefixState state;try(var j=PlacementJournal.openNewWorldImmutableBound(prefix,policy())){state=j.readOnlyPrefixStateForTest();must(state.owners()>0,"bound prefix actor ownership");}
  String prefixSha=SealedRegionalWal.sha(prefix);
  var metadata=NativeShardCatalog.build(WritableTailWitness.index(prefix),root.resolve("catalog"),new NativeShardCatalog.Identity(W,prefixSha,state.sequence(),Files.size(prefix)),true);
  must(!Files.exists(root.resolve("catalog/shards/placements")),"no ephemeral pointer copied into historical catalog");
  var segment=SealedRegionalWal.copyStoppedWal(prefix,root.resolve("segments"),W);
  var locator=DurablePlacementLocator.build(root.resolve("segments"),segment,root.resolve("locator"),W);
  BoundLocatorSeal.publish(root,new BoundLocatorSeal.Seal(W,policy(),metadata.trust(),locator.trust(),state));
 }
 static Set<ChunkPos> targets(){var t=new TreeSet<ChunkPos>();for(int i:new int[]{0,3001,3002,3003,3004})t.addAll(record(i,null).targetChunks());return t;}
 static void snapshot(PlacementJournal j,Path file)throws IOException{
  try(var out=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(file,StandardOpenOption.CREATE_NEW)))){
   var s=j.stats();for(long n:new long[]{s.walBytes(),s.eventCount(),s.placementCount(),s.startedAnchorCount(),s.completedAnchorCount(),s.appliedChunkCount(),s.lastSequence()})out.writeLong(n);
   var targets=targets();out.writeInt(targets.size());
   for(var t:targets){
    out.writeInt(t.x());out.writeInt(t.z());var list=j.placementsFor(t);out.writeInt(list.size());
    for(var p:list){byte[] raw=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,p));out.writeInt(raw.length);out.write(raw);}
    String digest=j.placementDigestFor(t);out.writeUTF(digest);out.writeBoolean(j.isChunkApplied(W,t,digest));out.writeBoolean(j.isAnchorStarted(W,t));out.writeBoolean(j.isAnchorCompleted(W,t));
   }
  }
 }
 static int child(String mode,Path root,String prefix,boolean halt)throws Exception{
  String java=Path.of(System.getProperty("java.home"),"bin","java").toString();
  var cmd=new ArrayList<>(List.of(java,"-XX:ActiveProcessorCount=3","-Xmx2560m"));if(halt)cmd.add("-Dpnxterra.fixture.haltAfterTailForce=true");
  cmd.addAll(List.of("-cp",System.getProperty("java.class.path"),BoundLocatorWitness.class.getName(),mode,root.toString(),prefix));
  return new ProcessBuilder(cmd).inheritIO().start().waitFor();
 }
 public static void main(String[]args)throws Exception{
  if(args[0].equals("child")){mainChild(Path.of(args[1]),args[2]);return;}
  if(args[0].equals("export")){exportPrefix(Path.of(args[1]));return;}
  if(args[0].equals("oracle")){Path root=Path.of(args[1]);try(var j=PlacementJournal.openNewWorldImmutableBound(BoundLocatorSeal.wal(root.resolve("oracle"),policy()),policy())){snapshot(j,root.resolve("oracle.snapshot"));}return;}
  Path root=Files.createDirectory(Path.of(args[0])),source=root.resolve("source.wal"),prefix=freshBound(root,"prefix"),tail=freshBound(root,"active");
  long expected=generate(source),size=Files.size(source),off=0,seq=0,cut=0;
  String originalSHA=SealedRegionalWal.sha(source);
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(source)));var a=Files.newOutputStream(prefix);var b=Files.newOutputStream(tail)){
   for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,seq+1,W))!=null;){
    seq++;byte[] raw=f.raw();if(off+raw.length<=size-1048576){a.write(raw);cut++;}else b.write(raw);off+=raw.length;
   }
  }
  must(seq==expected&&cut>100&&cut<seq,"exact generated split");
  Path check=root.resolve("check.wal");concat(prefix,tail,check);must(SealedRegionalWal.sha(check).equals(originalSHA),"exact full source");Files.delete(check);
  String prefixSha=SealedRegionalWal.sha(prefix);
  // Native global journal root is intentionally exclusive per JVM: export
  // and independent oracle each run in separate child processes.
  must(child("export",root,prefixSha,false)==0,"prefix export child");
  var seal=BoundLocatorSeal.decode(root.resolve("BOUND_SEALED"));var state=seal.state();must(state.sequence()==cut&&state.owners()>0,"exact bound prefix counters");
  String sealSha=SealedRegionalWal.sha(root.resolve("BOUND_SEALED"));
  var first=record(0,null);var actor=first.entitySpawns().getFirst();var targets=new TreeSet<ChunkPos>();targets.addAll(first.targetChunks());
  long last;try(var j=BoundLocatorSeal.open(root,W,prefixSha,policy())){
   must(j.lastSequence()==seq,"native bound mount sequence");
   long before=Files.size(tail);
   must(j.appendPlacement(first)<=cut&&j.lastSequence()==seq&&Files.size(tail)==before,"historical stable ID exact duplicate");
   refuse(()->j.appendPlacement(record(4000,actor.stableUuid())));must(Files.size(tail)==before,"prefix actor ownership rejection before WAL");
   var grouped=List.of(record(3001,null),record(3004,null));for(var p:grouped)j.appendAnchorStarted(W,p.key().anchor());
   var inserted=j.appendPlacementGroupForTest(grouped);must(inserted.size()==2&&inserted.get(1)>inserted.get(0),"bound grouped append");
   must(j.appendPlacementGroupForTest(grouped).equals(inserted),"bound group idempotence");
   for(var p:grouped){targets.addAll(p.targetChunks());j.appendAnchorCompleted(W,p.key().anchor());}
   var separate=record(3002,null);j.appendAnchorStarted(W,separate.key().anchor());j.appendPlacement(separate);j.appendAnchorCompleted(W,separate.key().anchor());targets.addAll(separate.targetChunks());
   var acks=new TreeMap<ChunkPos,String>();for(var p:grouped)for(var t:p.targetChunks())acks.put(t,j.placementDigestFor(t));for(var t:separate.targetChunks())acks.put(t,j.placementDigestFor(t));
   for(var t:acks.keySet()){j.appendAnchorStarted(W,t);j.appendAnchorCompleted(W,t);}
   j.appendSettledGroupApplied(W,acks);
   long now=Files.size(tail);refuse(()->j.appendPlacement(record(4001,grouped.getFirst().entitySpawns().getFirst().stableUuid())));must(Files.size(tail)==now,"tail actor owner rejected before WAL");
   refuse(()->j.compact());last=j.lastSequence();
  }
  must(child("child",root,prefixSha,true)==97,"force before derived crash");var crashRecord=record(3003,null);targets.addAll(crashRecord.targetChunks());
  try(var j=BoundLocatorSeal.open(root,W,prefixSha,policy())){
   must(j.lastSequence()==last+1&&j.appendPlacement(crashRecord)==last+1,"bound crash replay and dedup");
   long n=Files.size(tail);refuse(()->j.appendPlacement(record(4002,crashRecord.entitySpawns().getFirst().stableUuid())));must(Files.size(tail)==n,"durable actor owner after crash");
  }
  Path oracle=freshBound(root,"oracle");concat(prefix,tail,oracle);
  try(var j=BoundLocatorSeal.open(root,W,prefixSha,policy())){
   snapshot(j,root.resolve("active.snapshot"));must(j.placementsFor(first.key().anchor()).contains(first),"historical exact blockentity/physics/actor payload");
  }
  must(child("oracle",root,prefixSha,false)==0&&Files.mismatch(root.resolve("active.snapshot"),root.resolve("oracle.snapshot"))==-1,"exact independent bound native oracle bytes");
  var wrong=new GenerationPolicyReceipt.Identity(policy().worldKeySha256(),"0".repeat(64),policy().addonsSha256(),policy().configSha256(),policy().engineSemanticsSha256());
  refuse(()->{try(var j=BoundLocatorSeal.open(root,W,prefixSha,wrong)){}});
  must(SealedRegionalWal.sha(source).equals(originalSHA)&&SealedRegionalWal.sha(prefix).equals(prefixSha)&&SealedRegionalWal.sha(root.resolve("BOUND_SEALED")).equals(sealSha),"source and authority unchanged");
  System.out.printf(Locale.ROOT,"BOUND_LOCATOR_NATIVE_FIXTURE_PASS frames=%d prefix=%d final=%d stableLocations=%d prefixActors=%d exactTargets=%d grouped=true actorCollision=true crash=true noHistoricalSpoolPointer=true exactNativeParity=true%n",seq,cut,last+1,seal.locator().count(),state.owners(),targets.size());
 }
}
