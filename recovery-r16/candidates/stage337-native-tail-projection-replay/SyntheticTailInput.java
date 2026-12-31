package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;
public final class SyntheticTailInput {
 static byte[] frame(JournalEvent event)throws IOException{
  byte[] p=PlacementJournal.encodeCurrentEvent(event);var crc=new CRC32C();crc.update(p);
  return ByteBuffer.allocate(p.length+12).putInt(0x50584a31).putInt(p.length).put(p).putInt((int)crc.getValue()).array();
 }
 public static void main(String[]args)throws IOException{
  String world="test|20261231|dimension=0";long sequence=0;
  var byTarget=new TreeMap<ChunkPos,List<PlacementRecord>>();PlacementRecord first=null;
  try(var out=Files.newOutputStream(Path.of(args[0]),StandardOpenOption.CREATE_NEW)){
   for(int i=0;i<2500;i++){
    int x=(i%32-16)*16,z=((i/32)%8-4)*16;ChunkPos anchor=ChunkPos.fromBlock(x,z);
    var key=new PlacementKey(world,20261231L,anchor,"feature","structure",x,66,z,0,i);
    byte[] state=new byte[512];new SplittableRandom(i).nextBytes(state);
    var p=new PlacementRecord(key,List.of(new BlockWrite(x,66,z,0,state)));
    if(first==null)first=p;
    if(!byTarget.containsKey(anchor))out.write(frame(new JournalEvent.AnchorStarted(++sequence,world,anchor)));
    out.write(frame(new JournalEvent.PlacementCommitted(++sequence,p)));
    byTarget.computeIfAbsent(anchor,k->new ArrayList<>()).add(p);
   }
   out.write(frame(new JournalEvent.PlacementCommitted(++sequence,first)));
   for(var e:byTarget.entrySet()){
    out.write(frame(new JournalEvent.AnchorCompleted(++sequence,world,e.getKey())));
    out.write(frame(new JournalEvent.ChunkApplied(++sequence,world,e.getKey(),PlacementDigest.compute(e.getValue(),e.getKey()))));
   }
  }
  System.out.println("SYNTHETIC_NATIVE_WAL frames="+sequence+" bytes="+Files.size(Path.of(args[0])));
 }
}
