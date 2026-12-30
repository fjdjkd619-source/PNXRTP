package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;import java.util.*;
public final class ThinPlacementIndexContracts {
 static final String WORLD="world|42|dimension=0";static final ChunkPos TARGET=new ChunkPos(0,0);
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String hash(String s)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(java.nio.charset.StandardCharsets.UTF_8)));}
 static PlacementRecord r(long n,int v){return new PlacementRecord(new PlacementKey(WORLD,42,TARGET,"test","thin",0,70,0,0,n),List.of(new BlockWrite(0,70+(int)n,0,0,new byte[]{(byte)v})));}
 static JournalShardedIndex index(PlacementJournal j)throws Exception{var f=PlacementJournal.class.getDeclaredField("placementStore");f.setAccessible(true);return (JournalShardedIndex)f.get(j);}
 static byte[] row(PlacementJournal j,PlacementRecord r)throws Exception{return index(j).get("placements",r.key().stableId());}
 interface Checked{void run()throws Exception;}
 static void refuse(Checked c)throws Exception{try{c.run();throw new AssertionError("unexpected acceptance");}catch(IOException|IllegalStateException expected){}}
 static void corrupt(PlacementJournal j,PlacementRecord r)throws Exception{byte[] v=row(j,r);must(v.length==32,"actual thin row");v[0]^=1;index(j).put("placements",r.key().stableId(),v);}
 public static void main(String[] args)throws Exception{
  Path root=Files.createDirectory(Path.of(args[0])).toAbsolutePath();var id=new GenerationPolicyReceipt.Identity(hash(WORLD),hash("pack"),hash("addons"),hash("config"),hash("engine"));
  Path wal=root.resolve(id.worldKeySha256()+".pnxterra.wal");GenerationPolicyReceipt.bind(wal,id,true);
  byte[] before;
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
   must(j.appendAnchorStarted(WORLD,TARGET)==1,"start");var list=List.of(r(0,1),r(1,2),r(0,1));
   must(j.appendPlacementGroupForTest(list).equals(List.of(2L,3L,2L)),"group offset and idempotence");
   for(var r:List.of(r(0,1),r(1,2)))must(row(j,r).length==32,"thin group row");
   must(j.appendPlacement(r(2,3))==4&&row(j,r(2,3)).length==32,"thin single row");
   j.appendAnchorCompleted(WORLD,TARGET);String digest=j.placementDigestFor(TARGET);j.appendChunkApplied(WORLD,TARGET,digest);
   before=Files.readAllBytes(wal);corrupt(j,r(1,2));refuse(()->j.placementDigestFor(TARGET));must(Arrays.equals(before,Files.readAllBytes(wal)),"bad derived pointer changed authority");
  }
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
   must(j.placementsFor(TARGET).size()==3&&j.isChunkApplied(WORLD,TARGET,j.placementDigestFor(TARGET)),"rebuild exact after forged location");
   j.compact();must(Files.size(wal)==0,"ordered checkpoint rotated");
   j.appendPlacement(r(3,4));j.appendChunkApplied(WORLD,TARGET,j.placementDigestFor(TARGET)); // changed ACK forces external remap
   corrupt(j,r(1,2));refuse(j::compact);refuse(()->j.appendPlacement(r(4,5)));
   // Compaction had published canonical authority before the chosen derived remap failure.
  }
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
   must(j.placementsFor(TARGET).size()==4&&j.isChunkApplied(WORLD,TARGET,j.placementDigestFor(TARGET)),"recover all exact from authoritative checkpoint after failed remap");
   for(int i=0;i<4;i++)must(row(j,r(i,i+1)).length==32,"rebuilt exact thin rows");
  }
  Path legacy=root.resolve("legacy.wal");
  try(var j=new PlacementJournal(legacy)){j.appendPlacement(r(0,1));var v=row(j,r(0,1));must(v[0]==4&&v.length>32,"legacy raw format unchanged");}
  System.out.println("THIN_PLACEMENT_INDEX_CONTRACTS_PASS real single/group planning, legacy raw, corrupt location refusal, cold exact, fallback remap failure poison and exact rebuild");
 }
}
