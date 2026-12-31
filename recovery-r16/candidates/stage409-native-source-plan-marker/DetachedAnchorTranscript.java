package org.powernukkitx.terra.crosschunk.journal;
import java.nio.*;import java.security.*;import java.util.*;
/** Fixture transcript only. Normalizes journal sequence, not any placement fields. */
public final class DetachedAnchorTranscript {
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
  // This arm presently admits no native existing actors: later special-site test must compare complete NBT.
  if(!c.getBlockEntities().isEmpty()||!c.getEntities().isEmpty())throw new IllegalStateException("special actor site needs separate NBT proof");
  return HexFormat.of().formatHex(d.digest());
 }
}
