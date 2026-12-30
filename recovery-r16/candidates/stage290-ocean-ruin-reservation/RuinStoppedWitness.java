package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.level.format.ChunkFinalizationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.registry.Registries;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.cloudburstmc.nbt.*;
import java.util.*;import java.io.*;import java.nio.*;import java.nio.file.*;import java.security.*;
public final class RuinStoppedWitness {
 static void must(boolean v,String m){if(!v)throw new IllegalStateException(m);}
 static String hash(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static String cell(DB db,ReadOptions rd,int x,int y,int z)throws Exception{
    byte[] data=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x>>4,z>>4,y>>4),rd);
    must(data!=null,"missing native section");
    return VerifySmokePersistence.decodePhysicalSection(data,y>>4).getBlockState(x&15,y&15,z&15,0).getIdentifier();
 }
 public static void main(String[] args)throws Exception{
  Registries.BLOCK.init();Path src=Path.of(args[0]);Path copy=Files.createTempDirectory("ruin-readback-");
  try{
   try(var files=Files.list(src)){for(var f:files.toList()){must(Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS),"unexpected path");Files.copy(f,copy.resolve(f.getFileName()));}}
   try(DB db=new Iq80DBFactory().open(copy.toFile(),new Options().createIfMissing(false).compressionType(CompressionType.ZLIB_RAW).paranoidChecks(true))){
    var rd=new ReadOptions().verifyChecksums(true);
    byte[] state=db.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(8,3),rd);
    must(state!=null&&ByteBuffer.wrap(state).order(ByteOrder.LITTLE_ENDIAN).getInt()==ChunkFinalizationState.DONE.getStorageValue(),"target not DONE");
    must(cell(db,rd,133,60,61).equals("minecraft:chest"),"protected ruin chest missing");
    must(cell(db,rd,132,60,60).equals("minecraft:chest"),"adjacent ruin chest missing");
    byte[] raw=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(8,3),rd);must(raw!=null,"missing actors");
    int count=0;boolean old=false;
    try(var b=new ByteArrayInputStream(raw);var reader=NbtUtils.createReaderLE(b)){
     while(b.available()>0){var a=(NbtMap)reader.readTag();int x=a.getInt("x"),y=a.getInt("y"),z=a.getInt("z");
      
      if((x==133&&y==60&&z==61)||(x==132&&y==60&&z==60)){
        must(a.getString("id").equals("Chest"),"wrong actor");
        int items=a.getList("Items",NbtType.COMPOUND).size();must(items>0,"empty chest");
        ByteArrayOutputStream buf=new ByteArrayOutputStream();try(var wr=NbtUtils.createWriterLE(buf)){wr.writeTag(a);}
        System.out.printf("RUIN_STOPPED_ACTOR %d %d %d items=%d sha256=%s%n",x,y,z,items,hash(buf.toByteArray()));count++;
      }
     }
    }
    must(count==2&&!old,"missing/old actors");
    System.out.println("RUIN_STOPPED_DB_PASS DONE native ruin actors=2");
   }
  }finally{try(var files=Files.walk(copy)){for(var p:files.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
 }
}
