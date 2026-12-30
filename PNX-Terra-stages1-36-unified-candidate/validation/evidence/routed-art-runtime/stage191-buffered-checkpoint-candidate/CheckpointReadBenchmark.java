package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.nio.*;import java.security.*;import java.util.*;
public final class CheckpointReadBenchmark {
 public static void main(String[] args)throws Exception{
  Path p=Path.of(args[0]);long n=Long.parseLong(args[1]);
  for(int run=0;run<3;run++){
   long start=System.nanoTime();long[] count={0};MessageDigest digest=MessageDigest.getInstance("SHA-256");
   long watermark=JournalCheckpoint.readEach(p,e->{byte[] b=PlacementJournal.encodeCurrentEvent(e);digest.update(ByteBuffer.allocate(4).putInt(b.length).array());digest.update(b);count[0]++;});
   if(watermark!=n||count[0]!=n)throw new AssertionError("event mismatch");
   System.out.println("CHECKPOINT_READ events="+n+" seconds="+((System.nanoTime()-start)/1e9)+" logicalSHA="+HexFormat.of().formatHex(digest.digest()));
  }
 }
}
