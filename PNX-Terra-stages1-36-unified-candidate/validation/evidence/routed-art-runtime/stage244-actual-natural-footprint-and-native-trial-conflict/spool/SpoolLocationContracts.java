package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.channels.*;import java.nio.file.*;import java.util.*;
public final class SpoolLocationContracts {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 interface Checked{void run()throws Exception;}
 static void refuse(Checked c)throws Exception{try{c.run();throw new AssertionError("unexpected acceptance");}catch(IOException expected){}}
 static PlacementRecord record(long ordinal,int val){String w="world|42|dimension=0";return new PlacementRecord(new PlacementKey(w,42,new ChunkPos(0,0),"test","spool",0,70,0,0,ordinal),List.of(new BlockWrite(0,70+(int)ordinal,0,0,new byte[]{(byte)val})));}
 static byte[] encode(long s,int v)throws Exception{return PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(s,record(s,v)));}
 public static void main(String[] args)throws Exception{
  var dir=Files.createDirectory(Path.of(args[0])).toAbsolutePath();Path file=dir.resolve("a.spool");
  JournalCommittedDiskUsage.resetForTest();JournalCommittedDiskUsage.registerRoot(dir);JournalCommittedDiskUsage.reconcileRoot();
  try(var a=new JournalEventSpool(file);var b=new JournalEventSpool(dir.resolve("b.spool"))){
   byte[] f1=encode(1,1),f2=encode(2,2);
   var p1=a.planCurrentPlacement(f1,0);var p2=a.planCurrentPlacement(f2,8L+f1.length-1);
   must(p1.equals(a.appendIndexedCurrentPlacement(f1))&&p2.equals(a.appendIndexedCurrentPlacement(f2)),"exact planned sequential offsets");
   must(Arrays.equals(a.readIndexedCurrentPlacement(p1),f1)&&Arrays.equals(a.readIndexedCurrentPlacement(p2),f2),"exact v4 raw bytes");
   must(p1.equals(JournalEventSpool.PlacementLocation.decode(p1.encode()))&&p1.encode().length==32,"32-byte pointer");
   must(((JournalEvent.PlacementCommitted)PlacementJournal.decode(a.readIndexedCurrentPlacement(p2))).record().equals(record(2,2)),"exact decoded record");
   b.appendIndexedCurrentPlacement(f1);refuse(()->b.readIndexedCurrentPlacement(p1)); // same offset + bytes, different epoch
   refuse(()->a.readIndexedCurrentPlacement(new JournalEventSpool.PlacementLocation(p1.generation(),p1.offset()+1,p1.payloadLength(),p1.crc(),p1.sequence())));
   refuse(()->a.readIndexedCurrentPlacement(new JournalEventSpool.PlacementLocation(p1.generation(),p1.offset(),p1.payloadLength(),p1.crc(),2)));
   refuse(()->a.readIndexedCurrentPlacement(new JournalEventSpool.PlacementLocation(p1.generation(),p1.offset(),p1.payloadLength(),p1.crc()^1,p1.sequence())));
   refuse(()->a.readIndexedCurrentPlacement(new JournalEventSpool.PlacementLocation(p1.generation(),p1.offset(),Integer.MAX_VALUE,p1.crc(),p1.sequence())));
   refuse(()->JournalEventSpool.PlacementLocation.decode(new byte[31]));
   try(var f=FileChannel.open(file,StandardOpenOption.WRITE)){f.write(ByteBuffer.wrap(new byte[]{(byte)(f1[5]^1)}),8L);}
   refuse(()->a.readIndexedCurrentPlacement(p1));must(Arrays.equals(a.readIndexedCurrentPlacement(p2),f2),"other record survives corruption refusal");
   try(var f=FileChannel.open(file,StandardOpenOption.WRITE)){f.truncate(Files.size(file)-1);}
   refuse(()->a.readIndexedCurrentPlacement(p2));
  }
  must(Files.notExists(file)&&Files.notExists(dir.resolve("b.spool")),"close must release reader and scratch file");
  System.out.println("SPOOL_LOCATION_CONTRACTS_PASS 32-byte location, exact planned batch offsets, raw roundtrip, cross epoch / length / CRC / sequence / corruption / truncation negative, close cleanup");
 }
}
