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
  int x,z;if(n<2500){x=(n%32-16)*16;z=((n/32)%8-4)*16;}else if(n==3002){x=1600;z=1600;}else{x=15;z=0;}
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
 public static void main(String[]args)throws Exception{
  if(args[0].equals("child")){mainChild(Path.of(args[1]),args[2]);return;}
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
  PlacementJournal.PrefixState state;try(var j=PlacementJournal.openNewWorldImmutableBound(prefix,policy())){state=j.readOnlyPrefixStateForTest();must(state.sequence()==cut&&state.owners()>0,"bound prefix has actual actor ownership");}
  String prefixSha=SealedRegionalWal.sha(prefix);
  Path idx=WritableTailWitness.index(prefix);var metadata=NativeShardCatalog.build(idx,root.resolve("catalog"),new NativeShardCatalog.Identity(W,prefixSha,cut,Files.size(prefix)),true);
  must(!Files.exists(root.resolve("catalog/shards/placements")),"no ephemeral pointer copied into historical catalog");
  var segment=SealedRegionalWal.copyStoppedWal(prefix,root.resolve("segments"),W);
  var locator=DurablePlacementLocator.build(root.resolve("segments"),segment,root.resolve("locator"),W);
  BoundLocatorSeal.publish(root,new BoundLocatorSeal.Seal(W,policy(),metadata.trust(),locator.trust(),state));
  String sealSha=SealedRegionalWal.sha(root.resolve("BOUND_SEALED"));
  var first=record(0,null);var actor=first.entitySpawns().getFirst();var targets=new TreeSet<ChunkPos>();targets.addAll(first.targetChunks());
  long last;try(var j=BoundLocatorSeal.open(root,W,prefixSha,policy())){
   must(j.lastSequence()==seq,"native bound mount sequence");
   long before=Files.size(tail);
   must(j.appendPlacement(first)<=cut&&j.lastSequence()==seq&&Files.size(tail)==before,"historical stable ID exact duplicate");
   refuse(()->j.appendPlacement(record(4000,actor.stableUuid())));must(Files.size(tail)==before,"prefix actor ownership rejection before WAL");
   var grouped=List.of(record(3001,null),record(3002,null));for(var p:grouped)j.appendAnchorStarted(W,p.key().anchor());
   var inserted=j.appendPlacementGroupForTest(grouped);must(inserted.size()==2&&inserted.get(1)>inserted.get(0),"bound grouped append");
   must(j.appendPlacementGroupForTest(grouped).equals(inserted),"bound group idempotence");
   for(var p:grouped){targets.addAll(p.targetChunks());j.appendAnchorCompleted(W,p.key().anchor());}
   var acks=new TreeMap<ChunkPos,String>();for(var t:targets)acks.put(t,j.placementDigestFor(t));
   j.appendSettledGroupApplied(W,acks);
   long now=Files.size(tail);refuse(()->j.appendPlacement(record(4001,grouped.getFirst().entitySpawns().getFirst().stableUuid())));must(Files.size(tail)==now,"tail actor owner rejected before WAL");
   refuse(()->j.compact());last=j.lastSequence();
  }
  String java=Path.of(System.getProperty("java.home"),"bin","java").toString();var child=new ProcessBuilder(java,"-XX:ActiveProcessorCount=3","-Xmx2560m","-Dpnxterra.fixture.haltAfterTailForce=true","-cp",System.getProperty("java.class.path"),BoundLocatorWitness.class.getName(),"child",root.toString(),prefixSha).inheritIO().start();
  must(child.waitFor()==97,"force before derived crash");var crashRecord=record(3003,null);targets.addAll(crashRecord.targetChunks());
  try(var j=BoundLocatorSeal.open(root,W,prefixSha,policy())){
   must(j.lastSequence()==last+1&&j.appendPlacement(crashRecord)==last+1,"bound crash replay and dedup");
   long n=Files.size(tail);refuse(()->j.appendPlacement(record(4002,crashRecord.entitySpawns().getFirst().stableUuid())));must(Files.size(tail)==n,"durable actor owner after crash");
  }
  Path oracle=freshBound(root,"oracle");concat(prefix,tail,oracle);
  try(var j=BoundLocatorSeal.open(root,W,prefixSha,policy());var ref=PlacementJournal.openNewWorldImmutableBound(oracle,policy())){
   WritableTailWitness.parity(j,ref,targets);must(j.placementsFor(first.key().anchor()).contains(first),"historical exact blockentity/physics/actor payload");
  }
  var wrong=new GenerationPolicyReceipt.Identity(policy().worldKeySha256(),"0".repeat(64),policy().addonsSha256(),policy().configSha256(),policy().engineSemanticsSha256());
  refuse(()->{try(var j=BoundLocatorSeal.open(root,W,prefixSha,wrong)){}});
  must(SealedRegionalWal.sha(source).equals(originalSHA)&&SealedRegionalWal.sha(prefix).equals(prefixSha)&&SealedRegionalWal.sha(root.resolve("BOUND_SEALED")).equals(sealSha),"source and authority unchanged");
  System.out.printf(Locale.ROOT,"BOUND_LOCATOR_NATIVE_FIXTURE_PASS frames=%d prefix=%d final=%d stableLocations=%d prefixActors=%d exactTargets=%d grouped=true actorCollision=true crash=true noHistoricalSpoolPointer=true exactNativeParity=true%n",seq,cut,last+1,locator.trust().count(),state.owners(),targets.size());
 }
}
