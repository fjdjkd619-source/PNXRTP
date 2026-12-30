package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.channels.*;import java.nio.file.*;import java.util.*;import java.util.zip.CRC32C;
import static org.powernukkitx.terra.crosschunk.journal.PlacementValueCodecContracts.*;
public final class CompressedDerivedIndexContracts {
 public static void main(String[] args)throws Exception{
  Path root=Files.createDirectory(Path.of(args[0])).toAbsolutePath(),idx=Files.createDirectory(root.resolve("indexes")),wal=root.resolve("world.wal");
  JournalCommittedDiskUsage.resetForTest();JournalCommittedDiskUsage.registerRoot(root);JournalCommittedDiskUsage.reconcileRoot();
  byte[] raw=record(2048,0,false),other=record(1024,27,true);String key="native-placement";
  try(var ch=FileChannel.open(wal,StandardOpenOption.CREATE_NEW,StandardOpenOption.READ,StandardOpenOption.WRITE);var authority=ch.lock()){
   var staging=JournalShardedIndex.createUnpublishedCompressedPlacements(idx,authority);
   try{
    staging.preflightBatch(List.of(new JournalShardedIndex.Mutation("placements",key,raw,false),new JournalShardedIndex.Mutation("anchors","ordinary",new byte[]{7},false)));
    staging.put("placements",key,raw);staging.put("anchors","ordinary",new byte[]{7});must(Arrays.equals(raw,staging.get("placements",key)),"unpublished logical value");
    try(var live=staging.publishRecoveredWalLive(JournalShardedIndex.RecoveryBarrierObserver.NONE,authority)){
     must(Arrays.equals(raw,live.get("placements",key))&&Arrays.equals(new byte[]{7},live.get("anchors","ordinary")),"ready scope");
     must(!live.putIfAbsent("placements",key,other),"duplicate should retain value");must(Arrays.equals(raw,live.get("placements",key)),"duplicate changed value");
     long[] count={0};live.forEach("placements",(k,v)->{must(k.equals(key)&&Arrays.equals(v,raw),"logical scan");count[0]++;});must(count[0]==1,"logical count");
     Path shard=live.shardPathForTest("placements",key);byte[] encoded=Files.readAllBytes(shard);ByteBuffer b=ByteBuffer.wrap(encoded);b.position(16);int keylen=b.getInt(),vlen=b.getInt(),start=24+keylen;must(vlen<raw.length&&encoded[start]==0x58,"storage actually compressed");
     // Outer shard CRC corrected, inner logical CRC deliberately wrong: get must fail closed.
     encoded[start+8]^=1;CRC32C crc=new CRC32C();crc.update(encoded,0,encoded.length-4);ByteBuffer.wrap(encoded,encoded.length-4,4).putInt((int)crc.getValue());Files.write(shard,encoded);
     refuse(()->live.get("placements",key));must(Arrays.equals(new byte[]{7},live.get("anchors","ordinary")),"foreign family read changed");
    }
   }finally{staging.close();}
  }
  System.out.println("COMPRESSED_DERIVED_INDEX_PASS scope, preflight, exact read and scan, duplicate, inner corruption independent of outer CRC");
 }
}
