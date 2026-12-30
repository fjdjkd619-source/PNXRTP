package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Isolated primitive measurement of native WAL force batching on exact real
 * frames. Not connected to PlacementJournal: no live world, ACK, state
 * projection or quota semantics; not evidence for a production group commit. */
public final class WalGroupSyncWitness {
 static final int MAGIC=0x50584A31, MAX_BYTES=64*1024*1024;
 record Prefix(List<byte[]> frames,long bytes,String sha){}
 private static MessageDigest hash(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
 static Prefix read(Path wal,int count)throws IOException{
  if(count<1||count>8192)throw new IllegalArgumentException("bounded prefix");
  List<byte[]> frames=new ArrayList<>(count);long bytes=0;var digest=hash();
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
   for(int i=1;i<=count;i++){
    int magic=in.readInt(),n=in.readInt();
    if(magic!=MAGIC||n<10||n>MAX_BYTES-12||n+12L>MAX_BYTES-bytes)throw new IOException("invalid/budgeted frame "+i);
    byte[] body=in.readNBytes(n);if(body.length!=n)throw new EOFException("frame body");int expected=in.readInt();
    var crc=new CRC32C();crc.update(body);if((int)crc.getValue()!=expected)throw new IOException("CRC frame "+i);
    var meta=ByteBuffer.wrap(body);if(meta.get()!=4)throw new IOException("unexpected version");meta.get();
    if(meta.getLong()!=i)throw new IOException("nonsequential frame");
    byte[] raw=ByteBuffer.allocate(n+12).putInt(magic).putInt(n).put(body).putInt(expected).array();
    frames.add(raw);digest.update(raw);bytes+=raw.length;
   }
  }
  return new Prefix(List.copyOf(frames),bytes,HexFormat.of().formatHex(digest.digest()));
 }
 static String fileDigest(Path p)throws IOException{
  var d=hash();byte[] b=new byte[16384];try(var in=Files.newInputStream(p)){for(int n;(n=in.read(b))!=-1;)d.update(b,0,n);}return HexFormat.of().formatHex(d.digest());
 }
 static void run(Prefix p,Path target,int grouping)throws IOException{
  if(grouping<1||grouping>64)throw new IllegalArgumentException("bounded group");
  int syncs=0,n=0;long start=System.nanoTime();
  try(var ch=FileChannel.open(target,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE)){
   for(byte[] b:p.frames){ByteBuffer data=ByteBuffer.wrap(b);while(data.hasRemaining())ch.write(data);if(++n%grouping==0){ch.force(true);syncs++;}}
   if(n%grouping!=0){ch.force(true);syncs++;}
  }
  long millis=(System.nanoTime()-start)/1_000_000;
  if(Files.size(target)!=p.bytes||!fileDigest(target).equals(p.sha))throw new IOException("physical readback mismatch");
  System.out.printf(Locale.ROOT,"WAL_FORCE_GROUP grouping=%d frames=%d forceCalls=%d bytes=%d elapsedMillis=%d readback=%s%n",grouping,n,syncs,p.bytes,millis,p.sha);
 }
 public static void main(String[] args)throws Exception{
  if(args.length!=3)throw new IllegalArgumentException("closed source WAL, prefix frames, new output directory");
  Path source=Path.of(args[0]).toRealPath(),out=Files.createDirectory(Path.of(args[2]).toAbsolutePath());
  Prefix prefix=read(source,Integer.parseInt(args[1]));
  for(int trial=0;trial<2;trial++){int[] order=trial==0?new int[]{1,8,16,32}:new int[]{32,16,8,1};for(int group:order)run(prefix,out.resolve("trial"+trial+"-group"+group+".wal"),group);}
  if(!read(source,prefix.frames.size()).sha.equals(prefix.sha))throw new AssertionError("source changed");
  System.out.println("WAL_FORCE_GROUP_READBACK_PASS isolated write+force primitive only; not transaction semantics");
 }
}
