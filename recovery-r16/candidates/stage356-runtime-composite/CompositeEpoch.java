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
 static byte[] encode(Locator l)throws IOException{
  req(l.sequence()>0&&l.offset()>=0&&l.bytes()>=22&&l.bytes()<=IncrementalEpoch.MAX_TAIL,"locator bounds");var b=new ByteArrayOutputStream();
  try(var o=new DataOutputStream(b)){o.writeInt(0x50584c32);o.writeInt(1);o.writeLong(l.sequence());o.writeLong(l.offset());o.writeInt(l.bytes());o.writeUTF(IncrementalEpoch.name(l.file(),"tail"));o.writeUTF(IncrementalEpoch.hash(l.segmentSha()));o.writeUTF(IncrementalEpoch.hash(l.semanticSha()));}return b.toByteArray();
 }
 static Locator decode(byte[] b)throws IOException{
  req(b!=null&&b.length<=1024,"locator value size");try(var i=new DataInputStream(new ByteArrayInputStream(b))){
   req(i.readInt()==0x50584c32&&i.readInt()==1,"locator format");var l=new Locator(i.readLong(),i.readLong(),i.readInt(),IncrementalEpoch.name(i.readUTF(),"tail"),IncrementalEpoch.hash(i.readUTF()),IncrementalEpoch.hash(i.readUTF()));
   req(i.read()==-1,"locator trailing bytes");encode(l);return l;
  }
 }
 static String semantic(byte[] raw)throws IOException{req(raw.length>=22&&raw[8]==4&&raw[9]==1,"native placement frame");var d=SealedRegionalWal.digest();d.update(raw,18,raw.length-22);return SealedRegionalWal.hex(d.digest());}
 static void initializeFresh(Path dir,String world,String receipt)throws IOException{
  IncrementalEpoch.initialize(dir,world,receipt,rootSha->{
   Path empty=Files.createTempDirectory(dir,"initial-empty-");
   try{
    var id=new CowNativeIndex.Identity(world,receipt,0,rootSha);
    var m=CowNativeIndex.build(empty,dir.resolve("metadata"),id,true);
    var l=CowNativeIndex.build(empty,dir.resolve("locator"),id);
    CowNativeIndex.open(dir.resolve("metadata"),m);CowNativeIndex.open(dir.resolve("locator"),l);
    return new IncrementalEpoch.Projection(m.sha(),m.shards(),m.bytes(),l.sha(),l.shards(),l.bytes(),new IncrementalEpoch.NativeState(0,0,0,0,0,0,0,0,0,false));
   }finally{Files.delete(empty);}
  });
 }
 static Roots open(Path dir,IncrementalEpoch.Current p)throws IOException{
  var q=p.projection();req(q!=null,"no composite projection");var id=identity(p);
  var m=new CowNativeIndex.Trust(q.metadataSha(),id,q.metadataShards(),q.metadataBytes());
  var l=new CowNativeIndex.Trust(q.locatorSha(),id,q.locatorShards(),q.locatorBytes());
  return new Roots(CowNativeIndex.open(dir.resolve("metadata"),m),CowNativeIndex.open(dir.resolve("locator"),l));
 }
 static Path stableDelta(Path dir,IncrementalEpoch.Current p,IncrementalEpoch.Segment seg,CowNativeIndex.Open old)throws IOException{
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
  Path delta=Files.createTempDirectory(dir,"locator-delta-");for(var e:changed.entrySet())if(!e.getValue().isEmpty()){
   Path dest=NativeShardCatalog.path(delta,e.getKey().family(),e.getKey().shard());Files.createDirectories(dest.getParent());IncrementalEpoch.writeNew(dest,CowNativeIndex.encodeRows(e.getValue(),e.getKey()));
  }return delta;
 }
 static IncrementalEpoch.Projection prepare(Path dir,IncrementalEpoch.Current previous,IncrementalEpoch.Segment seg,String rootSha,Path nativeDelta)throws IOException{return prepare(dir,previous,seg,rootSha,nativeDelta,null);}
 static IncrementalEpoch.Projection prepare(Path dir,IncrementalEpoch.Current previous,IncrementalEpoch.Segment seg,String rootSha,Path nativeDelta,IncrementalEpoch.NativeState nativeState)throws IOException{
  // Test caller independently supplies exact native prefix or active-tail
  // metadata. The production journal must prove snapshot ownership before use.
  var id=new CowNativeIndex.Identity(previous.world(),previous.receipt(),seg.last(),rootSha);
  Roots prior=null;if(previous.projection()!=null)prior=open(dir,previous);else req(previous.sealedFrames()==0,"cannot start composite after unindexed history");
  Path delta=stableDelta(dir,previous,seg,prior==null?null:prior.locator());
  CowNativeIndex.Trust m,l;
  if(prior==null){m=CowNativeIndex.build(nativeDelta,dir.resolve("metadata"),id,true);l=CowNativeIndex.build(delta,dir.resolve("locator"),id);}
  else{
   var mr=CowNativeIndex.merge(dir.resolve("metadata"),prior.metadata(),nativeDelta,id,true);m=mr.trust();
   var lr=CowNativeIndex.merge(dir.resolve("locator"),prior.locator(),delta,id);l=lr.trust();
   System.out.printf(Locale.ROOT,"COMPOSITE_DIRTY metadataShards=%d metadataPages=%d locatorShards=%d locatorPages=%d%n",mr.changedShards(),mr.changedPages(),lr.changedShards(),lr.changedPages());
  }
  // Read back both exact content-addressed roots before the one CURRENT switch.
  CowNativeIndex.open(dir.resolve("metadata"),m);CowNativeIndex.open(dir.resolve("locator"),l);
  if(nativeState!=null)req(nativeState.sequence()==seg.last()&&nativeState.events()==seg.last(),"native state and sealed history");
  return new IncrementalEpoch.Projection(m.sha(),m.shards(),m.bytes(),l.sha(),l.shards(),l.bytes(),nativeState);
 }
 static JournalEvent.PlacementCommitted readStable(Path dir,IncrementalEpoch.Session session,Roots roots,String id)throws IOException{
  byte[] raw=readStablePayload(dir,session,roots,id);return raw==null?null:(JournalEvent.PlacementCommitted)PlacementJournal.decode(raw);
 }
 static byte[] readStablePayload(Path dir,IncrementalEpoch.Session session,Roots roots,String id)throws IOException{
  byte[] value=CowNativeIndex.get(dir.resolve("locator"),roots.locator(),FAMILY,id);if(value==null)return null;var l=decode(value);
  var seg=session.segmentFor(l.sequence());req(seg.file().equals(l.file())&&seg.sha().equals(l.segmentSha())&&l.offset()<=seg.bytes()-l.bytes(),"locator/authority segment binding");
  byte[] raw=session.read(l.sequence());req(raw.length==l.bytes()&&semantic(raw).equals(l.semanticSha()),"locator semantic frame mismatch");
  byte[] offsetRaw=new byte[l.bytes()];try(var c=FileChannel.open(dir.resolve(seg.file()),StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){
   var b=ByteBuffer.wrap(offsetRaw);long off=l.offset();while(b.hasRemaining()){int n=c.read(b,off);req(n>0,"locator offset read");off+=n;}
  }req(Arrays.equals(offsetRaw,raw),"locator offset does not identify exact authoritative frame");
  var event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));req(event instanceof JournalEvent.PlacementCommitted,"selected native placement");
  var p=(JournalEvent.PlacementCommitted)event;req(p.record().key().stableId().equals(id)&&p.sequence()==l.sequence(),"stable ID/sequence mismatch");return Arrays.copyOfRange(raw,8,raw.length-4);
 }
}
