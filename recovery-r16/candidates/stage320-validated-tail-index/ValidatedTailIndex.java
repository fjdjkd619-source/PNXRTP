package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.util.*;

/** One bounded chronological scan, after which arbitrary regional requests
 * reuse the validated locked byte image. Immutable source unchanged.
 * This is only an offline proof; live append authority is not modified. */
final class ValidatedTailIndex implements AutoCloseable {
 private static final int MAX_REFERENCES=300000;
 private record Slice(int offset,int length,long sequence){}
 private final FileChannel authority;
 private final FileLock lock;
 private final byte[] bytes;
 private final LazyRegionalTail.Trust trusted;
 private final Map<RegionalEventRouting.Region,List<Slice>> byRegion;
 private final String sha;
 private final long frames;
 private boolean closed;
 private ValidatedTailIndex(FileChannel authority,FileLock lock,byte[] bytes,LazyRegionalTail.Trust trusted,Map<RegionalEventRouting.Region,List<Slice>> index,long frames){
  this.authority=authority;this.lock=lock;this.bytes=bytes;this.trusted=trusted;this.byRegion=index;this.frames=frames;
  var d=SealedRegionalWal.digest();sha=SealedRegionalWal.hex(d.digest(bytes));
 }
 static ValidatedTailIndex open(Path tail,LazyRegionalTail.Open root)throws IOException{
  SealedRegionalWal.require(Files.isRegularFile(tail,LinkOption.NOFOLLOW_LINKS),"tail not regular");
  var c=FileChannel.open(tail,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);
  FileLock lock=null;
  try{
   try{lock=c.tryLock();}catch(OverlappingFileLockException e){throw new IOException("exclusive stopped tail lock required",e);}
   SealedRegionalWal.require(lock!=null&&lock.isValid()&&!lock.isShared(),"exclusive stopped tail lock required");
   long size=c.size();SealedRegionalWal.require(size<=LazyRegionalTail.MAX_TAIL,"tail exceeds bounded history budget");
   byte[] raw=new byte[(int)size];var b=ByteBuffer.wrap(raw);
   while(b.hasRemaining()){if(c.read(b)<0)throw new EOFException("tail truncated");}
   SealedRegionalWal.require(c.size()==size,"tail size changed");
   var mutable=new TreeMap<RegionalEventRouting.Region,List<Slice>>();int offset=0,refs=0;long frames=0;
   while(offset<raw.length){
    SealedRegionalWal.require(raw.length-offset>=12,"torn tail frame header/trailer");
    int len=ByteBuffer.wrap(raw,offset+4,4).getInt();
    SealedRegionalWal.require(len>=10&&len<=raw.length-offset-12,"invalid bounded tail frame length");
    int frameBytes=len+12;var nextSeq=root.trust().seal().frames()+frames+1;
    SealedRegionalWal.require(nextSeq>0,"tail sequence exhausted");
    try(var in=new DataInputStream(new ByteArrayInputStream(raw,offset,frameBytes))){
     var f=SealedRegionalWal.next(in,nextSeq,root.trust().world());
     SealedRegionalWal.require(f!=null&&in.read()==-1,"tail frame boundary mismatch");
     var slice=new Slice(offset,frameBytes,nextSeq);
     for(var region:f.route().requiredRegions()){
      SealedRegionalWal.require(++refs<=MAX_REFERENCES,"bounded tail regional reference budget exceeded");
      mutable.computeIfAbsent(region,k->new ArrayList<>()).add(slice);
     }
    }
    frames++;offset+=frameBytes;
   }
   var frozen=new TreeMap<RegionalEventRouting.Region,List<Slice>>();
   mutable.forEach((r,s)->frozen.put(r,List.copyOf(s)));
   return new ValidatedTailIndex(c,lock,raw,root.trust(),Collections.unmodifiableMap(frozen),frames);
  }catch(IOException|RuntimeException|Error e){
   if(lock!=null)try{lock.close();}catch(IOException x){e.addSuppressed(x);}
   try{c.close();}catch(IOException x){e.addSuppressed(x);}throw e;
  }
 }
 synchronized long scan(LazyRegionalTail.Open root,RegionalEventRouting.Region region,SealedRegionalWal.FrameVisitor staged)throws IOException{
  SealedRegionalWal.require(!closed&&lock.isValid()&&authority.size()==bytes.length,"tail snapshot no longer locked");
  SealedRegionalWal.require(trusted.equals(root.trust())&&trusted.world().equals(region.worldKey()),"tail snapshot root/world mismatch");
  var slices=byRegion.getOrDefault(region,List.of());
  for(var s:slices)try(var in=new DataInputStream(new ByteArrayInputStream(bytes,s.offset,s.length))){
   var frame=SealedRegionalWal.next(in,s.sequence,trusted.world());
   SealedRegionalWal.require(frame!=null&&in.read()==-1&&frame.route().requiredRegions().contains(region),"tail index route mismatch");
   staged.visit(frame); // independent decoded copy; caller never sees underlying byte array
  }
  return slices.size();
 }
 long frames(){return frames;} int bytes(){return bytes.length;} String sha(){return sha;}
 int regions(){return byRegion.size();}
 @Override public synchronized void close()throws IOException{if(!closed){closed=true;try{lock.close();}finally{authority.close();}}}
}
