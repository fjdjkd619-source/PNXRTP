package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;import java.math.BigInteger;import java.util.*;import java.util.zip.CRC32C;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public final class RecoverNaturalSelectiveIndex {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){in.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),md));}return HexFormat.of().formatHex(md.digest());}
 static final class Acc {
  static final BigInteger MOD=BigInteger.ONE.shiftLeft(256);BigInteger sum=BigInteger.ZERO,xor=BigInteger.ZERO;long count;final MessageDigest md;
  Acc()throws Exception{md=MessageDigest.getInstance("SHA-256");}
  void add(String key,byte[] value){md.reset();md.update(key.getBytes(java.nio.charset.StandardCharsets.UTF_8));md.update((byte)0);BigInteger h=new BigInteger(1,md.digest(value));sum=sum.add(h).mod(MOD);xor=xor.xor(h);count++;}
  String signature(){return count+":"+sum.toString(16)+":"+xor.toString(16);}
 }
 static final String ROOT="fea61caa7790d4a1f39d24d2a4250a5c98670ef5fc52b1b57d09756467111e5c";
 public static void main(String[] args)throws Exception{
  Path original=Path.of(args[0]),dir=Files.createDirectory(Path.of(args[1])).toAbsolutePath();
  Path wal=dir.resolve(original.getFileName()),cp=wal.resolveSibling(wal.getFileName()+".checkpoint"),receipt=wal.resolveSibling(wal.getFileName()+".generation-policy");
  Files.copy(original,wal);Files.copy(original.resolveSibling(original.getFileName()+".checkpoint"),cp);Files.copy(original.resolveSibling(original.getFileName()+".generation-policy"),receipt);
  String wsha=sha(wal),csha=sha(cp),rsha=sha(receipt);
  var expected=new Acc();
  long wm=JournalCheckpoint.readEach(cp,event->{if(event instanceof JournalEvent.PlacementCommitted p)expected.add(p.record().key().stableId(),PlacementJournal.encodeCurrentEvent(event));});
  must(wm==450028,"checkpoint watermark");long seq=wm;var crc=new CRC32C();
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
   for(int first;(first=in.read())!=-1;){must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"WAL magic");int n=in.readInt();must(n>=10&&n<=64*1024*1024,"bounded frame");byte[] b=new byte[n];in.readFully(b);crc.reset();crc.update(b);must((int)crc.getValue()==in.readInt()&&b[0]==4&&ByteBuffer.wrap(b,2,8).getLong()==++seq,"CRC/sequence");if(b[1]==1){var p=(JournalEvent.PlacementCommitted)PlacementJournal.decode(b);expected.add(p.record().key().stableId(),b);}}
  }
  must(seq==620194&&expected.count==615765,"actual stopped journal counts");System.out.println("AUTHORITY "+wm+" "+seq+" "+expected.signature());
  var lines=Files.readAllLines(receipt);var binding=new GenerationPolicyReceipt.Identity(lines.get(2),lines.get(3),lines.get(4),lines.get(5),lines.get(6));
  long start=System.nanoTime();try(var j=PlacementJournal.openNewWorldImmutableBound(wal,binding)){
   System.out.println("SELECTIVE_INDEX_OPEN seconds="+((System.nanoTime()-start)/1e9));must(j.lastSequence()==620194,"sequence");
   var field=PlacementJournal.class.getDeclaredField("placementStore");field.setAccessible(true);var index=(JournalShardedIndex)field.get(j);var a=new Acc();index.forEach("placements",a::add);must(a.signature().equals(expected.signature()),"logical placement index divergence");
   System.out.println("SELECTIVE_INDEX_LOGICAL_EXACT "+a.signature());
   var p=(JournalEvent.PlacementCommitted)PlacementJournal.decode(index.get("placements",ROOT));must(p.record().writes().size()==174680&&p.record().blockEntities().size()==3&&p.record().targetChunks().size()==34,"original natural root preserved");
   System.out.println("NATURAL_ROOT_READBACK "+p.record().key().stableId()+" 174680 writes 3 actors 34 target chunks");
  }
  must(wsha.equals(sha(wal))&&csha.equals(sha(cp))&&rsha.equals(sha(receipt)),"authority changed");
  Path root=wal.resolveSibling(wal.getFileName()+".indexes");long total=0,placements=0;try(var stream=Files.walk(root)){for(Path p:stream.filter(Files::isRegularFile).toList()){long n=Files.size(p);total+=n;if(root.relativize(p).toString().contains("placements/"))placements+=n;}}
  must(total<260000000L&&placements<230000000L,"expected significant selective savings");
  System.out.println("SELECTIVE_INDEX_BYTES total="+total+" placements="+placements+" exactCap=335544320");
  System.out.println("SELECTIVE_ACTUAL_REPLAY_PASS 615765 placements; unmodified receipt, tail, checkpoint");
 }
}
