package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.*;

/** Copy-only immutable stable-id -> exact durable WAL frame locator.
 * No ephemeral JournalEventSpool generation or offset survives in this route. */
final class DurablePlacementLocator {
 private static final int ROOT=0x50584c52,PAGE=0x50584c50,BUCKETS=256,MAX_PAGE=8*1024*1024,MAX_LOCATORS=500000;
 record Trust(String rootSha,SealedRegionalWal.Root seal,String world,int count){}
 record Open(Trust trust,List<String> pages){}
 record Location(String id,int segment,long segmentBytes,String segmentSha,long offset,int bytes,long sequence,String recordSha){}
 record Built(Trust trust,List<String> samples){}
 record Found(Location location,byte[] frame){}
 private static void req(boolean ok,String m)throws IOException{SealedRegionalWal.require(ok,m);}
 private static String hash(String x)throws IOException{req(x!=null&&x.matches("[0-9a-f]{64}"),"invalid stable id/hash");return x;}
 private static int bucket(String id)throws IOException{return Integer.parseInt(hash(id).substring(0,2),16);}
 private static Path page(Path out,int b){return out.resolve(String.format(Locale.ROOT,"page-%03d.bin",b));}
 private static void publish(Path tmp,Path dest)throws IOException{try(var c=FileChannel.open(tmp,StandardOpenOption.WRITE)){c.force(true);}Files.move(tmp,dest,StandardCopyOption.ATOMIC_MOVE);SealedRegionalWal.forceDirectory(dest.getParent());}
 private static JournalEvent.PlacementCommitted placement(byte[] frame)throws IOException{
  int len=ByteBuffer.wrap(frame,4,4).getInt();req(len==frame.length-12&&frame[8]==4&&frame[9]==1,"placement frame shape");
  var event=PlacementJournal.decode(Arrays.copyOfRange(frame,8,len+8));req(event instanceof JournalEvent.PlacementCommitted,"placement expected");return (JournalEvent.PlacementCommitted)event;
 }
 private static String recordSha(byte[] raw){var d=SealedRegionalWal.digest();d.update(raw,18,raw.length-22);return SealedRegionalWal.hex(d.digest());}
 static Built build(Path sealed,SealedRegionalWal.Root seal,Path output,String world)throws IOException{
  var manifest=SealedRegionalWal.open(sealed,seal);req(manifest.world().equals(world),"wrong manifest world");Files.createDirectory(output);
  var buckets=new ArrayList<TreeMap<String,Location>>(BUCKETS);for(int i=0;i<BUCKETS;i++)buckets.add(new TreeMap<>());
  int[] count={0};
  for(int i=0;i<manifest.segments().size();i++){
   final int segment=i;var descriptor=manifest.segments().get(i);long[] offset={0};
   SealedRegionalWal.scanSegment(sealed,manifest,i,f->{
    byte[] raw=f.raw();long off=offset[0];offset[0]+=raw.length;
    if(raw[9]!=1)return;
    var p=placement(raw);String id=p.record().key().stableId(),body=recordSha(raw);
    var map=buckets.get(bucket(id));var existing=map.get(id);
    if(existing!=null){req(existing.recordSha.equals(body),"duplicate stable placement disagrees");return;}
    req(++count[0]<=MAX_LOCATORS,"offline locator cap; segment additional epochs instead");
    map.put(id,new Location(id,segment,descriptor.bytes(),descriptor.sha(),off,raw.length,f.seq(),body));
   });
   req(offset[0]==descriptor.bytes(),"segment offset coverage");
  }
  var hashes=new ArrayList<String>(BUCKETS);var samples=new ArrayList<String>();
  for(int b=0;b<BUCKETS;b++){
   var entries=buckets.get(b);if(entries.isEmpty()){hashes.add("");continue;}
   if(samples.size()<128)samples.add(entries.firstKey());
   Path dest=page(output,b),tmp=output.resolve(dest.getFileName()+".tmp");
   try(var out=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(tmp,StandardOpenOption.CREATE_NEW)))){
    out.writeInt(PAGE);out.writeInt(1);out.writeInt(b);out.writeInt(entries.size());
    for(var s:entries.values()){out.writeUTF(s.id);out.writeInt(s.segment);out.writeLong(s.segmentBytes);out.writeUTF(s.segmentSha);out.writeLong(s.offset);out.writeInt(s.bytes);out.writeLong(s.sequence);out.writeUTF(s.recordSha);}
   }
   req(Files.size(tmp)<=MAX_PAGE,"placement locator page too large");publish(tmp,dest);hashes.add(SealedRegionalWal.sha(dest));
  }
  Path dest=output.resolve("root.bin"),tmp=output.resolve("root.tmp");
  try(var out=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(tmp,StandardOpenOption.CREATE_NEW)))){
   out.writeInt(ROOT);out.writeInt(1);out.writeUTF(world);out.writeUTF(seal.manifestSha());out.writeUTF(seal.sourceSha());out.writeLong(seal.frames());out.writeLong(seal.bytes());out.writeInt(count[0]);out.writeInt(BUCKETS);
   for(String h:hashes)out.writeUTF(h);
  }
  publish(tmp,dest);return new Built(new Trust(SealedRegionalWal.sha(dest),seal,world,count[0]),List.copyOf(samples));
 }
 static Open open(Path catalog,Trust t)throws IOException{
  Path p=catalog.resolve("root.bin");req(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)<=32768&&SealedRegionalWal.sha(p).equals(hash(t.rootSha)),"untrusted locator root");
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)))){
   req(in.readInt()==ROOT&&in.readInt()==1&&in.readUTF().equals(t.world)&&in.readUTF().equals(t.seal.manifestSha())&&in.readUTF().equals(t.seal.sourceSha())&&in.readLong()==t.seal.frames()&&in.readLong()==t.seal.bytes()&&in.readInt()==t.count&&in.readInt()==BUCKETS,"locator authority binding");
   var pages=new ArrayList<String>(BUCKETS);for(int i=0;i<BUCKETS;i++){String s=in.readUTF();if(!s.isEmpty())hash(s);pages.add(s);}req(in.read()==-1,"locator root trailing bytes");return new Open(t,List.copyOf(pages));
  }
 }
 static Location lookup(Path catalog,Open open,String id)throws IOException{
  int b=bucket(id);String expected=open.pages.get(b);if(expected.isEmpty())return null;
  Path p=page(catalog,b);req(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)<=MAX_PAGE&&SealedRegionalWal.sha(p).equals(expected),"untrusted locator page");
  Location found=null;String previous=null;
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)))){
   req(in.readInt()==PAGE&&in.readInt()==1&&in.readInt()==b,"locator page binding");int count=in.readInt();req(count>0&&count<=MAX_LOCATORS,"locator page count");
   for(int i=0;i<count;i++){
    var s=new Location(hash(in.readUTF()),in.readInt(),in.readLong(),hash(in.readUTF()),in.readLong(),in.readInt(),in.readLong(),hash(in.readUTF()));
    req(bucket(s.id)==b&&(previous==null||previous.compareTo(s.id)<0)&&s.segment>=0&&s.segment<4096&&s.segmentBytes>0&&s.segmentBytes<=64L*1024*1024+12
        &&s.offset>=0&&s.bytes>=22&&s.bytes<=s.segmentBytes&&s.offset<=s.segmentBytes-s.bytes&&s.sequence>0&&s.sequence<=open.trust.seal.frames(),"invalid locator row");
    previous=s.id;if(s.id.equals(id))found=s;
   }
   req(in.read()==-1,"locator page trailing bytes");
  }
  return found;
 }
 /** Limited reuse of verified immutable stopped segment bytes. Never materialize all historic data. */
 static final class Reader{
  private record SegmentKey(int index,String sha,long bytes){}
  private final Path sealed,catalog;private final Open open;
  private final LinkedHashMap<SegmentKey,byte[]> cache=new LinkedHashMap<>(4,.75f,true);
  private long cachedBytes,loads,hits,requests;
  Reader(Path sealed,Path catalog,Open open){this.sealed=sealed;this.catalog=catalog;this.open=open;}
  synchronized Found get(String id)throws IOException{
   requests++;Location location=lookup(catalog,open,id);if(location==null)return null;
   var k=new SegmentKey(location.segment,location.segmentSha,location.segmentBytes);byte[] raw=cache.get(k);
   if(raw==null){
    Path p=SealedRegionalWal.segmentPath(sealed,k.index);req(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)==k.bytes,"selected placement segment missing");
    raw=Files.readAllBytes(p);req(raw.length==k.bytes&&SealedRegionalWal.hex(SealedRegionalWal.digest().digest(raw)).equals(k.sha),"selected placement segment SHA");loads++;
    if(raw.length<=8*1024*1024){while(!cache.isEmpty()&&cachedBytes+raw.length>16L*1024*1024){cachedBytes-=cache.pollFirstEntry().getValue().length;}cache.put(k,raw);cachedBytes+=raw.length;}
   }else hits++;
   try(var in=new DataInputStream(new ByteArrayInputStream(raw,(int)location.offset,location.bytes))){
    var next=SealedRegionalWal.next(in,location.sequence,open.trust.world);req(next!=null&&in.read()==-1,"selected frame length/sequence");
    byte[] frame=next.raw();var p=placement(frame);req(p.record().key().stableId().equals(id)&&recordSha(frame).equals(location.recordSha),"selected placement stable identity");
    return new Found(location,frame);
   }
  }
  long loads(){return loads;}long hits(){return hits;}long requests(){return requests;}
 }
}
