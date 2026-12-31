package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.nio.file.*;
import java.util.*;
public final class NativeInPlaceWitness {
 static final String W=BoundLocatorWitness.W;
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void refused(NativeCompositeWitness.IO op)throws java.io.IOException{NativeCompositeWitness.refuse(op);}
 public static void main(String[]args)throws Exception{
  Path source=Path.of(args[0]),root=Files.createDirectory(Path.of(args[1]));var policy=BoundLocatorWitness.policy();Path nativePrefix=BoundLocatorSeal.wal(source.resolve("prefix"),policy);
  var sourceSeal=BoundLocatorSeal.decode(source.resolve("BOUND_SEALED"));var initial=NativeCompositeWitness.nativeState(sourceSeal.state());String prefixSha=SealedRegionalWal.sha(nativePrefix);
  Files.createDirectory(root.resolve("journal"));GenerationPolicyReceipt.bind(NativeCompositeWitness.logical(root),policy,true);Files.createFile(NativeCompositeWitness.logical(root));
  IncrementalEpoch.initialize(NativeCompositeWitness.authority(root),W,NativeCompositeWitness.receiptSha(root));var sealed=new ArrayList<String>();
  try(var s=NativeCompositeWitness.session(root,false)){
   sealed.add(s.tailName());NativeCompositeWitness.appendPrefix(s,nativePrefix);s.rollover(IncrementalEpoch.NONE,(p,seg,sha)->CompositeEpoch.prepare(NativeCompositeWitness.authority(root),p,seg,sha,WritableTailWitness.index(nativePrefix),initial));
  }
  long state;try(var s=NativeCompositeWitness.session(root,true);var j=NativeCompositeWitness.open(root,s)){
   var historical=BoundLocatorWitness.record(0,null);must(j.appendPlacement(historical)<=initial.sequence(),"initial stable original");
   var group=List.of(BoundLocatorWitness.record(3001,null),BoundLocatorWitness.record(3004,null));var targets=new TreeSet<ChunkPos>();for(var p:group){j.appendAnchorStarted(W,p.key().anchor());targets.addAll(p.targetChunks());}
   var ids=j.appendPlacementGroupForTest(group);var acks=new TreeMap<ChunkPos,String>();for(var t:targets){j.appendAnchorStarted(W,t);j.appendAnchorCompleted(W,t);acks.put(t,j.placementDigestFor(t));}j.appendSettledGroupApplied(W,acks);
   sealed.add(s.tailName());Path old=j.path();long seq=j.lastSequence(),start=System.nanoTime();
   j.rolloverCompositeInPlaceForFixture();double firstMs=(System.nanoTime()-start)/1e6;
   must(!j.path().equals(old)&&j.lastSequence()==seq&&s.current().epoch()==2&&j.appendPlacementGroupForTest(group).equals(ids),"same native instance and exact duplicate after first roll");
   refused(()->j.appendPlacement(BoundLocatorWitness.record(4000,group.getFirst().entitySpawns().getFirst().stableUuid())));
   var newer=BoundLocatorWitness.record(3002,null);var a=newer.key().anchor();j.appendAnchorStarted(W,a);long fresh=j.appendPlacement(newer);j.appendAnchorCompleted(W,a);j.appendChunkApplied(W,a,j.placementDigestFor(a));
   sealed.add(s.tailName());old=j.path();state=j.lastSequence();start=System.nanoTime();j.rolloverCompositeInPlaceForFixture();double secondMs=(System.nanoTime()-start)/1e6;
   must(!j.path().equals(old)&&s.current().epoch()==3&&j.lastSequence()==state&&j.appendPlacement(newer)==fresh&&j.placementsFor(a).contains(newer),"second in-place native roll exact");
   System.out.printf(Locale.ROOT,"NATIVE_INPLACE_ROLL_TIMES firstMs=%.3f secondMs=%.3f%n",firstMs,secondMs);
  }
  must(NativeCompositeWitness.child(root,"crash")==97,"actual native forced crash on new active epoch");long finalSeq;
  try(var s=NativeCompositeWitness.session(root,true);var j=NativeCompositeWitness.open(root,s)){
   must(j.lastSequence()==state+1&&j.appendPlacement(BoundLocatorWitness.record(3003,null))==state+1,"native active tail replay");finalSeq=j.lastSequence();sealed.add(s.tailName());j.rolloverCompositeInPlaceForFixture();
   must(s.current().epoch()==4&&j.lastSequence()==finalSeq,"third same-instance roll");BoundLocatorWitness.snapshot(j,root.resolve("active.snapshot"));
  }
  Path oracle=Files.createDirectory(root.resolve("oracle")).resolve(policy.worldKeySha256()+".pnxterra.wal");GenerationPolicyReceipt.bind(oracle,policy,true);
  try(var out=Files.newOutputStream(oracle,StandardOpenOption.CREATE_NEW)){for(String f:sealed)Files.copy(NativeCompositeWitness.authority(root).resolve(f),out);}
  must(NativeCompositeWitness.child(root,"oracle")==0&&Files.mismatch(root.resolve("active.snapshot"),root.resolve("oracle.snapshot"))==-1,"same instance exact native independent oracle");
  must(SealedRegionalWal.sha(nativePrefix).equals(prefixSha)&&SealedRegionalWal.sha(NativeCompositeWitness.authority(root).resolve(sealed.getFirst())).equals(prefixSha),"immutable original bytes");
  System.out.printf(Locale.ROOT,"NATIVE_INPLACE_COMPOSITE_PASS initial=%d final=%d epochs=4 sameInstance=true exactOracle=true forcedCrash=true%n",initial.sequence(),finalSeq);
 }
}
