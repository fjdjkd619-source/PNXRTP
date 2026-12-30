package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.*;
import java.util.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.zip.CRC32C;

public final class RealWideCompaction {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static byte[] hash(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){in.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),md));}return md.digest();}
 static String hex(byte[] b){return HexFormat.of().formatHex(b);}
 static void events(Path raw,JournalCheckpoint.EventConsumer consumer,MessageDigest digest)throws Exception{
  CRC32C crc=new CRC32C();long seq=0;try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(raw)))){
   for(int first;(first=in.read())!=-1;){must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"actual WAL magic");int len=in.readInt();must(len>=10&&len<=64*1024*1024,"WAL length");byte[] b=new byte[len];in.readFully(b);crc.reset();crc.update(b);must((int)crc.getValue()==in.readInt()&&b[0]==4&&ByteBuffer.wrap(b,2,8).getLong()==++seq,"CRC sequence");digest.update(ByteBuffer.allocate(4).putInt(len).array());digest.update(b);if(consumer!=null)consumer.accept(PlacementJournal.decode(b));}
  }must(seq==376222,"actual frame count "+seq);
 }
 static Map<ChunkPos,String> receipts(PlacementJournal j)throws Exception{
  var r=new TreeMap<ChunkPos,String>();
  for(int x=-2;x<=2;x++)for(int z=-2;z<=2;z++){var p=new ChunkPos(x,z);String d=j.placementDigestFor(p);must(j.isChunkApplied("world|20261228|dimension=0",p,d),"missing ACK "+p);r.put(p,d);}
  return r;
 }
 public static void main(String[] args)throws Exception{
  Path raw=Path.of(args[0]),receiptSource=Path.of(args[1]),dir=Path.of(args[2]).toAbsolutePath().normalize();Files.createDirectory(dir);
  must(hex(hash(raw)).equals("9448c0ee6d87f3bd4a83fb98a5a01c14d0013287d3410e1dbe1a8a5e0d424ef1"),"original SHA");
  var lines=Files.readAllLines(receiptSource);must(lines.size()==7&&lines.get(1).equals("immutable-base-v1"),"receipt");
  var identity=new GenerationPolicyReceipt.Identity(lines.get(2),lines.get(3),lines.get(4),lines.get(5),lines.get(6));
  Path wal=dir.resolve(identity.worldKeySha256()+".pnxterra.wal"),receipt=wal.resolveSibling(wal.getFileName()+".generation-policy"),checkpoint=wal.resolveSibling(wal.getFileName()+".checkpoint");
  Files.copy(raw,wal);Files.copy(receiptSource,receipt);byte[] receiptHash=hash(receipt);MessageDigest original=MessageDigest.getInstance("SHA-256");events(raw,null,original);byte[] old=original.digest();long start=System.nanoTime();Map<ChunkPos,String> digest;
  JournalCommittedDiskUsage.resetForTest();
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,identity)){
   must(j.lastSequence()==376222,"source recovery watermark");digest=receipts(j);System.out.println("ACTUAL_WIDE_COPY_OPEN "+((System.nanoTime()-start)/1e9));
   for(var e:digest.entrySet())System.out.println("TARGET "+e.getKey().x()+" "+e.getKey().z()+" "+e.getValue());
   Path index=wal.resolveSibling(wal.getFileName()+".indexes");var md=MessageDigest.getInstance("SHA-256");int files=0;try(var stream=Files.walk(index)){for(Path p:stream.filter(Files::isRegularFile).sorted().toList()){md.update(index.relativize(p).toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));md.update((byte)0);md.update(hash(p));files++;}}
   System.out.println("ACTUAL_WIDE_INDEX_TREE files="+files+" SHA="+hex(md.digest()));start=System.nanoTime();
   j.compact();must(Files.size(wal)==0&&Files.isRegularFile(checkpoint)&&!Files.exists(wal.resolveSibling(wal.getFileName()+".compact")),"native checkpoint not rotated");must(j.lastSequence()==376222&&receipts(j).equals(digest),"compaction changed receipts");must(Arrays.equals(receiptHash,hash(receipt)),"receipt changed");
   System.out.println("ACTUAL_WIDE_COMPRESSED_COMPACT "+((System.nanoTime()-start)/1e9)+" bytes="+Files.size(checkpoint));
  }
  try(var in=new DataInputStream(Files.newInputStream(checkpoint))){must(in.readInt()==0x50584350&&in.readInt()==2,"not v2 checkpoint");}
  MessageDigest restored=MessageDigest.getInstance("SHA-256");long[] n={0};long watermark=JournalCheckpoint.readEach(checkpoint,e->{byte[] b=PlacementJournal.encodeCurrentEvent(e);restored.update(ByteBuffer.allocate(4).putInt(b.length).array());restored.update(b);n[0]++;});
  must(watermark==376222&&n[0]==376222&&MessageDigest.isEqual(old,restored.digest()),"compressed actual logical event replay differs");System.out.println("ACTUAL_WIDE_V2_EXACT_EVENTS "+n[0]+" logicalSHA="+hex(old));
  start=System.nanoTime();try(var j=PlacementJournal.openNewWorldImmutableBound(wal,identity)){
   must(j.lastSequence()==376222&&receipts(j).equals(digest)&&Arrays.equals(receiptHash,hash(receipt)),"actual v2 cold receipts");
   System.out.println("ACTUAL_WIDE_V2_COLD "+((System.nanoTime()-start)/1e9)+" all25=true");
   must(j.appendAnchorStarted("world|20261228|dimension=0",new ChunkPos(10000,-10000))==376223,"tail append");
  }
  start=System.nanoTime();try(var j=PlacementJournal.openNewWorldImmutableBound(wal,identity)){
   must(j.lastSequence()==376223&&j.isAnchorStarted("world|20261228|dimension=0",new ChunkPos(10000,-10000))&&receipts(j).equals(digest),"v2+tail cold");
   System.out.println("ACTUAL_WIDE_V2_TAIL_COLD "+((System.nanoTime()-start)/1e9));
  }
  System.out.println("ACTUAL_WIDE_V2_COMPACTION_PASS exact376222 events, all25 receipts, same binding, legacy original untouched, new tail recovered");
 }
}
