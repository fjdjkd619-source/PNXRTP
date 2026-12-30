package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.util.*;
import java.nio.*;
import java.nio.file.*;
import java.util.zip.CRC32C;
import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.level.format.ChunkFinalizationState;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
/** Closed one-root synthetic fixture. Open only an exclusive NEW DB copy. Native decoder reads raw
 * tile records directly; it never constructs BlockEntity or permits default tile synthesis. */
public final class VerifyBanditTileStorage {
 public static void must(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
 record Cell(int x,int y,int z){}
 static List<NbtMap> decode(byte[] v)throws IOException{
  if(v==null)return List.of();
  var out=new ArrayList<NbtMap>();var in=new ByteArrayInputStream(v);
  try(var r=NbtUtils.createReaderLE(in)){while(in.available()>0){var n=r.readTag();must(n instanceof NbtMap,"bad raw actor");out.add((NbtMap)n);}}
  return List.copyOf(out);
 }
 static byte[] encode(List<NbtMap> tags)throws IOException{var out=new ByteArrayOutputStream();try(var wr=NbtUtils.createWriterLE(out)){for(var tag:tags)wr.writeTag(tag);}return out.toByteArray();}
 public static void main(String[] args)throws Exception{
  if(args.length!=4||!Set.of("verify","mutate-negative-copy").contains(args[0]))throw new IllegalArgumentException("verify|mutate-negative-copy stopped-bandit.wal stopped-db NEW-copy");
  var world="bounded-bandit-native-flat-fixture";var owner=new ChunkPos(0,-1);
  Path src=Path.of(args[2]).toRealPath(),out=Path.of(args[3]).toAbsolutePath().normalize();
  must(!out.startsWith(src)&&!Files.exists(out,LinkOption.NOFOLLOW_LINKS),"require fresh destination outside original DB");Files.createDirectory(out);
  try(var files=Files.list(src)){for(var f:files.toList()){must(Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS),"unhandled DB entry");Files.copy(f,out.resolve(f.getFileName()));}}
  var acks=new TreeMap<ChunkPos,String>();PlacementRecord rec=null;int seq=0,phase=0;boolean mutate=args[0].startsWith("mutate");
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(Path.of(args[1]))))){
   while(in.available()>0){must(in.readInt()==0x50584a31,"bad magic");int n=in.readInt();must(n>=10&&n<=1_048_576,"fixture frame length");var p=in.readNBytes(n);var crc=new CRC32C();crc.update(p);
    must(n==p.length&&(int)crc.getValue()==in.readInt()&&p[0]==4&&ByteBuffer.wrap(p,2,8).getLong()==++seq,"bad frame");
    switch(PlacementJournal.decode(p)){
     case JournalEvent.AnchorStarted x->{must(phase++==0&&x.worldKey().equals(world)&&x.anchor().equals(owner),"start");}
     case JournalEvent.PlacementCommitted x->{must(phase++==1&&x.record().key().worldKey().equals(world)&&x.record().key().anchor().equals(owner)&&x.record().key().structureId().equals("fantasy_bandit_den"),"placement");rec=x.record();}
     case JournalEvent.AnchorCompleted x->{must(phase++==2&&x.worldKey().equals(world)&&x.anchor().equals(owner),"completion");}
     case JournalEvent.ChunkApplied x->{must(phase==3&&x.worldKey().equals(world)&&acks.putIfAbsent(x.target(),x.digest())==null,"ack order");}
    }
   }
  }
  must(rec!=null&&seq==9&&acks.size()==6&&rec.targetChunks().equals(acks.keySet()),"wrong WAL");
  var expected=new HashMap<Cell,String>();
  for(var i:rec.blockEntities()){if(!i.type().equals("Bed"))continue;var n=PnxBlockEntityNbtCodec.fromIntent(i);
   must(n.containsByte("color")&&n.getByte("color")==14&&expected.put(new Cell(i.x(),i.y(),i.z()),n.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG))==null,"bad authored bed");}
  must(expected.size()==20,"wrong Bed intent count");Registries.BLOCK.init();
  int cells=0,actors=0,actorKeys=0;boolean touched=false;
  try(DB db=new Iq80DBFactory().open(out.toFile(),new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW))){
   for(var e:acks.entrySet()){
    var cp=e.getKey();int x=cp.x(),z=cp.z();var read=new ReadOptions().verifyChecksums(true);
    must(e.getValue().equals(PlacementDigest.compute(List.of(rec),cp)),"ack digest");var f=db.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(x,z),read);
    must(f!=null&&f.length==4&&ByteBuffer.wrap(f).order(ByteOrder.LITTLE_ENDIAN).getInt()==ChunkFinalizationState.DONE.getStorageValue(),"not physically final");
    var sections=new HashMap<Integer,ChunkSection>();
    for(var w:PlacementProjection.resolve(List.of(rec),cp).values()){var b=w.write();int y=b.y()>>4;if(!sections.containsKey(y)){var data=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,y),read);sections.put(y,data==null?null:VerifySmokePersistence.decodePhysicalSection(data,y));}
     var s=sections.get(y);var v=s==null?BlockAir.STATE:s.getBlockState(b.x()&15,b.y()&15,b.z()&15,b.layer());
     must(Arrays.equals(PnxBlockStateCodec.encode(v),b.canonicalState()),"physical block mismatch "+cp);cells++;}
    var key=LevelDBKeyUtil.BLOCK_ENTITIES.getKey(x,z);var raw=db.get(key,read);var maps=new ArrayList<>(decode(raw));
    if(raw!=null)actorKeys++;
    boolean changed=false;for(int idx=0;idx<maps.size();idx++){var m=maps.get(idx);if(!"Bed".equals(m.getString("id")))continue;
     var pos=new Cell(m.getInt("x"),m.getInt("y"),m.getInt("z"));must((pos.x>>4)==x&&(pos.z>>4)==z&&expected.containsKey(pos),"extra or duplicate persisted Bed at "+pos);
     must(m.get("color") instanceof Byte c && c==14,"persisted Bed color differs at "+pos);
     must(expected.remove(pos).equals(m.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG)),"persisted Bed intent hash differs at "+pos);actors++;
     if(mutate&&!touched){maps.set(idx,m.toBuilder().putByte("color",(byte)0).build());changed=touched=true;}
    }
    if(changed)db.put(key,encode(maps),new WriteOptions().sync(true));
   }
  }
  must(cells==3808&&actors==20&&expected.isEmpty()&&(!mutate||touched),"incomplete raw cells/tiles");
  System.out.printf("%s WAL frames=%d acks=%d physicalCells=%d rawBedActors=%d actorKeys=%d typedRed=20 %s%n",mutate?"NEGATIVE COPY CREATED":"RAW BED STORAGE PASS",seq,acks.size(),cells,actors,actorKeys,mutate?"then changed one actor color byte to white in new copy only":"not reconstructed from blocks");
 }
}
