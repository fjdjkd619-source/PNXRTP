package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;import java.math.BigInteger;import java.util.*;import java.util.zip.CRC32C;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public class RecoverP121 {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){in.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),md));}return HexFormat.of().formatHex(md.digest());}
 static final class Acc{
 final static BigInteger MOD=BigInteger.ONE.shiftLeft(256);BigInteger sum=BigInteger.ZERO,xor=BigInteger.ZERO;long count;final MessageDigest md;
 Acc()throws Exception{md=MessageDigest.getInstance("SHA-256");}
 void add(String key,byte[] value){md.reset();md.update(key.getBytes(java.nio.charset.StandardCharsets.UTF_8));md.update((byte)0);BigInteger h=new BigInteger(1,md.digest(value));sum=sum.add(h).mod(MOD);xor=xor.xor(h);count++;}
 String sig(){return count+":"+sum.toString(16)+":"+xor.toString(16);}
 }
 public static void main(String[] args)throws Exception{
 Path orig=Path.of(args[0]),dir=Files.createDirectory(Path.of(args[1])).toAbsolutePath(),wal=dir.resolve(orig.getFileName()),receipt=Path.of(wal+".generation-policy");
 Files.copy(orig,wal);Files.copy(Path.of(orig+".generation-policy"),receipt);
 String wsha=sha(wal),rsha=sha(receipt);var expected=new Acc();var ids=new HashSet<String>();long seq=0;var crc=new CRC32C();
 try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
 for(int first;(first=in.read())!=-1;){must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"magic");int n=in.readInt();must(n>=10&&n<=64*1024*1024,"bounded frame");byte[] b=new byte[n];in.readFully(b);crc.reset();crc.update(b);must((int)crc.getValue()==in.readInt()&&b[0]==4&&ByteBuffer.wrap(b,2,8).getLong()==++seq,"CRC/sequence");if(b[1]==1){var p=(JournalEvent.PlacementCommitted)PlacementJournal.decode(b);var id=p.record().key().stableId();if(ids.add(id))expected.add(id,b);}}
 }
 System.out.println("AUTHORITY "+seq+" "+expected.sig()+" WAL="+wsha);ids.clear();ids=null;
 var lines=Files.readAllLines(receipt);var binding=new GenerationPolicyReceipt.Identity(lines.get(2),lines.get(3),lines.get(4),lines.get(5),lines.get(6));
 long start=System.nanoTime();try(var j=PlacementJournal.openNewWorldImmutableBound(wal,binding)){
 System.out.printf("OPEN seconds=%.3f%n",(System.nanoTime()-start)/1e9);must(j.lastSequence()==seq,"sequence");
 var fs=PlacementJournal.class.getDeclaredField("placementStore");fs.setAccessible(true);var index=(JournalShardedIndex)fs.get(j);
 var fh=PlacementJournal.class.getDeclaredField("history");fh.setAccessible(true);var spool=(JournalEventSpool)fh.get(j);
 var got=new Acc();index.forEach("placements",(id,value)->{must(value.length==32,"thin row");got.add(id,spool.readIndexedCurrentPlacement(JournalEventSpool.PlacementLocation.decode(value)));});
 must(got.sig().equals(expected.sig()),"logical placement discrepancy");System.out.println("LOGICAL_EXACT "+got.sig());
 }
 must(wsha.equals(sha(wal))&&rsha.equals(sha(receipt)),"authority changed");
 Path root=Path.of(wal+".indexes");var md=MessageDigest.getInstance("SHA-256");try(var s=Files.walk(root)){for(Path p:s.filter(Files::isRegularFile).sorted().toList()){md.update(root.relativize(p).toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));md.update((byte)0);md.update(HexFormat.of().parseHex(sha(p)));}}System.out.println("DERIVED_EXACT "+HexFormat.of().formatHex(md.digest()));System.out.println("PASS");
 }
}
