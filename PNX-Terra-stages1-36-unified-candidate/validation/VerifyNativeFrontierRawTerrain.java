package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import io.netty.buffer.Unpooled;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.block.*;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.terra.crosschunk.physics.*;

/** Independent native raw full-terrain comparator on a NEW copy of stopped fixture.
 * Old V4 is a historical negative; new envelope requires every physical chunk.
 * Mutation control changes exactly one physical frontier block without touching
 * any receipt or WAL, only in the new output copy. */
public final class VerifyNativeFrontierRawTerrain {
 static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
 public static void main(String[] args)throws Exception{
  if(args.length!=5||!Set.of("historical-v4","envelope","mutate-frontier").contains(args[0]))throw new IllegalArgumentException("historical-v4|envelope|mutate-frontier stopped-db new-copy independent-terrain-tsv receipt-tsv");
  boolean old=args[0].equals("historical-v4"),mutate=args[0].equals("mutate-frontier");
  var src=Path.of(args[1]).toRealPath();var out=Path.of(args[2]).toAbsolutePath().normalize();
  must(!out.startsWith(src)&&!Files.exists(out),"require new stopped DB copy outside source");
  Files.createDirectory(out);try(var stream=Files.list(src)){for(var p:stream.toList()){must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"unexpected DB entry");Files.copy(p,out.resolve(p.getFileName()));}}
  var rows=Files.readAllLines(Path.of(args[3]));var encoded=Files.readAllLines(Path.of(args[4])).getFirst();
  var receipt=old?InitialPhysicsGroupReceipt.decode(encoded):InitialPhysicsNativeFrontierReceipt.decode(encoded).owners();
  var effects=Set.copyOf(receipt.owners());must(effects.size()==4&&rows.size()==12,"exact marked fixture coordinates");
  Registries.BLOCK.init();int owners=0,boundary=0;boolean changed=false;
  try(DB db=new Iq80DBFactory().open(out.toFile(),new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW));var snap=db.getSnapshot()){
   var r=new ReadOptions().verifyChecksums(true).snapshot(snap);var seen=new HashSet<ChunkPos>();
   for(var row:rows){var t=row.split("\t");must(t.length==3,"terrain TSV");int cx=Integer.parseInt(t[0]),cz=Integer.parseInt(t[1]);var p=new ChunkPos(cx,cz);must(seen.add(p),"duplicate coordinates");boolean owner=effects.contains(p);
    byte[] version=db.get(LevelDBKeyUtil.VERSION.getKey(cx,cz),r),fin=db.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(cx,cz),r); int sections=0;
    var h=MessageDigest.getInstance("SHA-256");h.update("pnxterra-group-native-terrain-v1\0".getBytes(StandardCharsets.US_ASCII));var memo=new IdentityHashMap<BlockState,byte[]>();var ints=ByteBuffer.allocate(20);
    for(int sy=-4;sy<=19;sy++){
     var key=LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(cx,cz,sy);byte[] data=db.get(key,r);if(data!=null)sections++;ChunkSection s=data==null?null:VerifySmokePersistence.decodePhysicalSection(data,sy);
     for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int l=0;l<2;l++){var state=s==null?BlockAir.STATE:s.getBlockState(x,ly,z,l);var c=memo.get(state);if(c==null){c=PnxBlockStateCodec.encode(state);memo.put(state,c);}ints.clear();ints.putInt(cx*16+x).putInt(sy*16+ly).putInt(cz*16+z).putInt(l).putInt(c.length);h.update(ints.array());h.update(c);}
     if(mutate&&!owner&&!changed&&data!=null){
      var metaKey=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(cx,cz);var meta=db.get(metaKey,r);must(meta!=null,"missing frontier receipt");
      var previous=s.getBlockState(0,0,0,0);String id=previous.getIdentifier().equals("minecraft:stone")?"minecraft:tuff":"minecraft:stone";
      var replacement=Registries.BLOCK.getBlockProperties(id).getDefaultState();s.setBlockState(0,0,0,replacement,0);
      var buf=Unpooled.buffer();
      try{
       int layers=Byte.toUnsignedInt(data[1]);buf.writeByte(9);buf.writeByte(layers);buf.writeByte(sy);
       for(int l=0;l<layers;l++)s.blockLayer()[l].writeToStoragePersistent(buf,BlockState::getBlockStateTag);
       byte[] after=new byte[buf.readableBytes()];buf.readBytes(after);
       var beforeSection=VerifySmokePersistence.decodePhysicalSection(data,sy);var afterSection=VerifySmokePersistence.decodePhysicalSection(after,sy);int delta=0;
       for(int x=0;x<16;x++)for(int y=0;y<16;y++)for(int z=0;z<16;z++)for(int l=0;l<2;l++)if(!beforeSection.getBlockState(x,y,z,l).equals(afterSection.getBlockState(x,y,z,l)))delta++;
       must(delta==1&&afterSection.getBlockState(0,0,0,0).equals(replacement),"not exactly one changed frontier state");
       db.put(key,after,new WriteOptions().sync(true));must(Arrays.equals(meta,db.get(metaKey)),"frontier receipt changed");
       System.out.println("MUTATED_FRONTIER_CELL "+cx*16+","+sy*16+","+cz*16+" "+previous.getIdentifier()+" -> "+id+" same receipt");
       changed=true;
      }finally{buf.release();}
     }
    }
    String raw=HexFormat.of().formatHex(h.digest());boolean exact=raw.equals(t[2])&&version!=null&&fin!=null&&fin.length==4&&ByteBuffer.wrap(fin).order(ByteOrder.LITTLE_ENDIAN).getInt()==2;
    if(exact){if(owner)owners++;else boundary++;}
    System.out.printf("%d,%d %s version=%s final=%s sections=%d exact=%s%n",cx,cz,owner?"owner":"frontier",version==null?"absent":HexFormat.of().formatHex(version),fin==null?"absent":HexFormat.of().formatHex(fin),sections,exact);
   }
   must(seen.containsAll(effects),"missing effects");
  }
  System.out.printf("RAW_NATIVE_ENVELOPE_PHYSICAL owners=%d/4 frontier=%d/8%n",owners,boundary);
  must(owners==4&&boundary==(old?0:8)&&(!mutate||changed),"raw native frontier physical proof mismatch");
 }
}
