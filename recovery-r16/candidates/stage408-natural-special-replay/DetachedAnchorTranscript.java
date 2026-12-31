package org.powernukkitx.terra.crosschunk.journal;
import java.nio.*;import java.security.*;import java.util.*;
/** Fixture transcript only. Normalizes journal sequence, not any placement fields. */
public final class DetachedAnchorTranscript {
 public static List<PlacementRecord> records(PlacementJournal journal,String world,ChunkPos anchor)throws Exception{
  if(journal.stats().placementCount()>100000)throw new IllegalStateException("bounded transcript fixture");
  var records=new ArrayList<PlacementRecord>();
  for(var e:journal.events())if(e instanceof JournalEvent.PlacementCommitted p&&p.record().key().anchor().equals(anchor)&&p.record().key().worldKey().equals(world))records.add(p.record());
  records.sort(Comparator.comparingLong((PlacementRecord p)->p.key().placementOrdinal()).thenComparing(p->p.key().stableId()));
  return List.copyOf(records);
 }
 private static void i(MessageDigest d,int n){d.update(ByteBuffer.allocate(4).putInt(n).array());}
 private static void state(MessageDigest d,byte[] bytes){i(d,bytes.length);d.update(bytes);}
 public static String local(List<org.powernukkitx.block.Block> blocks)throws Exception{
  blocks.sort(Comparator.comparingInt(org.powernukkitx.block.Block::getFloorX).thenComparingInt(org.powernukkitx.block.Block::getFloorY).thenComparingInt(org.powernukkitx.block.Block::getFloorZ).thenComparingInt(b->b.layer));
  var d=MessageDigest.getInstance("SHA-256");i(d,blocks.size());
  for(var b:blocks){i(d,b.getFloorX());i(d,b.getFloorY());i(d,b.getFloorZ());i(d,b.layer);state(d,org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec.encode(b.getBlockState()));}
  return HexFormat.of().formatHex(d.digest());
 }
 public static String raw(org.powernukkitx.level.format.IChunk c)throws Exception{
  var d=MessageDigest.getInstance("SHA-256");int lo=c.getDimensionData().getMinHeight(),hi=c.getDimensionData().getMaxHeight();
  var cache=new IdentityHashMap<org.powernukkitx.block.BlockState,byte[]>();
  for(int x=0;x<16;x++)for(int z=0;z<16;z++){
   i(d,c.getHeightMap(x,z));i(d,c.getRenderHeightMap(x,z));
   for(int y=lo;y<=hi;y++){i(d,c.getBiomeId(x,y,z));for(int layer=0;layer<2;layer++){
    var b=c.getBlockState(x,y,z,layer);byte[] data=cache.get(b);if(data==null){data=org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec.encode(b);cache.put(b,data);}state(d,data);
   }}
  }
  // Exact existing native block entity payloads (no mutation or save call).
  var tiles=new ArrayList<>(c.getBlockEntities().values());
  tiles.sort(Comparator.comparingInt(org.powernukkitx.blockentity.BlockEntity::getFloorX).thenComparingInt(org.powernukkitx.blockentity.BlockEntity::getFloorY).thenComparingInt(org.powernukkitx.blockentity.BlockEntity::getFloorZ));
  i(d,tiles.size());for(var tile:tiles){i(d,tile.getFloorX());i(d,tile.getFloorY());i(d,tile.getFloorZ());state(d,org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec.encode(tile.getNbt()));}
  if(!c.getEntities().isEmpty())throw new IllegalStateException("native mobile actor requires separate exact proof");
  return HexFormat.of().formatHex(d.digest());
 }
 public static String of(PlacementJournal journal,String world,ChunkPos anchor,boolean completed)throws Exception{
  if(journal.stats().placementCount()>100000)throw new IllegalStateException("bounded transcript fixture");
  if(!journal.isAnchorStarted(world,anchor)||journal.isAnchorCompleted(world,anchor)!=completed)throw new IllegalStateException("anchor marker mismatch");
  var records=records(journal,world,anchor);
  var d=MessageDigest.getInstance("SHA-256");long writes=0,local=0,tiles=0,physics=0,entities=0;var targets=new HashSet<ChunkPos>();long previous=-1;
  for(var r:records){
   if(r.key().placementOrdinal()<=previous)throw new IllegalStateException("duplicate/out-of-order anchor ordinal");previous=r.key().placementOrdinal();
   byte[] payload=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,r));d.update(ByteBuffer.allocate(4).putInt(payload.length).array());d.update(payload);
   writes+=r.writes().size();for(var w:r.writes())if(w.chunk().equals(anchor))local++;
   for(var be:r.blockEntities())org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec.fromIntent(be); // exact NBT hash/coordinates
   tiles+=r.blockEntities().size();physics+=r.physics().size();entities+=r.entitySpawns().size();targets.addAll(r.targetChunks());
  }
  return "digest="+HexFormat.of().formatHex(d.digest())+" roots="+records.size()+" writes="+writes+" local="+local+" tiles="+tiles+" physics="+physics+" entities="+entities+" targets="+targets.size()+" completed="+completed;
 }
}
