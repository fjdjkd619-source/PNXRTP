package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;

/** Fresh same-call metadata admission only. No path, inode, attributes, bytes, or digest cache. */
final class CowObjectStatTrace {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.cowObjectStat");
 static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.cowObjectStatTrace");
 private static final class Counts {
  long direct,packed,explicitMeta,directNs,packedNs;
 }
 private static final ThreadLocal<Counts> COUNTS=ThreadLocal.withInitial(Counts::new);
 static long start(){return TRACE?System.nanoTime():0;}
 static void req(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
 static long size(Path p,long bound,boolean exact,String why)throws IOException{
  long size;
  if(ENABLED){
   BasicFileAttributes a=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   req(a.isRegularFile(),why);size=a.size();
  }else{
   req(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),why);
   size=Files.size(p);
  }
  req(exact?size==bound:size<=bound,why);return size;
 }
 /** Direct-object read is bounded and nofollow; SHA still checked by original caller.
  * The packed read already has a nofollow channel and keeps its exact existing path. */
 static byte[] directBytes(Path p,long admitted)throws IOException{
  req(admitted>=0&&admitted<=Integer.MAX_VALUE,"object missing or bound");
  try(var ch=FileChannel.open(p,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){
   req(ch.size()==admitted,"object changed size");
   byte[] raw=new byte[(int)admitted];
   PackedCowObjects.readExact(ch,ByteBuffer.wrap(raw),0);
   req(ch.read(ByteBuffer.allocate(1),admitted)==-1,"object grew");
   return raw;
  }
 }
 /** Only verified successful native object reads count. Explicit admission metadata
  * operations only, not inferred system calls or complete workload totals. */
 static void verified(boolean packed,long elapsed){
  if(!TRACE)return;
  Counts c=COUNTS.get();if(packed){c.packed++;c.packedNs+=elapsed;}else{c.direct++;c.directNs+=elapsed;}
  c.explicitMeta+=ENABLED?1:2;
  long n=c.packed+c.direct;
  if(n<=8||(n&1023)==0){
   String line="P121_COW_OBJECT_STAT n="+n+" enabled="+ENABLED+" direct="+c.direct+" packed="+c.packed+
    " explicitMeta="+c.explicitMeta+" directNs="+c.directNs+" packedNs="+c.packedNs+" tid="+Thread.currentThread().threadId()+"\n";
   byte[] bytes=line.getBytes(java.nio.charset.StandardCharsets.UTF_8);System.out.write(bytes,0,bytes.length);
  }
 }
}
