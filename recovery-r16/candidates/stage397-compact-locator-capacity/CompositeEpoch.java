package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.util.*;

/** Composite epoch fixture: a single CURRENT selects the sealed history root,
 * exact native metadata COW root and stable placement locator COW root.
 * Native overlay snapshot provenance is supplied by the isolated witness,
 * not yet by the production journal lifecycle. */
final class CompositeEpoch {
 static final String FAMILY="stable-locators";
 record Locator(long sequence,long offset,int bytes,String file,String segmentSha,String semanticSha){}
 record Roots(CowNativeIndex.Open metadata,CowNativeIndex.Open locator){}
 static void req(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
 static CowNativeIndex.Identity identity(IncrementalEpoch.Current p){return new CowNativeIndex.Identity(p.world(),p.receipt(),p.sealedFrames(),p.rootSha());}
 static final boolean COMPACT_LOCATOR=Boolean.getBoolean("pnxterra.fixture.compactLocator");
 static void validate(Locator l)throws IOException{
  req(l.sequence()>0&&l.offset()>=0&&l.bytes()>=22&&l.bytes()<=IncrementalEpoch.MAX_TAIL,"locator bounds");
  if(l.file()!=null)IncrementalEpoch.name(l.file(),"tail");
  IncrementalEpoch.hash(l.segmentSha());IncrementalEpoch.hash(l.semanticSha());
 }
 static byte[] encodeV1(Locator l)throws IOException{
  validate(l);req(l.file()!=null,"legacy locator requires segment file");var b=new ByteArrayOutputStream();
  try(var o=new DataOutputStream(b)){o.writeInt(0x50584c32);o.writeInt(1);o.writeLong(l.sequence());o.writeLong(l.offset());o.writeInt(l.bytes());o.writeUTF(IncrementalEpoch.name(l.file(),"tail"));o.writeUTF(IncrementalEpoch.hash(l.segmentSha()));o.writeUTF(IncrementalEpoch.hash(l.semanticSha()));}return b.toByteArray();
 }
 static byte[] encodeV2(Locator l)throws IOException{
  validate(l);
  // The exact selected history root binds sequence to a unique sealed segment.
  // Keep its independent 256-bit SHA, semantic SHA, sequence, offset and length.
  // Only the redundant filename and ASCII hex representation are omitted.
  return ByteBuffer.allocate(92).putInt(0x50584c32).putInt(2).putLong(l.sequence()).putLong(l.offset()).putInt(l.bytes())
   .put(HexFormat.of().parseHex(l.segmentSha())).put(HexFormat.of().parseHex(l.semanticSha())).array();
 }
 static byte[] encode(Locator l)throws IOException{return COMPACT_LOCATOR?encodeV2(l):encodeV1(l);}
 static Locator decode(byte[] b)throws IOException{
  req(b!=null&&b.length<=1024,"locator value size");try(var i=new DataInputStream(new ByteArrayInputStream(b))){
   req(i.readInt()==0x50584c32,"locator magic");int version=i.readInt();long sequence=i.readLong(),offset=i.readLong();int bytes=i.readInt();Locator l;
   if(version==1)l=new Locator(sequence,offset,bytes,IncrementalEpoch.name(i.readUTF(),"tail"),IncrementalEpoch.hash(i.readUTF()),IncrementalEpoch.hash(i.readUTF()));
   else if(version==2){req(b.length==92,"compact locator exact size");l=new Locator(sequence,offset,bytes,null,HexFormat.of().formatHex(i.readNBytes(32)),HexFormat.of().formatHex(i.readNBytes(32)));}
   else throw new IOException("locator format");
   req(i.read()==-1,"locator trailing bytes");validate(l);return l;
  }
 }
 static void requireMountable(long metadataBytes,long locatorBytes)throws IOException{
  req(metadataBytes>=0&&locatorBytes>=0,"negative composite index bytes");
  final long total;
  try{total=Math.addExact(metadataBytes,locatorBytes);}catch(ArithmeticException e){throw new IOException("composite index size overflow",e);}
  JournalShardedIndex.requireMountableBase(total);
 }
 static String semantic(byte[] raw)throws IOException{req(raw.length>=22&&raw[8]==4&&raw[9]==1,"native placement frame");var d=SealedRegionalWal.digest();d.update(raw,18,raw.length-22);return SealedRegionalWal.hex(d.digest());}
 static void initializeFresh(Path dir,String world,String receipt)throws IOException{
  IncrementalEpoch.initialize(dir,world,receipt,rootSha->{
   Path empty=Files.createTempDirectory(dir,"initial-empty-");
   try(var packed=PackedCowObjects.begin()){
    var id=new CowNativeIndex.Identity(world,receipt,0,rootSha);
    var m=CowNativeIndex.build(empty,dir.resolve("metadata"),id,true);
    var l=CowNativeIndex.build(empty,dir.resolve("locator"),id);
    packed.flush();CowNativeIndex.open(dir.resolve("metadata"),m);CowNativeIndex.open(dir.resolve("locator"),l);
    return new IncrementalEpoch.Projection(m.sha(),m.shards(),m.bytes(),l.sha(),l.shards(),l.bytes(),new IncrementalEpoch.NativeState(0,0,0,0,0,0,0,0,0,false));
   }finally{Files.delete(empty);}
  });
 }
 static Roots open(Path dir,IncrementalEpoch.Current p)throws IOException{
  var q=p.projection();req(q!=null,"no composite projection");var id=identity(p);
  requireMountable(q.metadataBytes(),q.locatorBytes());
  var m=new CowNativeIndex.Trust(q.metadataSha(),id,q.metadataShards(),q.metadataBytes());
  var l=new CowNativeIndex.Trust(q.locatorSha(),id,q.locatorShards(),q.locatorBytes());
  return new Roots(CowNativeIndex.open(dir.resolve("metadata"),m),CowNativeIndex.open(dir.resolve("locator"),l));
 }
 static final boolean BATCH_DELTA=Boolean.getBoolean("pnxterra.fixture.batchStableDelta"), BATCH_SHADOW=Boolean.getBoolean("pnxterra.fixture.batchStableDeltaShadow");
 static NavigableMap<CowNativeIndex.Key,TreeMap<String,byte[]>> stableDelta(Path dir,IncrementalEpoch.Current p,IncrementalEpoch.Segment seg,CowNativeIndex.Open old)throws IOException{
  long begin=System.nanoTime();
  if(!BATCH_DELTA){var prior=stableDeltaOriginal(dir,p,seg,old);System.out.printf(Locale.ROOT,"COMPOSITE_ORIGINAL_DELTA epoch=%d ms=%.3f%n",p.epoch()+1,(System.nanoTime()-begin)/1e6);return prior;}
  var actual=stableDeltaBatched(dir,p,seg,old);double batchMs=(System.nanoTime()-begin)/1e6;
  if(BATCH_SHADOW){
   long originalStart=System.nanoTime();var exact=stableDeltaOriginal(dir,p,seg,old);double originalMs=(System.nanoTime()-originalStart)/1e6;req(actual.keySet().equals(exact.keySet()),"batched stable delta shard mismatch");
   long checked=0;
   for(var item:actual.entrySet()){
    var expected=exact.get(item.getKey());req(item.getValue().keySet().equals(expected.keySet()),"batched stable delta key mismatch");
    for(var row:item.getValue().entrySet()){req(Arrays.equals(row.getValue(),expected.get(row.getKey())),"batched stable delta payload mismatch");checked++;}
   }
   System.out.printf(Locale.ROOT,"COMPOSITE_BATCH_DELTA_SHADOW epoch=%d exactRows=%d batchMs=%.3f originalMs=%.3f%n",p.epoch()+1,checked,batchMs,originalMs);
  }
  System.out.printf(Locale.ROOT,"COMPOSITE_BATCH_DELTA_TOTAL epoch=%d ms=%.3f%n",p.epoch()+1,batchMs);return actual;
 }
 static int reconcileRows(TreeMap<String,byte[]> candidate,Map<String,byte[]> prior)throws IOException{
  int duplicates=0;
  for(var it=candidate.entrySet().iterator();it.hasNext();){
   var entry=it.next();var old=prior.get(entry.getKey());if(old==null)continue;
   req(decode(old).semanticSha().equals(decode(entry.getValue()).semanticSha()),"stable placement identity differs across epoch");
   it.remove();duplicates++;
  }return duplicates;
 }
 /** Same exact prior metadata; one read of each touched page and shard.
  * Streaming tail stores earliest candidate and checks tail-local semantic
  * conflicts, then removes old semantic duplicates before publication.
  * Any conflict rejects the full not-yet-published transaction. */
 static void reconcilePrior(Path root,CowNativeIndex.Open old,NavigableMap<CowNativeIndex.Key,TreeMap<String,byte[]>> changed)throws IOException{
  var buckets=new ArrayList<List<CowNativeIndex.Key>>(256);for(int i=0;i<256;i++)buckets.add(new ArrayList<>());
  for(var key:changed.keySet())buckets.get(key.shard()&255).add(key);
  long candidateRows=changed.values().stream().mapToLong(Map::size).sum(),pages=0,shards=0,duplicates=0;long start=System.nanoTime();
  for(int b=0;b<256;b++){
   var keys=buckets.get(b);if(keys.isEmpty()||old.pages().get(b).isEmpty())continue;
   var page=CowNativeIndex.loadPage(root,old.pages().get(b),b);pages++;
   for(var key:keys){
    var ref=page.get(key);if(ref==null)continue;
    var prior=CowNativeIndex.rows(CowNativeIndex.read(root,ref.sha(),CowNativeIndex.MAX_SHARD),key);shards++;
    var candidate=changed.get(key);duplicates+=reconcileRows(candidate,prior);
    if(candidate.isEmpty())changed.remove(key);
   }
  }
  System.out.printf(Locale.ROOT,"COMPOSITE_BATCH_DELTA candidates=%d pages=%d shards=%d duplicates=%d ms=%.3f%n",candidateRows,pages,shards,duplicates,(System.nanoTime()-start)/1e6);
 }
 static NavigableMap<CowNativeIndex.Key,TreeMap<String,byte[]>> stableDeltaOriginal(Path dir,IncrementalEpoch.Current p,IncrementalEpoch.Segment seg,CowNativeIndex.Open old)throws IOException{
  Path input=dir.resolve(seg.file());req(Files.isRegularFile(input,LinkOption.NOFOLLOW_LINKS)&&Files.size(input)==seg.bytes()&&SealedRegionalWal.sha(input).equals(seg.sha()),"sealed source bytes");
  // Read only the newly sealed tail. Duplicate semantic identities keep the
  // earliest original locator, and conflicted identity fails before CURRENT.
  var changed=new TreeMap<CowNativeIndex.Key,TreeMap<String,byte[]>>();long pos=0,seq=seg.first()-1;
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(input,LinkOption.NOFOLLOW_LINKS)))){
   for(SealedRegionalWal.Frame frame;(frame=SealedRegionalWal.next(in,seq+1,p.world()))!=null;){
    byte[] raw=frame.raw();seq=frame.seq();long offset=pos;pos+=raw.length;
    if(raw[9]!=1)continue;var event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));req(event instanceof JournalEvent.PlacementCommitted,"expected native placement");
    var record=((JournalEvent.PlacementCommitted)event).record();String id=record.key().stableId(),digest=semantic(raw);
    var key=new CowNativeIndex.Key(FAMILY,NativeShardCatalog.shard(FAMILY,id));var map=changed.computeIfAbsent(key,k->new TreeMap<>());
    byte[] previous=map.get(id);if(previous==null&&old!=null)previous=CowNativeIndex.get(dir.resolve("locator"),old,FAMILY,id);
    if(previous!=null){req(decode(previous).semanticSha().equals(digest),"stable placement identity differs across epoch");continue;}
    map.put(id,encode(new Locator(seq,offset,raw.length,seg.file(),seg.sha(),digest)));
   }
  }req(seq==seg.last()&&pos==seg.bytes(),"new sealed locator coverage");
  return changed; // no intermediate per-shard files; only final immutable objects require publication
 }
 static NavigableMap<CowNativeIndex.Key,TreeMap<String,byte[]>> stableDeltaBatched(Path dir,IncrementalEpoch.Current p,IncrementalEpoch.Segment seg,CowNativeIndex.Open old)throws IOException{
  Path input=dir.resolve(seg.file());req(Files.isRegularFile(input,LinkOption.NOFOLLOW_LINKS)&&Files.size(input)==seg.bytes()&&SealedRegionalWal.sha(input).equals(seg.sha()),"sealed source bytes");
  // Read only the newly sealed tail. Duplicate semantic identities keep the
  // earliest original locator, and conflicted identity fails before CURRENT.
  var changed=new TreeMap<CowNativeIndex.Key,TreeMap<String,byte[]>>();long pos=0,seq=seg.first()-1;
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(input,LinkOption.NOFOLLOW_LINKS)))){
   for(SealedRegionalWal.Frame frame;(frame=SealedRegionalWal.next(in,seq+1,p.world()))!=null;){
    byte[] raw=frame.raw();seq=frame.seq();long offset=pos;pos+=raw.length;
    if(raw[9]!=1)continue;var event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));req(event instanceof JournalEvent.PlacementCommitted,"expected native placement");
    var record=((JournalEvent.PlacementCommitted)event).record();String id=record.key().stableId(),digest=semantic(raw);
    var key=new CowNativeIndex.Key(FAMILY,NativeShardCatalog.shard(FAMILY,id));var map=changed.computeIfAbsent(key,k->new TreeMap<>());
    byte[] previous=map.get(id);
    if(previous!=null){req(decode(previous).semanticSha().equals(digest),"stable placement identity differs across epoch");continue;}
    map.put(id,encode(new Locator(seq,offset,raw.length,seg.file(),seg.sha(),digest)));
   }
  }req(seq==seg.last()&&pos==seg.bytes(),"new sealed locator coverage");
  if(old!=null)reconcilePrior(dir.resolve("locator"),old,changed);
  return changed;
 }
 static IncrementalEpoch.Projection prepare(Path dir,IncrementalEpoch.Current previous,IncrementalEpoch.Segment seg,String rootSha,Path nativeDelta)throws IOException{return prepare(dir,previous,seg,rootSha,nativeDelta,null);}
 static IncrementalEpoch.Projection prepare(Path dir,IncrementalEpoch.Current previous,IncrementalEpoch.Segment seg,String rootSha,Path nativeDelta,IncrementalEpoch.NativeState nativeState)throws IOException{
  try(var packed=PackedCowObjects.begin()){
  // Test caller independently supplies exact native prefix or active-tail
  // metadata. The production journal must prove snapshot ownership before use.
  var id=new CowNativeIndex.Identity(previous.world(),previous.receipt(),seg.last(),rootSha);
  Roots prior=null;if(previous.projection()!=null)prior=open(dir,previous);else req(previous.sealedFrames()==0,"cannot start composite after unindexed history");
  var delta=stableDelta(dir,previous,seg,prior==null?null:prior.locator());
  CowNativeIndex.Trust m,l;
  if(prior==null){m=CowNativeIndex.build(nativeDelta,dir.resolve("metadata"),id,true);l=CowNativeIndex.buildRows(delta,dir.resolve("locator"),id);}
  else{
   var mr=CowNativeIndex.merge(dir.resolve("metadata"),prior.metadata(),nativeDelta,id,true);m=mr.trust();
   var lr=CowNativeIndex.mergeRows(dir.resolve("locator"),prior.locator(),delta,id);l=lr.trust();
   System.out.printf(Locale.ROOT,"COMPOSITE_DIRTY metadataShards=%d metadataPages=%d locatorShards=%d locatorPages=%d%n",mr.changedShards(),mr.changedPages(),lr.changedShards(),lr.changedPages());
  }
  // Reject a valid pair of roots that exceeds the same combined mount quota BEFORE CURRENT advances.
  requireMountable(m.bytes(),l.bytes());
  System.out.printf(Locale.ROOT,"COMPOSITE_MOUNTABLE_BYTES metadata=%d locator=%d total=%d compact=%b%n",m.bytes(),l.bytes(),Math.addExact(m.bytes(),l.bytes()),COMPACT_LOCATOR);
  packed.flush();
  // Read back both exact content-addressed roots before the one CURRENT switch.
  CowNativeIndex.open(dir.resolve("metadata"),m);CowNativeIndex.open(dir.resolve("locator"),l);
  if(nativeState!=null)req(nativeState.sequence()==seg.last()&&nativeState.events()==seg.last(),"native state and sealed history");
  return new IncrementalEpoch.Projection(m.sha(),m.shards(),m.bytes(),l.sha(),l.shards(),l.bytes(),nativeState);
  }
 }
 static JournalEvent.PlacementCommitted readStable(Path dir,IncrementalEpoch.Session session,Roots roots,String id)throws IOException{
  byte[] raw=readStablePayload(dir,session,roots,id);return raw==null?null:(JournalEvent.PlacementCommitted)PlacementJournal.decode(raw);
 }
 static byte[] readStablePayload(Path dir,IncrementalEpoch.Session session,Roots roots,String id)throws IOException{
  byte[] value=CowNativeIndex.get(dir.resolve("locator"),roots.locator(),FAMILY,id);if(value==null)return null;var l=decode(value);
  var seg=session.segmentFor(l.sequence());req((l.file()==null||seg.file().equals(l.file()))&&seg.sha().equals(l.segmentSha())&&l.offset()<=seg.bytes()-l.bytes(),"locator/authority segment binding");
  byte[] raw=session.readVerifiedFrame(seg,l.sequence(),l.offset(),l.bytes());req(raw.length==l.bytes()&&semantic(raw).equals(l.semanticSha()),"locator semantic frame mismatch");
  var event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));req(event instanceof JournalEvent.PlacementCommitted,"selected native placement");
  var p=(JournalEvent.PlacementCommitted)event;req(p.record().key().stableId().equals(id)&&p.sequence()==l.sequence(),"stable ID/sequence mismatch");return Arrays.copyOfRange(raw,8,raw.length-4);
 }
}
