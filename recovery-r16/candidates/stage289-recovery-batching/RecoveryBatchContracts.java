package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.nio.*;import java.security.*;import java.util.*;
public final class RecoveryBatchContracts{
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String id(int i)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(ByteBuffer.allocate(4).putInt(i).array()));}
 static byte[] value(int i){return ByteBuffer.allocate(32).putInt(i).array();}
 public static void main(String[] args)throws Exception{
 Path root=Files.createDirectory(Path.of(args[0])).toAbsolutePath();JournalCommittedDiskUsage.registerRoot(root);
 Path idx=Files.createDirectory(root.resolve("idx"));try(var store=JournalShardedIndex.createUnpublished(idx);var b=new RecoveryPlacementBatch(store)){
  for(int i=0;i<65538;i++){String key=id(i);must(b.get(key)==null,"unexpected existing");b.put(key,value(i));must(Arrays.equals(b.get(key),value(i)),"pending");}
  for(int i:new int[]{0,1,12345,65535,65536,65537})must(Arrays.equals(b.get(id(i)),value(i)),"cross-flush "+i);
  String known=id(0),fake=known.substring(0,18)+"0".repeat(46);
  must(!known.equals(fake)&&b.get(fake)==null,"bloom false-positive must consult exact index");
  b.flush();must(store.entryCount("placements")==65538,"count");
  for(int i=0;i<65538;i+=337)must(Arrays.equals(b.get(id(i)),value(i)),"post-flush "+i);
 }
 Path live=Files.createDirectory(root.resolve("live"));try(var store=new JournalShardedIndex(live)){
  try(var b=new RecoveryPlacementBatch(store)){throw new AssertionError("live index accepted");}
  catch(java.io.IOException expected){}
 }
 System.out.println("RECOVERY_BATCH_CONTRACT_PASS 65538 distinct keys; cross-flush and forced bloom-positive absent; ordinary index refused");
 }
}
