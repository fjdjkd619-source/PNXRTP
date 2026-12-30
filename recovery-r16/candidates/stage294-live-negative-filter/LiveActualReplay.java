package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;import java.util.*;import java.util.zip.CRC32C;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public final class LiveActualReplay{
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){in.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),md));}return HexFormat.of().formatHex(md.digest());}
 static void flush(PlacementJournal j,List<PlacementRecord> group)throws IOException{
  if(group.isEmpty())return;
  try{j.appendPlacementGroupForTest(group);}
  catch(PlacementJournal.GroupPlanLimitException limit){for(var r:group)j.appendPlacement(r);}
  group.clear();
 }
 public static void main(String[] args)throws Exception{
 Path orig=Path.of(args[0]),dir=Files.createDirectory(Path.of(args[1])).toAbsolutePath(),wal=dir.resolve(orig.getFileName());
 var lines=Files.readAllLines(Path.of(orig+".generation-policy"));
 var binding=new GenerationPolicyReceipt.Identity(lines.get(2),lines.get(3),lines.get(4),lines.get(5),lines.get(6));GenerationPolicyReceipt.bind(wal,binding,true);
 long start=System.nanoTime(),seq=0,placements=0;var crc=new CRC32C();var group=new ArrayList<PlacementRecord>();
 try(var j=PlacementJournal.openNewWorldImmutableBound(wal,binding);var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(orig)))){
 for(int first;(first=in.read())!=-1;){must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"magic");int len=in.readInt();must(len>=10&&len<=64*1024*1024,"length");byte[] b=in.readNBytes(len);crc.reset();crc.update(b);must(b.length==len&&(int)crc.getValue()==in.readInt()&&ByteBuffer.wrap(b,2,8).getLong()==++seq,"CRC sequence");var e=PlacementJournal.decode(b);
  if(e instanceof JournalEvent.PlacementCommitted c){
    if(!group.isEmpty()&&(!group.getFirst().key().anchor().equals(c.record().key().anchor())||group.size()==32))flush(j,group);
    group.add(c.record());placements++;
  }else{
    flush(j,group);
    switch(e){case JournalEvent.AnchorStarted a->j.appendAnchorStarted(a.worldKey(),a.anchor());
      case JournalEvent.AnchorCompleted a->j.appendAnchorCompleted(a.worldKey(),a.anchor());
      case JournalEvent.ChunkApplied a->j.appendChunkApplied(a.worldKey(),a.target(),a.digest());
      default->throw new IOException("unknown event");}
  }
 }
 flush(j,group);must(j.lastSequence()==seq,"sequence");
 System.out.printf("ACTUAL_LIVE_REPLAY seconds=%.3f placements=%d frames=%d%n",(System.nanoTime()-start)/1e9,placements,seq);
 }
 must(sha(wal).equals(sha(orig)),"authority differed in reconstruction");
 System.out.println("ACTUAL_LIVE_WAL_EXACT "+sha(wal));
 }
}
