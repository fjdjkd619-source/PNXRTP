package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;import java.math.BigInteger;import java.util.*;import java.util.zip.CRC32C;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public final class RealWideCompressedIndex {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){in.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),md));}return HexFormat.of().formatHex(md.digest());}
 static final class Accumulator {
  static final BigInteger MOD=BigInteger.ONE.shiftLeft(256);BigInteger sum=BigInteger.ZERO,xor=BigInteger.ZERO;long count;
  final MessageDigest md;
  Accumulator()throws NoSuchAlgorithmException{md=MessageDigest.getInstance("SHA-256");}
  void add(String key,byte[] value){md.reset();md.update(key.getBytes(java.nio.charset.StandardCharsets.UTF_8));md.update((byte)0);BigInteger h=new BigInteger(1,md.digest(value));sum=sum.add(h).mod(MOD);xor=xor.xor(h);count++;}
  String signature(){return count+":"+sum.toString(16)+":"+xor.toString(16);}
 }
 static Accumulator source(Path wal)throws Exception{
  var a=new Accumulator();long sequence=0;var crc=new CRC32C();
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
   for(int first;(first=in.read())!=-1;){must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"WAL magic");int n=in.readInt();must(n>=10&&n<=64*1024*1024,"frame length");byte[] b=new byte[n];in.readFully(b);crc.reset();crc.update(b);must((int)crc.getValue()==in.readInt()&&b[0]==4&&ByteBuffer.wrap(b,2,8).getLong()==++sequence,"CRC/sequence");if(b[1]==1){var e=(JournalEvent.PlacementCommitted)PlacementJournal.decode(b);a.add(e.record().key().stableId(),b);}}
  }
  must(sequence==376222&&a.count==373155,"event counts");return a;
 }
 public static void main(String[] args)throws Exception{
  Path raw=Path.of(args[0]),receipt=Path.of(args[1]),dir=Files.createDirectory(Path.of(args[2]));String origin=sha(raw);must(origin.equals("9448c0ee6d87f3bd4a83fb98a5a01c14d0013287d3410e1dbe1a8a5e0d424ef1"),"WAL input");
  var expected=source(raw);var lines=Files.readAllLines(receipt);var binding=new GenerationPolicyReceipt.Identity(lines.get(2),lines.get(3),lines.get(4),lines.get(5),lines.get(6));
  Path wal=dir.resolve(binding.worldKeySha256()+".pnxterra.wal"),r=wal.resolveSibling(wal.getFileName()+".generation-policy");Files.copy(raw,wal);Files.copy(receipt,r);
  long start=System.nanoTime();try(var j=PlacementJournal.openNewWorldImmutableBound(wal,binding)){
   System.out.println("COMPRESSED_INDEX_OPEN seconds="+((System.nanoTime()-start)/1e9));must(j.lastSequence()==376222,"sequence");
   var field=PlacementJournal.class.getDeclaredField("placementStore");field.setAccessible(true);var index=(JournalShardedIndex)field.get(j);var a=new Accumulator();index.forEach("placements",a::add);must(a.signature().equals(expected.signature()),"logical placement index divergence");
   System.out.println("COMPRESSED_INDEX_LOGICAL_EXACT "+a.signature());
   for(int x=-2;x<=2;x++)for(int z=-2;z<=2;z++){var p=new ChunkPos(x,z);String d=j.placementDigestFor(p);must(j.isChunkApplied("world|20261228|dimension=0",p,d),"ACK "+p);System.out.println("TARGET "+x+" "+z+" "+d);}
  }
  must(origin.equals(sha(wal))&&sha(receipt).equals(sha(r)),"authoritative bytes changed");
  Path root=wal.resolveSibling(wal.getFileName()+".indexes");long total=0,placements=0;try(var stream=Files.walk(root)){for(Path p:stream.filter(Files::isRegularFile).toList()){long n=Files.size(p);total+=n;if(root.relativize(p).toString().contains("placements/"))placements+=n;}}
  System.out.println("COMPRESSED_INDEX_BYTES total="+total+" placements="+placements);System.out.println("COMPRESSED_INDEX_FULL_REPLAY_PASS 373155 exact logical placements, all25 ACK, unmodified WAL and binding");
 }
}
