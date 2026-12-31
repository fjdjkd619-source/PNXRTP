package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.util.*;

public final class NativeCompositeWitness {
 static final String W=BoundLocatorWitness.W;
 static GenerationPolicyReceipt.Identity policy(){return BoundLocatorWitness.policy();}
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 interface IO{void run()throws IOException;}
 static void refuse(IO f)throws IOException{try{f.run();throw new AssertionError("expected rejection");}catch(IOException e){System.out.println("REFUSED "+e.getMessage());}}
 static Path logical(Path root){return root.resolve("journal").resolve(policy().worldKeySha256()+".pnxterra.wal");}
 static Path authority(Path root){return root.resolve("journal").resolve("authority");}
 static String receiptSha(Path root)throws IOException{return SealedRegionalWal.sha(Path.of(logical(root)+".generation-policy"));}
 static IncrementalEpoch.Session session(Path root,boolean nativeMode)throws IOException{return new IncrementalEpoch.Session(authority(root),W,receiptSha(root),nativeMode);}
 static PlacementJournal open(Path root,IncrementalEpoch.Session session)throws IOException{return PlacementJournal.openCompositeBoundTailForFixture(logical(root),authority(root),session,policy());}
 static IncrementalEpoch.NativeState nativeState(PlacementJournal.PrefixState p){return new IncrementalEpoch.NativeState(p.sequence(),p.events(),p.placements(),p.owners(),p.started(),p.completed(),p.applied(),p.targetEntries(),p.identityBytes(),p.dedup());}
 static void appendPrefix(IncrementalEpoch.Session s,Path source)throws IOException{
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(source)))){for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,s.last()+1,W))!=null;)s.append(f.raw());}
 }
 static void rollover(Path root,IncrementalEpoch.Session session,Path overlay,IncrementalEpoch.NativeState state)throws IOException{
  session.refreshNativeAfterClose();must(session.last()==state.sequence(),"native closed snapshot watermark");
  session.rollover(IncrementalEpoch.NONE,(p,seg,sha)->CompositeEpoch.prepare(authority(root),p,seg,sha,overlay,state));
 }
 static int child(Path root,String mode)throws Exception{
  var command=new ArrayList<>(List.of(Path.of(System.getProperty("java.home"),"bin","java").toString(),"-XX:ActiveProcessorCount=3","-Xmx2560m"));
  if(mode.equals("crash"))command.add("-Dpnxterra.fixture.haltAfterTailForce=true");
  command.addAll(List.of("-cp",System.getProperty("java.class.path"),NativeCompositeWitness.class.getName(),mode,root.toString()));
  return new ProcessBuilder(command).inheritIO().start().waitFor();
 }
 static void crash(Path root)throws Exception{try(var s=session(root,true);var j=open(root,s)){j.appendPlacement(BoundLocatorWitness.record(3003,null));throw new AssertionError("expected halt");}}
 static void oracle(Path root)throws Exception{
  Path f=root.resolve("oracle").resolve(policy().worldKeySha256()+".pnxterra.wal");
  try(var j=PlacementJournal.openNewWorldImmutableBound(f,policy())){BoundLocatorWitness.snapshot(j,root.resolve("oracle.snapshot"));}
 }
 public static void main(String[]args)throws Exception{
  if(args[0].equals("crash")){crash(Path.of(args[1]));return;}
  if(args[0].equals("oracle")){oracle(Path.of(args[1]));return;}
  Path source=Path.of(args[0]),root=Files.createDirectory(Path.of(args[1]));Path nativePrefix=BoundLocatorSeal.wal(source.resolve("prefix"),policy());var sourceSeal=BoundLocatorSeal.decode(source.resolve("BOUND_SEALED"));
  String prefixSha=SealedRegionalWal.sha(nativePrefix);must(sourceSeal.metadata().identity().walSha().equals(prefixSha),"verified native fixture prefix");
  Files.createDirectory(root.resolve("journal"));GenerationPolicyReceipt.bind(logical(root),policy(),true);Files.createFile(logical(root));String logicalReceipt=receiptSha(root);
  IncrementalEpoch.initialize(authority(root),W,logicalReceipt);String first,second,third;var initial=nativeState(sourceSeal.state());
  try(var s=session(root,false)){
   first=s.tailName();appendPrefix(s,nativePrefix);must(s.last()==initial.sequence(),"exact native prefix");
   s.rollover(IncrementalEpoch.NONE,(p,seg,sha)->CompositeEpoch.prepare(authority(root),p,seg,sha,WritableTailWitness.index(nativePrefix),initial));
  }
  var firstPlacement=BoundLocatorWitness.record(0,null);var actor=firstPlacement.entitySpawns().getFirst();long switched;
  try(var s=session(root,true)){
   second=s.tailName();IncrementalEpoch.NativeState state;Path overlay;try(var j=open(root,s)){
    must(j.lastSequence()==initial.sequence()&&j.appendPlacement(firstPlacement)<=initial.sequence(),"exact composite historical locator duplicate");
    refuse(()->j.appendPlacement(BoundLocatorWitness.record(4000,actor.stableUuid())));
    var records=List.of(BoundLocatorWitness.record(3001,null),BoundLocatorWitness.record(3004,null));var a=records.getFirst().key().anchor();j.appendAnchorStarted(W,a);
    var ids=j.appendPlacementGroupForTest(records);must(ids.size()==2&&j.appendPlacementGroupForTest(records).equals(ids),"native live bound group dedup");
    var targets=new TreeSet<ChunkPos>();for(var p:records)targets.addAll(p.targetChunks());
    var acks=new TreeMap<ChunkPos,String>();for(var n:targets){j.appendAnchorStarted(W,n);j.appendAnchorCompleted(W,n);acks.put(n,j.placementDigestFor(n));}
    j.appendSettledGroupApplied(W,acks);state=j.mountedStateForRolloverFixture();overlay=j.mountedOverlayForFixture();must(state.owners()>initial.owners(),"active owners added");
   }
   rollover(root,s,overlay,state);switched=state.sequence();
  }
  try(var s=session(root,true)){must(s.current().sealedFrames()==switched&&s.current().epoch()==2,"native rollover atomically advanced");third=s.tailName();try(var j=open(root,s)){
    must(j.lastSequence()==switched&&j.placementsFor(firstPlacement.key().anchor()).contains(firstPlacement),"exact native historical payload after rollover");
    long n=j.lastSequence();refuse(()->j.appendPlacement(BoundLocatorWitness.record(4001,BoundLocatorWitness.record(3001,null).entitySpawns().getFirst().stableUuid())));must(j.lastSequence()==n,"global actor owner across rollover");
  }}
  must(child(root,"crash")==97,"native force before derived crash on newly selected epoch");
  IncrementalEpoch.NativeState finalState;
  try(var s=session(root,true)){
   // An incomplete physical header suffix must be left to native recovery,
   // not prematurely rejected by the authority root reader.
   Path active=s.activePath();try(var ch=FileChannel.open(active,StandardOpenOption.APPEND,StandardOpenOption.WRITE)){ch.write(ByteBuffer.allocate(4).putInt(0x50584a31).flip());ch.force(true);}
   Path overlay;try(var j=open(root,s)){
    must(j.stats().recoveredTailBytes()==4&&j.lastSequence()==switched+1&&j.appendPlacement(BoundLocatorWitness.record(3003,null))==switched+1,"native forced crash plus torn suffix recovery");
    refuse(()->j.appendPlacement(BoundLocatorWitness.record(4002,BoundLocatorWitness.record(3003,null).entitySpawns().getFirst().stableUuid())));
    finalState=j.mountedStateForRolloverFixture();overlay=j.mountedOverlayForFixture();
   }
   rollover(root,s,overlay,finalState);
  }
  try(var s=session(root,true);var j=open(root,s)){
   must(s.current().epoch()==3&&j.lastSequence()==finalState.sequence(),"native final seal root");
   BoundLocatorWitness.snapshot(j,root.resolve("active.snapshot"));
  }
  Path oracle=Files.createDirectory(root.resolve("oracle")).resolve(policy().worldKeySha256()+".pnxterra.wal");GenerationPolicyReceipt.bind(oracle,policy(),true);
  try(var out=Files.newOutputStream(oracle,StandardOpenOption.CREATE_NEW)){for(String f:List.of(first,second,third))Files.copy(authority(root).resolve(f),out);}
  must(child(root,"oracle")==0&&Files.mismatch(root.resolve("active.snapshot"),root.resolve("oracle.snapshot"))==-1,"exact independent full native bound oracle");
  must(SealedRegionalWal.sha(nativePrefix).equals(prefixSha)&&receiptSha(root).equals(logicalReceipt)&&SealedRegionalWal.sha(authority(root).resolve(first)).equals(prefixSha)&&Files.size(logical(root))==0,"original prefix, logical identity untouched");
  System.out.printf(Locale.ROOT,"NATIVE_COMPOSITE_BOUND_ROLLOVER_PASS initial=%d final=%d epochs=3 owners=%d exactSnapshotBytes=%d forcedCrash=true tornSuffix=true actorOwnership=true logicalRootPreserved=true%n",initial.sequence(),finalState.sequence(),finalState.owners(),Files.size(root.resolve("active.snapshot")));
 }
}
