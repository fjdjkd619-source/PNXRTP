package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;import java.math.BigInteger;import java.util.*;import java.util.zip.CRC32C;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public final class RecoverNaturalThinIndex {
 static final String WORLD="world|20261228|dimension=0",ROOT="fea61caa7790d4a1f39d24d2a4250a5c98670ef5fc52b1b57d09756467111e5c";
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){in.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),md));}return HexFormat.of().formatHex(md.digest());}
 static final class Acc{
  final static BigInteger MOD=BigInteger.ONE.shiftLeft(256);BigInteger sum=BigInteger.ZERO,xor=BigInteger.ZERO;long count;final MessageDigest md;
  Acc()throws Exception{md=MessageDigest.getInstance("SHA-256");}
  void add(String key,byte[] value){md.reset();md.update(key.getBytes(java.nio.charset.StandardCharsets.UTF_8));md.update((byte)0);BigInteger h=new BigInteger(1,md.digest(value));sum=sum.add(h).mod(MOD);xor=xor.xor(h);count++;}
  String sig(){return count+":"+sum.toString(16)+":"+xor.toString(16);}
 }
 static void event(JournalEvent ev,byte[] raw,Acc acc,Map<ChunkPos,String> ack)throws IOException{
  if(ev instanceof JournalEvent.PlacementCommitted p)acc.add(p.record().key().stableId(),raw==null?PlacementJournal.encodeCurrentEvent(ev):raw);
  else if(ev instanceof JournalEvent.ChunkApplied a){must(a.worldKey().equals(WORLD)&&ack.putIfAbsent(a.target(),a.digest())==null,"unexpected duplicate ACK");}
 }
 public static void main(String[] args)throws Exception{
  Path orig=Path.of(args[0]),dir=Files.createDirectory(Path.of(args[1])).toAbsolutePath(),wal=dir.resolve(orig.getFileName()),cp=Path.of(wal+".checkpoint"),receipt=Path.of(wal+".generation-policy");
  Files.copy(orig,wal);Files.copy(Path.of(orig+".checkpoint"),cp);Files.copy(Path.of(orig+".generation-policy"),receipt);
  String wsha=sha(wal),csha=sha(cp),rsha=sha(receipt);
  must(wsha.equals("77e8b77dd7784b2019fc3605a7198b701dc32376051b9921fb74ea44137df8b8")&&csha.equals("791480f94dd7d4abe947752c2d8cbe203bdb29940f2f4b864298e345f83425bf")&&rsha.equals("20afc401ed26a7f3001ce358a39e0b216277a142400fb9dc2fbd40ff986683d5"),"exact Stage237 stopped authority");
  var expected=new Acc();var ack=new TreeMap<ChunkPos,String>();long wm=JournalCheckpoint.readEach(cp,e->event(e,null,expected,ack));must(wm==450000,"checkpoint watermark");long seq=wm;var crc=new CRC32C();
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
   for(int first;(first=in.read())!=-1;){must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"actual WAL magic");int n=in.readInt();must(n>=10&&n<=64*1024*1024,"bounded frame");byte[] b=new byte[n];in.readFully(b);crc.reset();crc.update(b);must((int)crc.getValue()==in.readInt()&&b[0]==4&&ByteBuffer.wrap(b,2,8).getLong()==++seq,"actual CRC/sequence");if(b[1]==1||b[1]==4)event(PlacementJournal.decode(b),b,expected,ack);}
  }
  must(seq==823413&&expected.count==817586&&ack.size()==37,"actual counts");System.out.println("ACTUAL_THIN_AUTHORITY "+seq+" "+expected.sig()+" ack="+ack.size());
  var lines=Files.readAllLines(receipt);var binding=new GenerationPolicyReceipt.Identity(lines.get(2),lines.get(3),lines.get(4),lines.get(5),lines.get(6));
  long start=System.nanoTime();try(var j=PlacementJournal.openNewWorldImmutableBound(wal,binding)){
   System.out.println("ACTUAL_THIN_OPEN seconds="+((System.nanoTime()-start)/1e9));must(j.lastSequence()==823413,"seq");
   var fs=PlacementJournal.class.getDeclaredField("placementStore");fs.setAccessible(true);var index=(JournalShardedIndex)fs.get(j);
   var fh=PlacementJournal.class.getDeclaredField("history");fh.setAccessible(true);var spool=(JournalEventSpool)fh.get(j);
   var got=new Acc();long begin=System.nanoTime();index.forEach("placements",(id,value)->{must(value.length==32,"actual thin row");var ptr=JournalEventSpool.PlacementLocation.decode(value);got.add(id,spool.readIndexedCurrentPlacement(ptr));});
   must(got.sig().equals(expected.sig()),"all exact logical placement values");System.out.printf("ACTUAL_THIN_LOGICAL_EXACT %s scanSeconds=%.2f%n",got.sig(),(System.nanoTime()-begin)/1e9);
   for(var e:ack.entrySet())must(j.isChunkApplied(WORLD,e.getKey(),e.getValue())&&j.placementDigestFor(e.getKey()).equals(e.getValue()),"durable target digest divergence "+e.getKey());
   var root=(JournalEvent.PlacementCommitted)PlacementJournal.decode(spool.readIndexedCurrentPlacement(JournalEventSpool.PlacementLocation.decode(index.get("placements",ROOT))));
   must(root.record().writes().size()==174680&&root.record().blockEntities().size()==3&&root.record().targetChunks().stream().filter(ack::containsKey).count()==31,"natural root exact 31/34");
   System.out.println("ACTUAL_THIN_ACK_EXACT count=37 naturalRoot31/34, 3 actors");
  }
  must(wsha.equals(sha(wal))&&csha.equals(sha(cp))&&rsha.equals(sha(receipt)),"authority changed");
  Path root=Path.of(wal+".indexes");long total=0,placements=0;try(var stream=Files.walk(root)){for(Path p:stream.filter(Files::isRegularFile).toList()){long n=Files.size(p);total+=n;if(root.relativize(p).toString().contains("placements/"))placements+=n;}}
  must(total<135000000L&&placements<100000000L,"expected actual thin reduction");
  System.out.println("ACTUAL_THIN_INDEX_BYTES total="+total+" placements="+placements+" exactCap=335544320 oldSelective328968793");
  System.out.println("ACTUAL_THIN_REPLAY_PASS 817586 exact logical values, 37 ACK digests, unchanged authority");
 }
}
