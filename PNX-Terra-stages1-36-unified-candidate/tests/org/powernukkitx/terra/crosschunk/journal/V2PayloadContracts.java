package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;import java.util.*;import java.util.zip.*;
public final class V2PayloadContracts{
 interface Checked{void run()throws Exception;}
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static void refuse(Checked x)throws Exception{try{x.run();throw new AssertionError("incorrect checkpoint accepted");}catch(IOException expected){}}
 static byte[] physical(Path file)throws Exception{byte[] b=Files.readAllBytes(file);int n=ByteBuffer.wrap(b,8,4).getInt();must(b.length==12+n+32,"format");return Arrays.copyOfRange(b,12,12+n);}
 static byte[] frame(byte[] compressed)throws Exception{byte[] h=ByteBuffer.allocate(12).putInt(0x50584350).putInt(2).putInt(compressed.length).array();var md=MessageDigest.getInstance("SHA-256");md.update(h);md.update(compressed);var out=new ByteArrayOutputStream();out.write(h);out.write(compressed);out.write(md.digest());return out.toByteArray();}
 static byte[] zlib(byte[] logical)throws Exception{var out=new ByteArrayOutputStream();try(var z=new DeflaterOutputStream(out)){z.write(logical);}return out.toByteArray();}
 static long logical(List<JournalEvent> es)throws Exception{var b=new ByteArrayOutputStream();try(var d=new DataOutputStream(b)){d.writeLong(es.size());d.writeInt(es.size());for(var e:es)JournalCheckpoint.writeEvent(d,e);}return b.size();}
 public static void main(String[] args)throws Exception{
  Path root=Files.createDirectory(Path.of(args[0]));var es=List.<JournalEvent>of(new JournalEvent.AnchorStarted(1,"world",new ChunkPos(1,2)),new JournalEvent.AnchorCompleted(2,"world",new ChunkPos(1,2)));JournalCheckpoint.EventSource source=sink->{for(var e:es)sink.accept(e);};Path cp=root.resolve("checkpoint");long bytes=logical(es);JournalCheckpoint.writeAtomically(cp,new JournalCheckpoint.Snapshot(2,es));byte[] v1=Files.readAllBytes(cp);int n=0;
  try(var prep=JournalCheckpoint.prepareCompressedPayload(cp,2,2,source,bytes)){must(Arrays.equals(v1,Files.readAllBytes(cp)),"prepare overwrote authority");prep.publish();must(Files.size(cp)==prep.fileBytes()&&JournalCheckpoint.read(cp).events().equals(es),"v2 logical");refuse(prep::publish);n+=3;}
  byte[] v2=Files.readAllBytes(cp);
  try(var prep=JournalCheckpoint.prepareCompressedPayload(cp,2,2,source,bytes)){Path payload;try(var x=Files.list(root)){payload=x.filter(f->f.getFileName().toString().startsWith("checkpoint.payload-")).findFirst().orElseThrow();}byte[] b=Files.readAllBytes(payload);b[b.length/2]^=127;Files.write(payload,b);refuse(prep::publish);must(Arrays.equals(v2,Files.readAllBytes(cp)),"tampered temporary published");n++;}
  refuse(()->JournalCheckpoint.prepareCompressedPayload(cp,2,2,source,bytes-1));refuse(()->JournalCheckpoint.prepareCompressedPayload(cp,2,2,source,bytes+1));refuse(()->JournalCheckpoint.prepareCompressedPayload(cp,2,3,source,bytes));n+=3;
  byte[] z=physical(cp),logical;try(var in=new InflaterInputStream(new ByteArrayInputStream(z))){logical=in.readAllBytes();}
  Path bad=root.resolve("bad");byte[] corrupt=z.clone();corrupt[corrupt.length/2]^=127;Files.write(bad,frame(corrupt));refuse(()->JournalCheckpoint.readEach(bad,e->{throw new AssertionError("replayed corrupt before validation");}));n++;
  Files.write(bad,frame(Arrays.copyOf(z,z.length-1)));refuse(()->JournalCheckpoint.readEach(bad,e->{throw new AssertionError("truncated replay");}));n++;
  Files.write(bad,frame(Arrays.copyOf(z,z.length+1)));refuse(()->JournalCheckpoint.readEach(bad,e->{throw new AssertionError("trailing compressed replay");}));n++;
  Files.write(bad,frame(zlib(Arrays.copyOf(logical,logical.length+1))));refuse(()->JournalCheckpoint.readEach(bad,e->{throw new AssertionError("trailing logical replay");}));n++;
  byte[] badSHA=v2.clone();badSHA[badSHA.length-1]^=1;Files.write(bad,badSHA);refuse(()->JournalCheckpoint.readEach(bad,e->{throw new AssertionError("wrong SHA replay");}));n++;
  var append=new ByteArrayOutputStream();append.write(z);append.write(zlib(new byte[]{1,2,3}));Files.write(bad,frame(append.toByteArray()));refuse(()->JournalCheckpoint.readEach(bad,e->{throw new AssertionError("concat replay");}));n++;
  must(Arrays.equals(v2,Files.readAllBytes(cp)),"old checkpoint changed");System.out.println("V2_PREPARED_AND_CORRUPTION_PASS cases="+n);
  String world="w".repeat(256);int count=1000000;Path large=root.resolve("large");
  JournalCheckpoint.writeCompressedAtomically(large,count,count,sink->{for(int i=1;i<=count;i++)sink.accept(new JournalEvent.AnchorStarted(i,world,new ChunkPos(i,-i)));});
  long[] got={0};must(JournalCheckpoint.readEach(large,event->{var e=(JournalEvent.AnchorStarted)event;long i=++got[0];must(e.sequence()==i&&e.anchor().x()==i&&e.anchor().z()==-i&&e.worldKey().equals(world),"large event");})==count&&got[0]==count,"large streaming replay");refuse(()->JournalCheckpoint.read(large));
  System.out.println("V2_LOGICAL_CAP_STREAM_PASS events="+count+" compressed="+Files.size(large)+" directSnapshotRefused=true");
 }
}
