package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;import java.io.*;import java.nio.*;import java.nio.file.*;import java.util.zip.CRC32C;
public class AtomicCapacityWitness {
 static void check(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
 static byte[] frame(long seq,String world)throws Exception{
  byte[] payload=PlacementJournal.encodeCurrentEvent(new JournalEvent.AnchorStarted(seq,world,new ChunkPos(-7,9)));
  CRC32C crc=new CRC32C();crc.update(payload);
  return ByteBuffer.allocate(payload.length+12).putInt(0x50584A31).putInt(payload.length).put(payload).putInt((int)crc.getValue()).array();
 }
 public static void main(String[] args)throws Exception{
  Path dir=Path.of(args[0]);String world="capacity-boundary";String receipt="a".repeat(64);IncrementalEpoch.initialize(dir,world,receipt);
  byte[] first=frame(1,world);byte[] prior;Path active;
  try(var s=new IncrementalEpoch.Session(dir,world,receipt)){
   s.append(first);active=s.activePath();prior=Files.readAllBytes(dir.resolve("CURRENT"));
   // Deliberately return individually valid root sizes but combined 320MiB+1.
   // The actual pointer writer must reject even if a future projector forgot its guard.
   boolean rejected=false;try{s.rollover(IncrementalEpoch.NONE,(p,seg,root)->new IncrementalEpoch.Projection("b".repeat(64),1,320L*1024*1024,"c".repeat(64),1,1));}
   catch(IOException e){check(e.getMessage().contains("Mounted base quota"),"wrong rejection "+e);rejected=true;}
   check(rejected,"oversize pointer accepted");check(Arrays.equals(prior,Files.readAllBytes(dir.resolve("CURRENT"))),"CURRENT changed");check(Arrays.equals(first,Files.readAllBytes(active)),"active raw changed");
  }
  try(var reopened=new IncrementalEpoch.Session(dir,world,receipt)){
   check(reopened.epoch()==0&&reopened.last()==1&&reopened.activePath().equals(active),"cold prior authority changed");
   reopened.rollover(IncrementalEpoch.NONE);
  }
  try(var reopened=new IncrementalEpoch.Session(dir,world,receipt)){
   check(reopened.epoch()==1&&reopened.last()==1&&Files.size(reopened.activePath())==0,"exact valid retry failed");
   var seg=reopened.segmentFor(1);check(Arrays.equals(first,reopened.readVerifiedFrame(seg,1,0,first.length)),"sealed exact native raw after retry");
  }
  System.out.println("ATOMIC_CAPACITY_BOUNDARY_PASS priorCurrentUnchanged=true activeRawUnchanged=true coldPriorReopened=true validRetry=true sealedNativeRawExact=true");
 }
}
