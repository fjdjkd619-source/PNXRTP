package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.io.*;import java.security.*;import java.util.HexFormat;import org.iq80.leveldb.*;import org.iq80.leveldb.impl.Iq80DBFactory;import org.powernukkitx.level.util.LevelDBKeyUtil;import org.powernukkitx.registry.Registries;import org.cloudburstmc.nbt.*;import org.powernukkitx.block.BlockAir;
public final class NativeAncientChestReadback {
 public static void main(String[] args)throws Exception{
  Registries.BLOCK.init();var src=Path.of(args[0]);var dst=Files.createTempDirectory("native-ancient-chest-");
  try{
   try(var files=Files.list(src)){for(var f:files.toList())Files.copy(f,dst.resolve(f.getFileName()));}
   try(var db=new Iq80DBFactory().open(dst.toFile(),new Options().createIfMissing(false).compressionType(CompressionType.ZLIB_RAW).paranoidChecks(true))){
    int cx=-46,cz=-65,x=-723,y=-49,z=-1028,sy=y>>4;var rd=new ReadOptions().verifyChecksums(true);
    byte[] raw=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(cx,cz,sy),rd);var section=raw==null?null:VerifySmokePersistence.decodePhysicalSection(raw,sy);var b=section==null?BlockAir.STATE:section.getBlockState(x&15,y&15,z&15,0);
    byte[] tiles=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(cx,cz),rd);int count=0,items=-1;boolean chest=false;String digest="-";
    if(tiles!=null)try(var bytes=new ByteArrayInputStream(tiles);var in=NbtUtils.createReaderLE(bytes)){
     while(bytes.available()>0){var n=(NbtMap)in.readTag();count++;if(n.getInt("x")==x&&n.getInt("y")==y&&n.getInt("z")==z&&n.getString("id").equals("Chest")){
      chest=true;var it=n.getList("Items",NbtType.COMPOUND);items=it.size();var buf=new ByteArrayOutputStream();try(var writer=NbtUtils.createWriterLE(buf)){writer.writeTag(n);}digest=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(buf.toByteArray()));
     }}
    }
    System.out.printf("NATIVE_ANCIENT_CHEST_CELL block=%s actorsInChunk=%d chestActor=%s lootItems=%d actorSHA=%s%n",b.getIdentifier(),count,chest,items,digest);
   }
  }finally{try(var files=Files.walk(dst)){for(var f:files.sorted(java.util.Comparator.reverseOrder()).toList())Files.delete(f);}}
 }
}
