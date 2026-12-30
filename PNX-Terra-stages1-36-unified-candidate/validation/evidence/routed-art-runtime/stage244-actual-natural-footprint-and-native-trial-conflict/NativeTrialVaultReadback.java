package org.powernukkitx.level.format.leveldb;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.math.BlockVector3;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.cloudburstmc.nbt.*;
import java.nio.file.*;import java.io.*;import java.util.*;
public final class NativeTrialVaultReadback {
 public static void main(String[] args)throws Exception{
  Path src=Path.of(args[0]),copy=Files.createDirectory(Path.of(args[1]));
  try(var f=Files.list(src)){for(var p:f.toList()){if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS))throw new IOException("unexpected DB member");Files.copy(p,copy.resolve(p.getFileName()));}}
  try(var db=new Iq80DBFactory().open(copy.toFile(),new Options().createIfMissing(false).compressionType(CompressionType.ZLIB_RAW).paranoidChecks(true))){
   var rd=new ReadOptions().verifyChecksums(true);
   int cx=-30,cz=223,x=-472,y=-28,z=3571;
   byte[] a=db.get(LevelDBKeyUtil.AABB_VOLUMES.getKey(cx,cz),rd);
   if(a==null){System.out.println("NO_STORED_AABB_FOR_UNACKED_CHUNK");}else{
    var vols=LevelDBAabbVolumesCodec.decode(a);
    System.out.println("NATIVE_AABB_TYPES "+vols.getStructureTypes());
    for(var m:vols.findDynamicSpawnAreas(new BlockVector3(x,y,z)))System.out.println("COLLISION_NATIVE_AABB "+m);
   }
   byte[] tiles=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(cx,cz),rd);
   if(tiles==null){System.out.println("NO_STORED_TILE_FOR_UNACKED_CHUNK");}else{
    try(var b=new ByteArrayInputStream(tiles);var in=NbtUtils.createReaderLE(b)){while(b.available()>0){
     var t=(NbtMap)in.readTag();if(t.getInt("x")==x&&t.getInt("y")==y&&t.getInt("z")==z)System.out.println("COLLISION_NATIVE_TILE "+t);
    }}
   }
  }
 }
}
