package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Copy-only epoch selection protocol. No live authority retirement, no user world writes.
 * Each epoch is immutable and independently verified before a forced atomic CURRENT switch.
 * Root open authenticates bounded metadata and tail; selected history is verified lazily. */
final class EpochPointer {
 private static final int MAGIC=0x50584531,MAX=4096;
 record Current(long epoch,String world,String receipt,String sourceSha,long totalFrames,long totalBytes,
                LazyRegionalTail.Trust trust,String tailSha,long tailFrames,long tailBytes){}
 record Open(Current current,LazyRegionalTail.Open root,ValidatedTailIndex tail) implements AutoCloseable{
  @Override public void close()throws IOException{tail.close();}
 }
 interface Barrier{void at(String name)throws IOException;}
 static final Barrier NONE=n->{};
 static void req(boolean ok,String message)throws IOException{SealedRegionalWal.require(ok,message);}
 private static String hash(String x)throws IOException{req(x!=null&&x.matches("[0-9a-f]{64}"),"invalid digest");return x;}
 static Path epochDir(Path root,long epoch)throws IOException{req(epoch>0,"invalid epoch");return root.resolve("epoch-"+epoch);}
 private static void checkedDir(Path p)throws IOException{req(Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS),"missing or linked epoch directory");}
 static byte[] encode(Current c)throws IOException{
  req(c.epoch>0&&c.totalFrames>=0&&c.totalBytes>=0&&c.tailFrames>=0&&c.tailBytes>=0&&c.tailBytes<=LazyRegionalTail.MAX_TAIL,"pointer bounds");
  req(c.trust.world().equals(c.world)&&c.trust.seal().frames()>=0&&c.trust.seal().bytes()>=0,"pointer prefix/world");
  req(c.trust.seal().frames()==c.totalFrames-c.tailFrames&&c.trust.seal().bytes()==c.totalBytes-c.tailBytes,"pointer coverage");
  var buffer=new ByteArrayOutputStream();
  try(var o=new DataOutputStream(buffer)){
   o.writeInt(MAGIC);o.writeInt(1);o.writeLong(c.epoch);o.writeUTF(c.world);o.writeUTF(hash(c.receipt));o.writeUTF(hash(c.sourceSha));
   o.writeLong(c.totalFrames);o.writeLong(c.totalBytes);o.writeUTF(hash(c.trust.catalogSha()));
   var seal=c.trust.seal();o.writeUTF(hash(seal.manifestSha()));o.writeUTF(hash(seal.sourceSha()));o.writeLong(seal.bytes());o.writeLong(seal.frames());
   o.writeUTF(hash(c.tailSha));o.writeLong(c.tailFrames);o.writeLong(c.tailBytes);
  }
  byte[] body=buffer.toByteArray();req(body.length+4<=MAX,"pointer exceeds bound");var crc=new CRC32C();crc.update(body);
  return ByteBuffer.allocate(body.length+4).put(body).putInt((int)crc.getValue()).array();
 }
 static Current decode(Path file)throws IOException{
  req(Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)&&Files.size(file)>4&&Files.size(file)<=MAX,"missing, linked or oversized pointer");
  byte[] b=Files.readAllBytes(file);req(b.length>4&&b.length<=MAX,"pointer changed");
  var crc=new CRC32C();crc.update(b,0,b.length-4);
  req((int)crc.getValue()==ByteBuffer.wrap(b,b.length-4,4).getInt(),"pointer CRC32C");
  try(var in=new DataInputStream(new ByteArrayInputStream(b,0,b.length-4))){
   req(in.readInt()==MAGIC&&in.readInt()==1,"pointer format");
   long epoch=in.readLong();String world=in.readUTF(),receipt=hash(in.readUTF()),source=hash(in.readUTF());
   long totalFrames=in.readLong(),totalBytes=in.readLong();String catalog=hash(in.readUTF());
   String manifest=hash(in.readUTF()),prefix=hash(in.readUTF());long prefixBytes=in.readLong(),prefixFrames=in.readLong();
   String tail=hash(in.readUTF());long tailFrames=in.readLong(),tailBytes=in.readLong();
   req(in.read()==-1,"trailing pointer bytes");
   var c=new Current(epoch,world,receipt,source,totalFrames,totalBytes,new LazyRegionalTail.Trust(catalog,new SealedRegionalWal.Root(manifest,prefix,prefixBytes,prefixFrames),world),tail,tailFrames,tailBytes);
   encode(c);return c;
  }
 }
 static Open open(Path root,String world,String receipt,String sourceSha)throws IOException{
  checkedDir(root);Current c=decode(root.resolve("CURRENT"));
  req(c.world.equals(world)&&c.receipt.equals(hash(receipt))&&c.sourceSha.equals(hash(sourceSha)),"wrong world/receipt/authority");
  Path e=epochDir(root,c.epoch);checkedDir(e);checkedDir(e.resolve("catalog"));checkedDir(e.resolve("sealed"));
  var lazy=LazyRegionalTail.open(e.resolve("catalog"),c.trust);var tail=ValidatedTailIndex.open(e.resolve("tail.wal"),lazy);
  try{
   req(tail.sha().equals(c.tailSha)&&tail.frames()==c.tailFrames&&tail.bytes()==c.tailBytes,"pointer tail binding");
   return new Open(c,lazy,tail);
  }catch(IOException|RuntimeException|Error x){try{tail.close();}catch(IOException suppressed){x.addSuppressed(suppressed);}throw x;}
 }
 static void publish(Path root,Current c,Barrier barrier)throws IOException{
  checkedDir(root);encode(c);
  Path lp=root.resolve("publish.lock");
  try(var channel=FileChannel.open(lp,StandardOpenOption.CREATE,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);var lock=channel.tryLock()){
   req(lock!=null&&lock.isValid()&&!lock.isShared(),"publication lock required");
   Path current=root.resolve("CURRENT");
   if(Files.exists(current,LinkOption.NOFOLLOW_LINKS)){
    var prev=decode(current);req(c.epoch==prev.epoch+1&&c.world.equals(prev.world)&&c.receipt.equals(prev.receipt)
     &&c.sourceSha.equals(prev.sourceSha)&&c.totalBytes==prev.totalBytes&&c.totalFrames==prev.totalFrames
     &&c.trust.seal().frames()>=prev.trust.seal().frames(),"epoch replacement does not cover same copy-only authority");
   }else req(c.epoch==1,"pointer must start at epoch 1");
   Path e=epochDir(root,c.epoch);checkedDir(e);checkedDir(e.resolve("catalog"));checkedDir(e.resolve("sealed"));
   var lazy=LazyRegionalTail.open(e.resolve("catalog"),c.trust);
   var manifest=SealedRegionalWal.open(e.resolve("sealed"),c.trust.seal());var digest=SealedRegionalWal.digest();
   long[] prefix={0,0};
   for(int i=0;i<manifest.segments().size();i++)SealedRegionalWal.scanSegment(e.resolve("sealed"),manifest,i,frame->{prefix[0]++;prefix[1]+=frame.raw().length;digest.update(frame.raw());});
   req(prefix[0]==c.trust.seal().frames()&&prefix[1]==c.trust.seal().bytes(),"prefix coverage");
   Path tailPath=e.resolve("tail.wal");
   try(var index=ValidatedTailIndex.open(tailPath,lazy)){
    req(index.sha().equals(c.tailSha)&&index.bytes()==c.tailBytes&&index.frames()==c.tailFrames,"tail coverage");
    try(var in=Files.newInputStream(tailPath,LinkOption.NOFOLLOW_LINKS)){
     byte[] buf=new byte[65536];long nread=0;for(int n;(n=in.read(buf))!=-1;){digest.update(buf,0,n);nread+=n;}
     req(nread==c.tailBytes&&SealedRegionalWal.hex(digest.digest()).equals(c.sourceSha),"candidate not exact full authority");
    }
    try(var t=FileChannel.open(tailPath,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){t.force(true);}
    SealedRegionalWal.forceDirectory(e);SealedRegionalWal.forceDirectory(root);barrier.at("epoch-forced");
    Path tmp=Files.createTempFile(root,"CURRENT-",".tmp");
    try{
     Files.write(tmp,encode(c),StandardOpenOption.TRUNCATE_EXISTING);barrier.at("pointer-written");
     try(var f=FileChannel.open(tmp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){f.force(true);}
     barrier.at("pointer-forced");Files.move(tmp,current,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
     barrier.at("pointer-renamed");SealedRegionalWal.forceDirectory(root);barrier.at("pointer-directory-forced");
    }finally{Files.deleteIfExists(tmp);}
   }
  }catch(OverlappingFileLockException e){throw new IOException("publication lock held",e);}
 }
}
