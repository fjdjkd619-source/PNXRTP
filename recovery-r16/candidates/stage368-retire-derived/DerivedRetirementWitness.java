package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.nio.file.*;
import java.util.*;
public final class DerivedRetirementWitness {
 static final String W=BoundLocatorWitness.W;
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void refused(NativeCompositeWitness.IO op)throws java.io.IOException{NativeCompositeWitness.refuse(op);}
 public static void main(String[]args)throws Exception{
  System.setProperty("pnxterra.fixture.retireDerived","true");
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
   j.rolloverCompositeInPlaceForFixture();must(!Files.exists(Path.of(old+".indexes"))&&!Files.exists(Path.of(old+".scratch")),"retired exact old derived roots after pointer");double firstMs=(System.nanoTime()-start)/1e6;
   must(!j.path().equals(old)&&j.lastSequence()==seq&&s.current().epoch()==2&&j.appendPlacementGroupForTest(group).equals(ids),"same native instance and exact duplicate after first roll");
   refused(()->j.appendPlacement(BoundLocatorWitness.record(4000,group.getFirst().entitySpawns().getFirst().stableUuid())));
   var newer=BoundLocatorWitness.record(3002,null);var a=newer.key().anchor();j.appendAnchorStarted(W,a);long fresh=j.appendPlacement(newer);j.appendAnchorCompleted(W,a);j.appendChunkApplied(W,a,j.placementDigestFor(a));
   sealed.add(s.tailName());old=j.path();state=j.lastSequence();start=System.nanoTime();j.rolloverCompositeInPlaceForFixture();must(!Files.exists(Path.of(old+".indexes"))&&!Files.exists(Path.of(old+".scratch")),"second derived roots retired");double secondMs=(System.nanoTime()-start)/1e6;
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
  // Simulated interruption between durable CURRENT and derived cleanup.
  // Leave a known sealed derived cache, retain active cache sentinel, then
  // startup cleanup selects only sealed names from authenticated root pages.
  try(var session=NativeCompositeWitness.session(root,true)){
   Path authority=NativeCompositeWitness.authority(root);Path stale=Path.of(authority.resolve(sealed.getFirst())+".indexes");
   Files.createDirectories(stale);Files.writeString(stale.resolve("derived-fixture"),"rebuildable");
   Path active=Path.of(session.activePath()+".scratch");Files.createDirectories(active);Files.writeString(active.resolve("active-fixture"),"unselected for retirement");
   try(var gate=JournalMaintenanceGate.acquire(NativeCompositeWitness.logical(root))){
    int count=PlacementJournal.retireVerifiedSealedDerivedForFixture(authority.toAbsolutePath().normalize(),session);
    must(count>=1&&!Files.exists(stale)&&Files.readString(active.resolve("active-fixture")).equals("unselected for retirement"),"cold retirement exact sealed-only");
   }
   must(SealedRegionalWal.sha(authority.resolve(sealed.getFirst())).equals(prefixSha),"retained authoritative segment");
   System.out.println("P121_DERIVED_RETIREMENT_PASS sealedOnly=true activePreserved=true oracleExact=true");
  }
  // Existing oracle and all preserved bytes remain exact. Now exercise selected
  // frame reads independently of mutation lifecycle, including cache invalidation.
  try(var session=NativeCompositeWitness.session(root,true)){
   var authority=NativeCompositeWitness.authority(root);var roots=CompositeEpoch.open(authority,session.current());
   String id=BoundLocatorWitness.record(0,null).key().stableId();
   byte[] exact=CompositeEpoch.readStablePayload(authority,session,roots,id);
   must(exact!=null,"prior stable placement absent");
   var location=CompositeEpoch.decode(CowNativeIndex.get(authority.resolve("locator"),roots.locator(),CompositeEpoch.FAMILY,id));
   var seg=session.segmentFor(location.sequence());
   long verifies=session.segmentVerifications(),begin=System.nanoTime();
   for(int i=0;i<32;i++)must(Arrays.equals(exact,CompositeEpoch.readStablePayload(authority,session,roots,id)),"direct stable bytes");
   double directMs=(System.nanoTime()-begin)/1e6;
   must(session.segmentVerifications()==verifies,"verified immutable repeated segment should not rescan");
   System.setProperty("pnxterra.fixture.directLocatorShadow","true");begin=System.nanoTime();
   try{for(int i=0;i<32;i++)must(Arrays.equals(exact,CompositeEpoch.readStablePayload(authority,session,roots,id)),"direct/full scan equality");}
   finally{System.clearProperty("pnxterra.fixture.directLocatorShadow");}
   double shadowMs=(System.nanoTime()-begin)/1e6;
   refused(()->session.readVerifiedFrame(seg,location.sequence(),location.offset()+1,location.bytes()));
   Path file=authority.resolve(seg.file());var mtime=Files.getLastModifiedTime(file,LinkOption.NOFOLLOW_LINKS);
   byte original;try(var ch=java.nio.channels.FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE)){
    var one=java.nio.ByteBuffer.allocate(1);must(ch.read(one,0)==1,"corrupt fixture byte");original=one.array()[0];
    must(ch.write(java.nio.ByteBuffer.wrap(new byte[]{(byte)(original^1)}),0)==1,"corrupt fixture write");ch.force(true);
   }
   Files.setLastModifiedTime(file,mtime); // same size and original mtime
   try{refused(()->CompositeEpoch.readStablePayload(authority,session,roots,id));}
   finally{try(var ch=java.nio.channels.FileChannel.open(file,StandardOpenOption.WRITE)){must(ch.write(java.nio.ByteBuffer.wrap(new byte[]{original}),0)==1,"restore byte");ch.force(true);}Files.setLastModifiedTime(file,mtime);}
   must(Arrays.equals(exact,CompositeEpoch.readStablePayload(authority,session,roots,id)),"restored fixture exact");
   System.out.printf(Locale.ROOT,"DIRECT_LOCATOR_WITNESS_PASS count=%d segmentVerifications=%d direct32Ms=%.3f fullShadow32Ms=%.3f restoredMtimeMutationRejected=true wrongOffsetRejected=true%n",session.directReads(),session.segmentVerifications(),directMs,shadowMs);
  }
  System.out.printf(Locale.ROOT,"NATIVE_INPLACE_COMPOSITE_PASS initial=%d final=%d epochs=4 sameInstance=true exactOracle=true forcedCrash=true%n",initial.sequence(),finalSeq);
 }
}
