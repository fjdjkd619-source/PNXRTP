package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Fixture-only append authority with immutable segment pages and atomically
 * advanced CURRENT. A rollover seals the actual previous active tail in place;
 * it never rewrites older WAL bytes. Bounded root/tail open; lazy selected history.
 * No production replacement or history deletion. */
final class IncrementalEpoch {
 static final int PAGE_CAP=32,MAX_PAGES=256,MAX_POINTER=4096,MAX_ROOT=128*1024,MAX_PAGE=128*1024;
 static final long MAX_TAIL=80L*1024*1024;
 static final int PTR=0x50584945,ROOT=0x50584946,PAGE=0x50584947;
 record Segment(String file,long first,long last,long bytes,String sha){}
 record PageRef(String file,long first,long last,int count,String sha){}
 record Root(String world,String receipt,long sealedFrames,long sealedBytes,List<PageRef> pages){}
 record NativeState(long sequence,long events,int placements,int owners,int started,int completed,int applied,long targetEntries,long identityBytes,boolean dedup){}
 record Projection(String metadataSha,int metadataShards,long metadataBytes,String locatorSha,int locatorShards,long locatorBytes,NativeState nativeState){
  Projection(String m,int ms,long mb,String l,int ls,long lb){this(m,ms,mb,l,ls,lb,null);}
 }
 record Current(String world,String receipt,long epoch,String rootFile,String rootSha,String active,long sealedFrames,long sealedBytes,Projection projection){
  Current(String world,String receipt,long epoch,String rootFile,String rootSha,String active,long sealedFrames,long sealedBytes){this(world,receipt,epoch,rootFile,rootSha,active,sealedFrames,sealedBytes,null);}
 }
 interface Projector{Projection project(Current previous,Segment sealed,String nextHistoryRoot)throws IOException;}
 interface Barrier{void at(String name)throws IOException;}
 static final Barrier NONE=name->{};
 static void req(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
 static String hash(String s)throws IOException{req(s!=null&&s.matches("[0-9a-f]{64}"),"invalid hash");return s;}
 static String name(String s,String kind)throws IOException{req(s!=null&&s.matches(kind+"-[0-9a-f]{32}\\."+(kind.equals("tail")?"wal":"bin")),"invalid "+kind+" name");return s;}
 static String fresh(String kind){return kind+"-"+UUID.randomUUID().toString().replace("-","")+"."+(kind.equals("tail")?"wal":"bin");}
 interface Encoder{void write(DataOutputStream out)throws IOException;}
 static byte[] encode(int magic,int max,Encoder encoder)throws IOException{
  var b=new ByteArrayOutputStream();try(var o=new DataOutputStream(b)){o.writeInt(magic);o.writeInt(1);encoder.write(o);}
  byte[] data=b.toByteArray();req(data.length+4<=max,"metadata size");var crc=new CRC32C();crc.update(data);return ByteBuffer.allocate(data.length+4).put(data).putInt((int)crc.getValue()).array();
 }
 static DataInputStream decode(Path p,int magic,int max,String expected)throws IOException{
  req(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)>=12&&Files.size(p)<=max,"metadata path/size");
  byte[] data=Files.readAllBytes(p);req(data.length>=12&&data.length<=max,"metadata size changed");
  if(expected!=null)req(SealedRegionalWal.hex(SealedRegionalWal.digest().digest(data)).equals(hash(expected)),"metadata SHA");
  var crc=new CRC32C();crc.update(data,0,data.length-4);req((int)crc.getValue()==ByteBuffer.wrap(data,data.length-4,4).getInt(),"metadata CRC");
  var in=new DataInputStream(new ByteArrayInputStream(data,0,data.length-4));req(in.readInt()==magic&&in.readInt()==1,"metadata format");return in;
 }
 static byte[] pointer(Current p)throws IOException{return encode(PTR,MAX_POINTER,o->{
  o.writeUTF(p.world());o.writeUTF(hash(p.receipt()));o.writeLong(p.epoch());o.writeUTF(name(p.rootFile(),"root"));o.writeUTF(hash(p.rootSha()));o.writeUTF(name(p.active(),"tail"));o.writeLong(p.sealedFrames());o.writeLong(p.sealedBytes());
  o.writeBoolean(p.projection()!=null);if(p.projection()!=null){var q=p.projection();req(q.metadataShards()>=0&&q.metadataShards()<=65536&&q.locatorShards()>=0&&q.locatorShards()<=65536&&q.metadataBytes()>=0&&q.metadataBytes()<=320L*1024*1024&&q.locatorBytes()>=0&&q.locatorBytes()<=320L*1024*1024,"projection counts");CompositeEpoch.requireMountable(q.metadataBytes(),q.locatorBytes());o.writeUTF(hash(q.metadataSha()));o.writeInt(q.metadataShards());o.writeLong(q.metadataBytes());o.writeUTF(hash(q.locatorSha()));o.writeInt(q.locatorShards());o.writeLong(q.locatorBytes());
   NativeState n=q.nativeState();o.writeBoolean(n!=null);if(n!=null){req(n.sequence()==p.sealedFrames()&&n.events()==n.sequence()&&n.placements()>=0&&n.owners()>=0&&n.started()>=0&&n.completed()>=0&&n.applied()>=0&&n.targetEntries()>=0&&n.identityBytes()>=0,"native prefix state");o.writeLong(n.sequence());o.writeLong(n.events());o.writeInt(n.placements());o.writeInt(n.owners());o.writeInt(n.started());o.writeInt(n.completed());o.writeInt(n.applied());o.writeLong(n.targetEntries());o.writeLong(n.identityBytes());o.writeBoolean(n.dedup());}
  }
 });}
 static Current readPointer(Path root,String world,String receipt)throws IOException{
  try(var in=decode(root.resolve("CURRENT"),PTR,MAX_POINTER,null)){
   String w=in.readUTF(),r=hash(in.readUTF());long e=in.readLong();String rf=name(in.readUTF(),"root"),rh=hash(in.readUTF()),a=name(in.readUTF(),"tail");long frames=in.readLong(),bytes=in.readLong();
   Projection q=null;if(in.readBoolean()){String m=hash(in.readUTF());int ms=in.readInt();long mb=in.readLong();String l=hash(in.readUTF());int ls=in.readInt();long lb=in.readLong();
    NativeState n=in.readBoolean()?new NativeState(in.readLong(),in.readLong(),in.readInt(),in.readInt(),in.readInt(),in.readInt(),in.readInt(),in.readLong(),in.readLong(),in.readBoolean()):null;
    q=new Projection(m,ms,mb,l,ls,lb,n);
   }
   var p=new Current(w,r,e,rf,rh,a,frames,bytes,q);pointer(p);
   req(in.read()==-1&&p.world().equals(world)&&p.receipt().equals(receipt)&&p.epoch()>=0&&p.sealedFrames()>=0&&p.sealedBytes()>=0,"CURRENT authority");
   return p;
  }
 }
 static byte[] rootBytes(Root r)throws IOException{return encode(ROOT,MAX_ROOT,o->{
  o.writeUTF(r.world());o.writeUTF(hash(r.receipt()));o.writeLong(r.sealedFrames());o.writeLong(r.sealedBytes());o.writeInt(r.pages().size());long next=1;
  req(r.pages().size()<=MAX_PAGES,"page root count");
  for(var p:r.pages()){req(p.first()==next&&p.last()>=p.first()&&p.count()>0&&p.count()<=PAGE_CAP,"root interval");next=Math.addExact(p.last(),1);
   o.writeUTF(name(p.file(),"page"));o.writeLong(p.first());o.writeLong(p.last());o.writeInt(p.count());o.writeUTF(hash(p.sha()));}
  req(next-1==r.sealedFrames(),"root coverage");
 });}
 static Root readRoot(Path dir,Current p)throws IOException{
  try(var in=decode(dir.resolve(p.rootFile()),ROOT,MAX_ROOT,p.rootSha())){
   String w=in.readUTF(),r=hash(in.readUTF());long frames=in.readLong(),bytes=in.readLong();int n=in.readInt();req(n>=0&&n<=MAX_PAGES,"root pages");
   var pages=new ArrayList<PageRef>();for(int i=0;i<n;i++)pages.add(new PageRef(name(in.readUTF(),"page"),in.readLong(),in.readLong(),in.readInt(),hash(in.readUTF())));
   req(in.read()==-1&&w.equals(p.world())&&r.equals(p.receipt())&&frames==p.sealedFrames()&&bytes==p.sealedBytes(),"root and pointer disagreement");
   var out=new Root(w,r,frames,bytes,List.copyOf(pages));rootBytes(out);return out;
  }
 }
 static byte[] pageBytes(List<Segment> records)throws IOException{return encode(PAGE,MAX_PAGE,o->{
  req(!records.isEmpty()&&records.size()<=PAGE_CAP,"segment page count");o.writeInt(records.size());long next=records.getFirst().first();
  for(var s:records){req(s.first()==next&&s.last()>=s.first()&&s.bytes()>0&&s.bytes()<=MAX_TAIL,"segment range/size");next=Math.addExact(s.last(),1);
   o.writeUTF(name(s.file(),"tail"));o.writeLong(s.first());o.writeLong(s.last());o.writeLong(s.bytes());o.writeUTF(hash(s.sha()));}
 });}
 static List<Segment> readPage(Path dir,PageRef ref)throws IOException{
  try(var in=decode(dir.resolve(ref.file()),PAGE,MAX_PAGE,ref.sha())){
   int n=in.readInt();req(n==ref.count()&&n>0&&n<=PAGE_CAP,"page count");
   var records=new ArrayList<Segment>();for(int i=0;i<n;i++)records.add(new Segment(name(in.readUTF(),"tail"),in.readLong(),in.readLong(),in.readLong(),hash(in.readUTF())));
   req(in.read()==-1&&records.getFirst().first()==ref.first()&&records.getLast().last()==ref.last(),"page coverage");pageBytes(records);return records;
  }
 }
 static void forceFile(Path p)throws IOException{try(var c=FileChannel.open(p,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){c.force(true);}}
 static void writeNew(Path p,byte[] b)throws IOException{try(var budget=EpochPublicationBudget.reserve(p,b.length,false)){Files.write(p,b,StandardOpenOption.CREATE_NEW);forceFile(p);SealedRegionalWal.forceDirectory(p.getParent());budget.commit();}}
 static void publish(Path dir,Current p,Barrier b)throws IOException{
  Path tmp=dir.resolve("CURRENT-"+UUID.randomUUID()+".tmp");
  byte[] raw=pointer(p);try(var budget=EpochPublicationBudget.reserve(dir.resolve("CURRENT"),raw.length,true)){
   Files.write(tmp,raw,StandardOpenOption.CREATE_NEW);b.at("pointer-written");forceFile(tmp);b.at("pointer-forced");
   Files.move(tmp,dir.resolve("CURRENT"),StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);b.at("pointer-renamed");
   SealedRegionalWal.forceDirectory(dir);b.at("pointer-directory-forced");budget.commit();
  }
 }
 interface InitialProjection{Projection initialize(String rootSha)throws IOException;}
 static void initialize(Path dir,String world,String receipt)throws IOException{initialize(dir,world,receipt,null);}
 static void initialize(Path dir,String world,String receipt,InitialProjection initial)throws IOException{
  Files.createDirectory(dir);hash(receipt);
  String root=fresh("root"),tail=fresh("tail");writeNew(dir.resolve(root),rootBytes(new Root(world,receipt,0,0,List.of())));writeNew(dir.resolve(tail),new byte[0]);
  String rootSha=SealedRegionalWal.sha(dir.resolve(root));Projection projection=initial==null?null:initial.initialize(rootSha);
  publish(dir,new Current(world,receipt,0,root,rootSha,tail,0,0,projection),NONE);
 }
 record Scanned(long last,long bytes,byte[] selected){}
 static Scanned scan(Path path,long first,String world,long wanted)throws IOException{
  req(Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)&&Files.size(path)<=MAX_TAIL,"tail bounds/path");
  long last=first-1,bytes=0;byte[] selected=null;
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)))){
   for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,last+1,world))!=null;){
    last=f.seq();bytes+=f.raw().length;if(last==wanted)selected=f.raw();
   }
  }req(bytes==Files.size(path),"tail size changed");return new Scanned(last,bytes,selected);
 }
 static final class Session implements AutoCloseable{
  private final Path dir;private final FileChannel lockChannel;private final FileLock lock;private Current p;private Root root;private final FileChannel tail;private long last,bytes;private boolean sealed,nativeRefreshed;private final boolean nativeManaged;private int historicalReads;
  Session(Path dir,String world,String receipt)throws IOException{this(dir,world,receipt,false);}
  Session(Path dir,String world,String receipt,boolean nativeManaged)throws IOException{
   this.nativeManaged=nativeManaged;this.dir=dir;req(Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS),"authority root");
   lockChannel=FileChannel.open(dir.resolve("authority.lock"),StandardOpenOption.CREATE,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);
   FileLock l=null;FileChannel t=null;
   try{
    try{l=lockChannel.tryLock();}catch(OverlappingFileLockException e){throw new IOException("authority locked",e);}req(l!=null,"authority locked");
    p=readPointer(dir,world,hash(receipt));root=readRoot(dir,p);
    if(nativeManaged){
     Path active=dir.resolve(p.active());req(Files.isRegularFile(active,LinkOption.NOFOLLOW_LINKS)&&Files.size(active)<=MAX_TAIL,"native active path");
     // The native journal, not this fixture authority scanner, owns CRC and
     // provably torn-final-frame recovery of the active file.
     last=p.sealedFrames();bytes=Files.size(active);
    }else{var a=scan(dir.resolve(p.active()),p.sealedFrames()+1,world,-1);last=a.last();bytes=a.bytes();
     t=FileChannel.open(dir.resolve(p.active()),StandardOpenOption.WRITE,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS);t.position(bytes);
    }
    lock=l;tail=t;
   }catch(IOException|RuntimeException|Error e){if(t!=null)t.close();if(l!=null)l.close();lockChannel.close();throw e;}
  }
  long last(){return last;}long epoch(){return p.epoch();}int pages(){return root.pages().size();}int historicalReads(){return historicalReads;}
  String tailName(){return p.active();}
  Current current(){return p;}
  Path activePath(){return dir.resolve(p.active());}
  boolean nativeLeaseValid(){return nativeManaged&&!nativeRefreshed&&!sealed&&lock.isValid();}
  void refreshNativeAfterClose()throws IOException{req(nativeManaged&&!nativeRefreshed&&!sealed&&lock.isValid(),"native close handoff");var x=scan(activePath(),p.sealedFrames()+1,p.world(),-1);last=x.last();bytes=x.bytes();nativeRefreshed=true;}
  void append(byte[] frame)throws IOException{
   req(!nativeManaged&&!sealed&&frame.length>0&&frame.length<=MAX_TAIL-bytes,"active tail bound or sealed");
   try(var input=new DataInputStream(new ByteArrayInputStream(frame))){var f=SealedRegionalWal.next(input,last+1,p.world());req(f!=null&&input.read()==-1,"append exactly one native frame");}
   long old=bytes;try{ByteBuffer b=ByteBuffer.wrap(frame);while(b.hasRemaining())if(tail.write(b)<=0)throw new IOException("append no progress");tail.force(true);}
   catch(IOException e){tail.truncate(old);tail.force(true);tail.position(old);throw e;}last++;bytes+=frame.length;
  }
  void rollover(Barrier barrier)throws IOException{rollover(barrier,null);}
  void rollover(Barrier barrier,Projector projector)throws IOException{
   req(!sealed&&bytes>0&&(!nativeManaged||nativeRefreshed),"empty/sealed/native tail still open");req(p.projection()==null||projector!=null,"composite projection must advance with history");
   var active=dir.resolve(p.active());if(tail==null)forceFile(active);else tail.force(true);var a=scan(active,p.sealedFrames()+1,p.world(),-1);
   req(a.last()==last&&a.bytes()==bytes,"active changed");String sha=SealedRegionalWal.sha(active);
   var pages=new ArrayList<>(root.pages());List<Segment> newest=new ArrayList<>();
   if(!pages.isEmpty()&&pages.getLast().count()<PAGE_CAP){newest.addAll(readPage(dir,pages.removeLast()));}
   else req(pages.size()<MAX_PAGES,"epoch page capacity");
   newest.add(new Segment(p.active(),p.sealedFrames()+1,last,bytes,sha));
   String page=fresh("page");writeNew(dir.resolve(page),pageBytes(newest));pages.add(new PageRef(page,newest.getFirst().first(),newest.getLast().last(),newest.size(),SealedRegionalWal.sha(dir.resolve(page))));
   String rootName=fresh("root");var nr=new Root(p.world(),p.receipt(),last,Math.addExact(p.sealedBytes(),bytes),List.copyOf(pages));
   writeNew(dir.resolve(rootName),rootBytes(nr));barrier.at("new-page-root-forced");
   String nextTail=fresh("tail");writeNew(dir.resolve(nextTail),new byte[0]);barrier.at("new-tail-forced");
   String nextRoot=SealedRegionalWal.sha(dir.resolve(rootName));
   Projection projection=projector==null?null:Objects.requireNonNull(projector.project(p,new Segment(p.active(),p.sealedFrames()+1,last,bytes,sha),nextRoot));
   if(projection!=null)barrier.at("projection-roots-forced");
   var next=new Current(p.world(),p.receipt(),Math.addExact(p.epoch(),1),rootName,nextRoot,nextTail,nr.sealedFrames(),nr.sealedBytes(),projection);
   // After attempted pointer publication this instance must not append even if a callback fails.
   sealed=true;publish(dir,next,barrier);
  }
  void advanceNative(Barrier barrier,Projector projector)throws IOException{
   req(nativeManaged&&nativeRefreshed&&!sealed&&lock.isValid(),"native in-place epoch handoff");
   long nextEpoch=p.epoch()+1,previousLast=last;String world=p.world(),receipt=p.receipt();
   rollover(barrier,projector);
   Current selected=readPointer(dir,world,receipt);Root selectedRoot=readRoot(dir,selected);
   req(selected.epoch()==nextEpoch&&selected.sealedFrames()==previousLast&&Files.isRegularFile(dir.resolve(selected.active()),LinkOption.NOFOLLOW_LINKS)&&Files.size(dir.resolve(selected.active()))==0,"next native active authority mismatch");
   p=selected;root=selectedRoot;last=selected.sealedFrames();bytes=0;nativeRefreshed=false;sealed=false;
  }
  List<Segment> sealedSegments()throws IOException{
   var result=new ArrayList<Segment>();var names=new HashSet<String>();
   for(var page:root.pages())for(var segment:readPage(dir,page)){
    req(names.add(segment.file()),"duplicate sealed segment filename");result.add(segment);
   }
   return List.copyOf(result);
  }
  Segment segmentFor(long seq)throws IOException{
   req(seq>0&&seq<=p.sealedFrames(),"historical sequence outside sealed root");
   for(var ref:root.pages())if(seq>=ref.first()&&seq<=ref.last())for(var seg:readPage(dir,ref))if(seq>=seg.first()&&seq<=seg.last())return seg;
   throw new IOException("missing historical segment");
  }
  // Selected immutable frame lookup: CURRENT binds the segment SHA and exact
  // locator; cache only the verified file identity, never placement payloads.
  // Unix ctime makes same-size/mtime-restored modification invalidate the proof.
  record VerifiedStamp(Object inode,Object device,Object ctime,Object mtime,long bytes){}
  record VerifiedSegment(String sha,VerifiedStamp stamp){}
  private final LinkedHashMap<String,VerifiedSegment> verifiedSegments=new LinkedHashMap<>(16,.75f,true);
  private long directReads,segmentVerifications;
  long directReads(){return directReads;}long segmentVerifications(){return segmentVerifications;}
  private VerifiedStamp stamp(Path f)throws IOException{
   var a=Files.readAttributes(f,"unix:ino,dev,ctime,lastModifiedTime,size,isRegularFile",LinkOption.NOFOLLOW_LINKS);
   req(Boolean.TRUE.equals(a.get("isRegularFile"))&&a.get("ino")!=null&&a.get("dev")!=null&&a.get("ctime")!=null,"stable Unix regular-file identity required");
   return new VerifiedStamp(a.get("ino"),a.get("dev"),a.get("ctime"),a.get("lastModifiedTime"),((Number)a.get("size")).longValue());
  }
  synchronized byte[] readVerifiedFrame(Segment s,long sequence,long offset,int length)throws IOException{
   req(sequence>=s.first()&&sequence<=s.last()&&length>=22&&length<=MAX_TAIL&&offset>=0&&offset<=s.bytes()-length,"verified frame bounds");
   Path f=dir.resolve(s.file());VerifiedStamp before;
   try{before=stamp(f);}catch(UnsupportedOperationException unsupported){throw new IOException("verified offset lookup requires supported file identity",unsupported);}
   req(before.bytes()==s.bytes(),"sealed segment size changed");
   var seen=verifiedSegments.get(s.file());
   if(seen==null||!seen.sha().equals(s.sha())||!seen.stamp().equals(before)){
    verifiedSegments.remove(s.file());
    req(SealedRegionalWal.sha(f).equals(s.sha())&&before.equals(stamp(f)),"sealed segment SHA or identity changed");
    verifiedSegments.put(s.file(),new VerifiedSegment(s.sha(),before));segmentVerifications++;
    while(verifiedSegments.size()>128)verifiedSegments.remove(verifiedSegments.keySet().iterator().next());
   }
   byte[] raw=new byte[length];
   try(var ch=FileChannel.open(f,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){
    var b=ByteBuffer.wrap(raw);long at=offset;while(b.hasRemaining()){int n=ch.read(b,at);req(n>0,"verified frame read");at+=n;}
   }
   if(!before.equals(stamp(f))){verifiedSegments.remove(s.file());throw new IOException("sealed segment changed during lookup");}
   try(var in=new DataInputStream(new ByteArrayInputStream(raw))){
    var frame=SealedRegionalWal.next(in,sequence,p.world());
    req(frame!=null&&frame.raw().length==length&&in.read()==-1,"exact selected native frame");
   }
   directReads++;
   if(Boolean.getBoolean("pnxterra.fixture.directLocatorShadow"))
    req(Arrays.equals(raw,read(sequence)),"direct locator full-scan shadow mismatch");
   return raw;
  }
  byte[] read(long seq)throws IOException{
   req(seq>0&&seq<=last,"sequence outside authority");
   if(seq>p.sealedFrames()){var a=scan(dir.resolve(p.active()),p.sealedFrames()+1,p.world(),seq);req(a.selected()!=null,"missing active sequence");return a.selected();}
   PageRef ref=null;for(var q:root.pages())if(seq>=q.first()&&seq<=q.last()){ref=q;break;}req(ref!=null,"missing page");historicalReads++;
   Segment s=null;for(var q:readPage(dir,ref))if(seq>=q.first()&&seq<=q.last()){s=q;break;}req(s!=null,"missing segment");
   Path f=dir.resolve(s.file());req(Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)&&Files.size(f)==s.bytes()&&SealedRegionalWal.sha(f).equals(s.sha()),"historical segment SHA or size");
   var t=scan(f,s.first(),p.world(),seq);req(t.last()==s.last()&&t.bytes()==s.bytes()&&t.selected()!=null,"historical sequence coverage");return t.selected();
  }
  @Override public void close()throws IOException{try{if(tail!=null)tail.close();}finally{try{lock.close();}finally{lockChannel.close();}}}
 }
}
