package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public final class LiveSeenContracts{
 static final String WORLD="world|42|dimension=0";static final ChunkPos TARGET=new ChunkPos(0,0);
 static String hash(String s)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(java.nio.charset.StandardCharsets.UTF_8)));}
 static PlacementRecord r(long n,int v){return new PlacementRecord(new PlacementKey(WORLD,42,TARGET,"live","seen",0,70,0,0,n),List.of(new BlockWrite(0,70+(int)n,0,0,new byte[]{(byte)v})));}
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static void refuse(RunnableIO a)throws Exception{try{a.run();throw new AssertionError("unexpected accepted");}catch(IOException expected){}}
 interface RunnableIO{void run()throws Exception;}
 public static void main(String[] args)throws Exception{
 Path root=Files.createDirectory(Path.of(args[0])).toAbsolutePath();var id=new GenerationPolicyReceipt.Identity(hash(WORLD),hash("pack"),hash("addons"),hash("config"),hash("engine"));
 Path wal=root.resolve(id.worldKeySha256()+".pnxterra.wal");GenerationPolicyReceipt.bind(wal,id,true);
 try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
  must(j.appendPlacement(r(0,1))==1,"first");must(j.appendPlacement(r(0,1))==1,"duplicate");refuse(()->j.appendPlacement(r(0,2)));
  must(j.appendPlacementGroupForTest(List.of(r(1,2),r(2,3),r(1,2))).equals(List.of(2L,3L,2L)),"group");
  var f=PlacementJournal.class.getDeclaredField("placementStore");f.setAccessible(true);var index=(JournalShardedIndex)f.get(j);
  var forged=r(3,4);index.put("placements",forged.key().stableId(),new byte[32]);
  byte[] before=Files.readAllBytes(wal);refuse(()->j.appendPlacement(forged));must(Arrays.equals(before,Files.readAllBytes(wal)),"negative skipped exact preflight!");
 }
 try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
  must(j.appendPlacement(r(0,1))==1,"cold filter missing existing key");refuse(()->j.appendPlacement(r(1,9)));
  must(j.appendPlacement(r(3,4))==4,"forged derived state removed");j.compact();
  must(j.appendPlacement(r(2,3))==3,"compact duplicate");must(j.placementsFor(TARGET).size()==4,"exact target");
 }
 System.out.println("LIVE_SEEN_FILTER_CONTRACT_PASS single/group duplicate, conflicting payload, forged negative before WAL, cold and compaction");
 }
}
