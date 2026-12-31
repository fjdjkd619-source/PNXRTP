package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.*;
import java.nio.file.*;
import java.util.*;

public final class BoundActualLocatorWitness {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static Path file(Path dir,String world){return dir.resolve(BoundLocatorSeal.sha(world)+".pnxterra.wal");}
 static Path receipt(Path wal){return Path.of(wal+".generation-policy");}
 static GenerationPolicyReceipt.Identity policy(Path wal)throws IOException{
  var lines=Files.readAllLines(receipt(wal));must(lines.size()==7&&lines.get(0).equals("pnxterra-generation-policy-v1")&&lines.get(1).equals("immutable-base-v1"),"exact copied receipt");
  var q=new GenerationPolicyReceipt.Identity(lines.get(2),lines.get(3),lines.get(4),lines.get(5),lines.get(6));GenerationPolicyReceipt.verifyBound(wal,q);return q;
 }
 static Path copyReceipt(Path root,String dir,String world,Path original)throws IOException{
  Path dest=file(Files.createDirectory(root.resolve(dir)),world);Files.copy(receipt(original),receipt(dest));return dest;
 }
 static void concat(Path a,Path b,Path dest)throws IOException{try(var out=Files.newOutputStream(dest,StandardOpenOption.CREATE_NEW)){Files.copy(a,out);Files.copy(b,out);}}
 static PlacementRecord newRecord(String world,int n){
  int x=1600000+n*32,z=1600000;long seed=Long.parseLong(world.split("\\|")[1]);var key=new PlacementKey(world,seed,ChunkPos.fromBlock(x,z),"fixture_actual_copy","bound_tail",x,66,z,0,n);
  UUID uuid=EntitySpawnIntent.deterministicUuid(key.stableId(),0);return new PlacementRecord(key,List.of(new BlockWrite(x,66,z,0,new byte[]{1,2,3})),List.of(new BlockEntityIntent(x,66,z,"Chest",new byte[]{10,0,0,0})),List.of(new PhysicsIntent(x,66,z,true)),List.of(new EntitySpawnIntent(uuid,"minecraft:villager",x+.5,67,z+.5,0,0,new byte[]{10,0,0,0})));
 }
 static void export(Path root,String world)throws IOException{
  Path prefix=file(root.resolve("prefix"),world);var policy=policy(prefix);PlacementJournal.PrefixState state;long start=System.nanoTime();
  try(var j=PlacementJournal.openNewWorldImmutableBound(prefix,policy)){state=j.readOnlyPrefixStateForTest();}
  String sha=SealedRegionalWal.sha(prefix);var m=NativeShardCatalog.build(WritableTailWitness.index(prefix),root.resolve("catalog"),new NativeShardCatalog.Identity(world,sha,state.sequence(),Files.size(prefix)),true);
  var seal=SealedRegionalWal.copyStoppedWal(prefix,root.resolve("segments"),world);var locator=DurablePlacementLocator.build(root.resolve("segments"),seal,root.resolve("locator"),world);
  BoundLocatorSeal.publish(root,new BoundLocatorSeal.Seal(world,policy,m.trust(),locator.trust(),state));
  System.out.printf(Locale.ROOT,"BOUND_ACTUAL_PREFIX_EXPORT sequence=%d stableLocations=%d metadataBytes=%d ms=%.3f%n",state.sequence(),locator.trust().count(),m.trust().shardBytes(),(System.nanoTime()-start)/1e6);
 }
 static Set<ChunkPos> targets(Path root)throws IOException{
  var result=new TreeSet<ChunkPos>();for(String s:Files.readAllLines(root.resolve("targets.txt"))){String[] t=s.split(",");result.add(new ChunkPos(Integer.parseInt(t[0]),Integer.parseInt(t[1])));}return result;
 }
 static void snapshot(PlacementJournal j,Path root,String name,String world)throws IOException{
  try(var out=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(root.resolve(name),StandardOpenOption.CREATE_NEW)))){
   var s=j.stats();for(long x:new long[]{s.lastSequence(),s.eventCount(),s.walBytes(),s.placementCount(),s.startedAnchorCount(),s.completedAnchorCount(),s.appliedChunkCount()})out.writeLong(x);
   for(var t:targets(root)){out.writeInt(t.x());out.writeInt(t.z());var records=j.placementsFor(t);out.writeInt(records.size());for(var p:records){byte[] raw=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,p));out.writeInt(raw.length);out.write(raw);}String d=j.placementDigestFor(t);out.writeUTF(d);out.writeBoolean(j.isChunkApplied(world,t,d));out.writeBoolean(j.isAnchorStarted(world,t));out.writeBoolean(j.isAnchorCompleted(world,t));}
  }
 }
 static int child(String mode,Path root,String world,String sha,boolean halt)throws Exception{
  var cmd=new ArrayList<>(List.of(Path.of(System.getProperty("java.home"),"bin","java").toString(),"-XX:ActiveProcessorCount=3","-Xms512m","-Xmx2560m"));if(halt)cmd.add("-Dpnxterra.fixture.haltAfterTailForce=true");
  cmd.addAll(List.of("-cp",System.getProperty("java.class.path"),BoundActualLocatorWitness.class.getName(),mode,root.toString(),world,sha));return new ProcessBuilder(cmd).inheritIO().start().waitFor();
 }
 public static void main(String[]args)throws Exception{
  if(args[0].equals("export")){export(Path.of(args[1]),args[2]);return;}
  if(args[0].equals("crash")){var root=Path.of(args[1]);String world=args[2];try(var j=BoundLocatorSeal.open(root,world,args[3],policy(file(root.resolve("active"),world)))){j.appendPlacement(newRecord(world,2));throw new AssertionError("halt expected");}}
  if(args[0].equals("oracle")){var root=Path.of(args[1]);String world=args[2];Path full=file(root.resolve("oracle"),world);long t=System.nanoTime();try(var j=PlacementJournal.openNewWorldImmutableBound(full,policy(full))){System.out.printf(Locale.ROOT,"BOUND_ACTUAL_FULL_CONSTRUCTOR_MS %.3f%n",(System.nanoTime()-t)/1e6);snapshot(j,root,"oracle.snapshot",world);}return;}
  Path src=Path.of(args[0]),root=Files.createDirectory(Path.of(args[1]));String world=args[2];var q=policy(src);must(BoundLocatorSeal.sha(world).equals(q.worldKeySha256()),"source exact world binding");String original=SealedRegionalWal.sha(src),originalReceipt=SealedRegionalWal.sha(receipt(src));
  Path prefix=copyReceipt(root,"prefix",world,src),tail=copyReceipt(root,"active",world,src);
  long size=Files.size(src),off=0,seq=0,cut=0;PlacementRecord first=null;var selected=new TreeSet<ChunkPos>();
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(src)));var a=Files.newOutputStream(prefix);var b=Files.newOutputStream(tail)){
   for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,seq+1,world))!=null;){byte[] raw=f.raw();seq++;var event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));
    if(off+raw.length<=size-1048576){a.write(raw);cut++;if(first==null&&event instanceof JournalEvent.PlacementCommitted p)first=p.record();}
    else{b.write(raw);if(event instanceof JournalEvent.ChunkApplied t&&selected.size()<6)selected.add(t.target());}
    off+=raw.length;
   }
  }
  must(cut>10000&&seq>cut&&first!=null,"real historical prefix");selected.addAll(first.targetChunks());selected.addAll(newRecord(world,1).targetChunks());selected.addAll(newRecord(world,2).targetChunks());must(!selected.isEmpty()&&selected.size()<=260,"bounded witness targets");
  Files.write(root.resolve("targets.txt"),selected.stream().map(t->t.x()+","+t.z()).toList());Path check=root.resolve("check.wal");concat(prefix,tail,check);must(SealedRegionalWal.sha(check).equals(original),"exact native source split");Files.delete(check);
  String prefixSha=SealedRegionalWal.sha(prefix);must(child("export",root,world,prefixSha,false)==0,"bound actual prefix export");
  long last;long t=System.nanoTime();try(var j=BoundLocatorSeal.open(root,world,prefixSha,q)){
   System.out.printf(Locale.ROOT,"BOUND_ACTUAL_MOUNT_CONSTRUCTOR_MS %.3f%n",(System.nanoTime()-t)/1e6);
   must(j.lastSequence()==seq&&j.appendPlacement(first)<=cut&&j.lastSequence()==seq,"historical actual stable duplicate");
   var p=newRecord(world,1);var a=p.key().anchor();must(!j.isAnchorStarted(world,a)&&j.placementsFor(a).isEmpty(),"virgin fixture target");
   j.appendAnchorStarted(world,a);j.appendPlacement(p);j.appendAnchorCompleted(world,a);j.appendSettledGroupApplied(world,Map.of(a,j.placementDigestFor(a)));last=j.lastSequence();
  }
  must(child("crash",root,world,prefixSha,true)==97,"crash after native force");
  try(var j=BoundLocatorSeal.open(root,world,prefixSha,q)){must(j.lastSequence()==last+1&&j.appendPlacement(newRecord(world,2))==last+1,"crash duplicate");snapshot(j,root,"active.snapshot",world);}
  Path oracle=copyReceipt(root,"oracle",world,src);concat(prefix,tail,oracle);
  must(child("oracle",root,world,prefixSha,false)==0&&Files.mismatch(root.resolve("active.snapshot"),root.resolve("oracle.snapshot"))==-1,"exact independent actual bound oracle snapshot");
  must(SealedRegionalWal.sha(src).equals(original)&&SealedRegionalWal.sha(receipt(src)).equals(originalReceipt)&&SealedRegionalWal.sha(prefix).equals(prefixSha),"original actual production fixture bytes unchanged");
  System.out.printf(Locale.ROOT,"BOUND_ACTUAL_NATIVE_LOCATOR_PASS frames=%d prefix=%d final=%d selectedTargets=%d exactSnapshotBytes=%d forcedCrash=true sourceUnchanged=true%n",seq,cut,last+1,selected.size(),Files.size(root.resolve("active.snapshot")));
 }
}
