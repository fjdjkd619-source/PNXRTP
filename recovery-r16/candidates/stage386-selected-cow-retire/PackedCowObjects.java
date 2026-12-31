package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Batched immutable derived COW objects. The pointer continues to name exact
 * SHA256 object identities. Pack indexes are only locators; each selected
 * object's bytes are independently verified. Pack contents are forced and
 * renamed before the caller publishes CURRENT. A failed transaction may leave
 * unreachable packs/temps, never retire previous authoritative bytes. */
final class PackedCowObjects {
 static final int RAW_CAP=16*1024*1024,SMALL=64*1024,ENTRY=40,HEADER=20,MAX_ITEMS=65536,MAGIC=0x50584350;
 static final long MAX_PACK=HEADER+4L+RAW_CAP+MAX_ITEMS*(long)ENTRY;
 private static final HexFormat HEX=HexFormat.of();
 private static final ThreadLocal<Scope> ACTIVE=new ThreadLocal<>();
 private static final Map<Path,List<Path>> roots=new LinkedHashMap<>(16,.75f,true);
 private static final Map<Path,Index> indices=new LinkedHashMap<>(16,.75f,true);
 private static final Map<Lookup,Ref> recent=new LinkedHashMap<>(16,.75f,true);
 private record Lookup(Path root,String sha){}
 private record Ref(Path path,int offset,int length,long fileBytes){}
 private record Index(Path path,byte[] refs,int count,int dataStart,long fileBytes){}
 private static final class Builder{
  final TreeMap<String,byte[]> objects=new TreeMap<>();int bytes;
  void clear(){objects.clear();bytes=0;}
 }
 static final class Scope implements AutoCloseable{
  final Map<Path,Builder> builders=new HashMap<>();
  final JournalHeapBudget.Lease heap;
  int packedCount,packs;long bytes;boolean closed;
  Scope()throws IOException{
   if(ACTIVE.get()!=null)throw new IOException("nested derived pack transaction");
   heap=JournalHeapBudget.reserve(96L*1024*1024);ACTIVE.set(this);
  }
  void flush()throws IOException{
   for(var e:builders.entrySet())flushOne(this,e.getKey(),e.getValue());
   System.out.printf(Locale.ROOT,"PACKED_COW_FORCED packs=%d objects=%d bytes=%d%n",packs,packedCount,bytes);
  }
  @Override public void close(){if(!closed){closed=true;ACTIVE.remove();builders.clear();heap.close();}}
 }
 static Scope begin()throws IOException{return new Scope();}
 static boolean canPack(byte[] raw){return ACTIVE.get()!=null&&raw.length<=SMALL;}
 static String sha(byte[] raw){return SealedRegionalWal.hex(SealedRegionalWal.digest().digest(raw));}
 static void req(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
 static Path canon(Path root){return root.toAbsolutePath().normalize();}
 static Path dir(Path root){return root.resolve("packed");}
 static String publish(Path root,String digest,byte[] raw)throws IOException{
  Scope scope=ACTIVE.get();req(scope!=null&&raw.length<=SMALL&&sha(raw).equals(digest),"packed object input");
  root=canon(root);Builder b=scope.builders.get(root);
  if(b==null){req(scope.builders.size()<2,"maximum two native projection roots per transaction");b=new Builder();scope.builders.put(root,b);}
  byte[] previous=b.objects.get(digest);
  if(previous!=null){req(Arrays.equals(previous,raw),"staged content collision");return digest;}
  byte[] old=readCommitted(root,digest,SMALL);
  if(old!=null){req(Arrays.equals(old,raw),"packed content collision");return digest;}
  if(raw.length>RAW_CAP-b.bytes||b.objects.size()>=MAX_ITEMS)flushOne(scope,root,b);
  b.objects.put(digest,raw.clone());b.bytes+=raw.length;return digest;
 }
 static void flushOne(Scope scope,Path root,Builder b)throws IOException{
  if(b.objects.isEmpty())return;
  int count=b.objects.size(),refBytes=Math.multiplyExact(count,ENTRY),dataStart=HEADER+refBytes+4;
  int total=Math.addExact(dataStart,b.bytes);req(total<=MAX_PACK,"pack byte bound");
  var out=ByteBuffer.allocate(total);out.putInt(MAGIC).putInt(1).putInt(count).putInt(refBytes).putInt(b.bytes);
  int off=0;for(var e:b.objects.entrySet()){
   out.put(HEX.parseHex(e.getKey())).putInt(off).putInt(e.getValue().length);off+=e.getValue().length;
  }
  var crc=new CRC32C();crc.update(out.array(),0,out.position());out.putInt((int)crc.getValue());
  for(byte[] raw:b.objects.values())out.put(raw);
  req(out.position()==total,"complete packed byte count");String content=sha(out.array());
  Path directory=dir(root);Files.createDirectories(directory);req(Files.isDirectory(directory,LinkOption.NOFOLLOW_LINKS),"packed object root");
  Path dest=directory.resolve("pack-"+content+".bin");
  if(Files.exists(dest,LinkOption.NOFOLLOW_LINKS)){
   req(Files.isRegularFile(dest,LinkOption.NOFOLLOW_LINKS)&&Files.size(dest)==total&&SealedRegionalWal.sha(dest).equals(content),"packed file collision");
  }else{
   Path temp=directory.resolve("pending-"+UUID.randomUUID()+".tmp");
   try(var budget=EpochPublicationBudget.reserve(dest,total,true)){
    Files.write(temp,out.array(),StandardOpenOption.CREATE_NEW);
    try(var f=FileChannel.open(temp,StandardOpenOption.WRITE)){f.force(true);}
    Files.move(temp,dest,StandardCopyOption.ATOMIC_MOVE);SealedRegionalWal.forceDirectory(directory);SealedRegionalWal.forceDirectory(root);
    budget.commit();
   }
  }
  // Newly published immutable catalog. Pointer has not been advanced yet.
  synchronized(PackedCowObjects.class){roots.remove(root);}
  scope.packs++;scope.packedCount+=count;scope.bytes+=total;b.clear();
 }
 static byte[] read(Path root,String digest,long limit)throws IOException{
  root=canon(root);Scope scope=ACTIVE.get();if(scope!=null){Builder b=scope.builders.get(root);if(b!=null){
   byte[] staged=b.objects.get(digest);if(staged!=null){req(staged.length<=limit&&sha(staged).equals(digest),"staged object bound/hash");return staged.clone();}
  }}
  return readCommitted(root,digest,limit);
 }
 static byte[] readCommitted(Path root,String digest,long limit)throws IOException{
  Ref ref=find(root,digest);if(ref==null)return null;
  req(ref.length()>=0&&ref.length()<=limit&&Files.isRegularFile(ref.path(),LinkOption.NOFOLLOW_LINKS)&&Files.size(ref.path())==ref.fileBytes(),"packed object path/size");
  byte[] raw=new byte[ref.length()];try(var channel=FileChannel.open(ref.path(),StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){
   readExact(channel,ByteBuffer.wrap(raw),ref.offset());
  }
  req(sha(raw).equals(digest),"selected packed object SHA");return raw;
 }
 static void readExact(FileChannel ch,ByteBuffer buffer,long at)throws IOException{
  while(buffer.hasRemaining()){int got=ch.read(buffer,at);req(got>0,"short packed object");at+=got;}
 }
 private static <K,V> void trim(Map<K,V> map,int max){while(map.size()>max)map.remove(map.keySet().iterator().next());}
 private record PackTime(Path path,long time){}
 private static List<Path> packs(Path root)throws IOException{
  List<Path> list=roots.get(root);if(list!=null)return list;Path directory=dir(root);
  if(!Files.exists(directory,LinkOption.NOFOLLOW_LINKS)){roots.put(root,List.of());trim(roots,16);return List.of();}
  req(Files.isDirectory(directory,LinkOption.NOFOLLOW_LINKS),"packed root type");
  var all=new ArrayList<PackTime>();
  try(var files=Files.list(directory)){for(var it=files.iterator();it.hasNext();){
   Path file=it.next();String name=file.getFileName().toString();req(Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS),"packed entry type");
   if(name.matches("pending-[0-9a-f-]{36}\\.tmp"))continue; // incomplete unselected work remains charged to native disk inventory
   req(name.matches("pack-[0-9a-f]{64}\\.bin")&&all.size()<16384,"packed catalog name/count");
   all.add(new PackTime(file,Files.getLastModifiedTime(file,LinkOption.NOFOLLOW_LINKS).toMillis()));
  }}
  all.sort(Comparator.comparingLong(PackTime::time).reversed().thenComparing(x->x.path().toString()));
  list=all.stream().map(PackTime::path).toList();roots.put(root,list);trim(roots,16);return list;
 }
 private static int compare(byte[] raw,int a,byte[] target,int b){
  for(int i=0;i<32;i++){int cmp=Integer.compare(raw[a+i]&255,target[b+i]&255);if(cmp!=0)return cmp;}return 0;
 }
 private static Index index(Path path)throws IOException{
  Index prior=indices.get(path);if(prior!=null)return prior;
  req(Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS),"pack file type");long fileBytes=Files.size(path);
  req(fileBytes>=HEADER+4&&fileBytes<=MAX_PACK,"pack file bounds");
  try(var ch=FileChannel.open(path,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){
   var h=ByteBuffer.allocate(HEADER);readExact(ch,h,0);h.flip();
   req(h.getInt()==MAGIC&&h.getInt()==1,"pack header");
   int count=h.getInt(),refBytes=h.getInt(),dataBytes=h.getInt();
   req(count>0&&count<=MAX_ITEMS&&refBytes==count*ENTRY&&dataBytes>=0&&dataBytes<=RAW_CAP&&fileBytes==HEADER+(long)refBytes+4+dataBytes,"pack counts/size");
   var b=ByteBuffer.allocate(refBytes+4);readExact(ch,b,HEADER);
   var crc=new CRC32C();crc.update(h.array(),0,HEADER);crc.update(b.array(),0,refBytes);
   req(ByteBuffer.wrap(b.array()).getInt(refBytes)==(int)crc.getValue(),"pack locator CRC");
   int offset=0;for(int i=0;i<count;i++){
    int idx=i*ENTRY;int rowOffset=b.getInt(idx+32),length=b.getInt(idx+36);
    req((i==0||compare(b.array(),idx-ENTRY,b.array(),idx)<0)&&rowOffset==offset&&length>=0&&length<=SMALL&&length<=dataBytes-offset,"pack locator order/range");
    offset+=length;
   }req(offset==dataBytes,"pack data coverage");
   Index next=new Index(path,b.array(),count,HEADER+refBytes+4,fileBytes);indices.put(path,next);trim(indices,16);return next;
  }
 }
 /** Only used by a stopped-world exclusive selected-root verifier. */
 static Path selectedPack(Path root,String digest)throws IOException{Ref ref=find(root,digest);return ref==null?null:ref.path();}
 static synchronized Ref find(Path root,String digest)throws IOException{
  root=canon(root);req(digest.matches("[0-9a-f]{64}"),"object digest");
  var key=new Lookup(root,digest);Ref cached=recent.get(key);if(cached!=null)return cached;
  byte[] target=HEX.parseHex(digest);
  for(Path path:packs(root)){
   var idx=index(path);int low=0,high=idx.count()-1;
   while(low<=high){int mid=(low+high)>>>1,at=mid*ENTRY,cmp=compare(idx.refs(),at,target,0);
    if(cmp<0)low=mid+1;else if(cmp>0)high=mid-1;else{
     var raw=ByteBuffer.wrap(idx.refs());Ref hit=new Ref(path,idx.dataStart()+raw.getInt(at+32),raw.getInt(at+36),idx.fileBytes());
     recent.put(key,hit);trim(recent,32768);return hit;
    }
   }
  }
  return null;
 }
}
