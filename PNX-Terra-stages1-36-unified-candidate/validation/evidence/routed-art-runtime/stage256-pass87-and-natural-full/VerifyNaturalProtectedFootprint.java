package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;
import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.format.ChunkFinalizationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;

/** Stopped test-only readback for the exact native Pass40 witness. No original DB open, no writes. */
public final class VerifyNaturalProtectedFootprint {
 static final int X=-507,Y=71,Z=3647;
 static final String WORLD="world|20261228|dimension=0", ROOT="fantasy_r16_author_silversong_lyric_house", FEATURE="R16_AUTHOR_SILVERSONG_LYRIC_HOUSE";
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String hash(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static String hashFile(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] buf=new byte[65536];for(int n;(n=in.read(buf))!=-1;)md.update(buf,0,n);}return HexFormat.of().formatHex(md.digest());}
 static String identifier(byte[] raw)throws IOException{
  try(var in=new DataInputStream(new ByteArrayInputStream(raw))){must(in.readUnsignedByte()==1,"state version");int n=in.readUnsignedShort();must(n>0&&n<=4096,"state name length");byte[] b=in.readNBytes(n);must(b.length==n,"state name");return new String(b,java.nio.charset.StandardCharsets.UTF_8);}
 }
 static boolean id(String s,String expected){return s.equalsIgnoreCase(expected)||s.toLowerCase(Locale.ROOT).endsWith(":"+expected.toLowerCase(Locale.ROOT));}
 static void checkDb(Path source,PlacementRecord root,Map<ChunkPos,String> ack)throws Exception{
  Path copy=Files.createTempDirectory("pnx-natural-readback-");
  try{
   try(var files=Files.list(source)){for(var f:files.toList()){must(Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS),"unexpected DB path");Files.copy(f,copy.resolve(f.getFileName()));}}
   try(var db=new Iq80DBFactory().open(copy.toFile(),new Options().createIfMissing(false).compressionType(CompressionType.ZLIB_RAW).paranoidChecks(true))){
    ReadOptions rd=new ReadOptions().verifyChecksums(true);
    for(var pos:root.targetChunks()){
     if(!ack.containsKey(pos)){System.out.println("FOOTPRINT_NOT_ACKNOWLEDGED "+pos);continue;}
     byte[] state=db.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(pos.x(),pos.z()),rd);
     must(state!=null&&state.length==4&&ByteBuffer.wrap(state).order(ByteOrder.LITTLE_ENDIAN).getInt()==ChunkFinalizationState.DONE.getStorageValue(),"target not finalized "+pos);
     byte[] extra=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(pos.x(),pos.z()),rd);
     must(extra!=null,"missing target metadata");
     try(var in=NbtUtils.createReader(new ByteArrayInputStream(extra))){var tag=(NbtMap)in.readTag();must(ack.get(pos).equals(tag.getString("pnxterra:projection-v1")),"projection mismatch "+pos);}
    }
    for(var intent:root.blockEntities()){
     var pos=intent.chunk();if(!ack.containsKey(pos)){System.out.println("ACTOR_TARGET_NOT_ACKNOWLEDGED "+intent.x()+","+intent.y()+","+intent.z());continue;}byte[] raw=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(pos.x(),pos.z()),rd);must(raw!=null,"missing entity bytes "+pos);
     var expected=PnxBlockEntityNbtCodec.fromIntent(intent).toNetwork();boolean found=false;
     try(var b=new ByteArrayInputStream(raw);var reader=NbtUtils.createReaderLE(b)){
      while(b.available()>0){var actual=(NbtMap)reader.readTag();if(actual.getInt("x")==intent.x()&&actual.getInt("y")==intent.y()&&actual.getInt("z")==intent.z()){
       must(!found&&actual.getString("id").equals(intent.type()),"duplicate or wrong entity");
       must(actual.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG).equals(expected.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG)),"intent hash mismatch");
       must(Objects.equals(actual.get("Items"),expected.get("Items")),"loot changed before persistence");
       var items=actual.getList("Items",NbtType.COMPOUND);
       System.out.printf("NATURAL_CHEST_STORED x=%d y=%d z=%d type=%s entries=%d intent=%s dbNbtSHA=%s%n",intent.x(),intent.y(),intent.z(),intent.type(),items.size(),actual.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG),hash(raw));
       found=true;
      }}
     }
     must(found,"missing exact actor "+intent.x()+","+intent.y()+","+intent.z());
    }
   }
  }finally{try(var files=Files.walk(copy)){for(var f:files.sorted(Comparator.reverseOrder()).toList())Files.delete(f);}}
 }
 static final class Scan {
    final Set<ChunkPos> started=new HashSet<>(),done=new HashSet<>();
    final Map<ChunkPos,String> ack=new TreeMap<>();
    final Set<String> ids=new HashSet<>();
    PlacementRecord found; int other; long count; int collisionWrites;
    void accept(JournalEvent ev){
      count++;
      switch(ev){
        case JournalEvent.AnchorStarted a -> must(a.worldKey().equals(WORLD)&&started.add(a.anchor()),"duplicate or foreign start");
        case JournalEvent.AnchorCompleted a -> must(a.worldKey().equals(WORLD)&&started.contains(a.anchor())&&done.add(a.anchor()),"duplicate or foreign completion");
        case JournalEvent.ChunkApplied a -> {must(a.worldKey().equals(WORLD)&&ack.putIfAbsent(a.target(),a.digest())==null,"duplicate or foreign ACK");must(done.containsAll(CrossChunkDependencyScheduler.expectedAnchors(a.target(),256,256)),"premature ACK");}
        case JournalEvent.PlacementCommitted event -> {
         var r=event.record();var k=r.key();must(k.worldKey().equals(WORLD)&&ids.add(k.stableId())&&started.contains(k.anchor())&&!done.contains(k.anchor()),"foreign/duplicate/out-of-session");
         r.verifyDependencyReach(256);
         if(r.targetChunks().contains(new ChunkPos(-30,223))){
          for(var w:r.writes())if(w.x()==-472&&w.y()==-28&&w.z()==3571&&w.layer()==0){
           collisionWrites++;
           try{System.out.printf("COLLISION_INTENT id=%s feature=%s root=%s anchor=%s origin=%d,%d,%d state=%s actorsAtCell=%d sequence=%d%n",k.stableId(),k.featureId(),k.structureId(),k.anchor(),k.originX(),k.originY(),k.originZ(),identifier(w.canonicalState()),r.blockEntities().stream().filter(i->i.x()==w.x()&&i.y()==w.y()&&i.z()==w.z()).count(),event.sequence());}
           catch(IOException invalid){throw new IllegalStateException(invalid);}
          }
         }
         if(id(k.structureId(),ROOT)){
          if(k.originX()==X&&k.originY()==Y&&k.originZ()==Z){must(found==null&&id(k.featureId(),FEATURE),"duplicate or wrong natural feature");found=r;}
          else other++;
         }
        }
      }
    }
 }
 public static void main(String[] args)throws Exception{
    must(args.length==2,"stopped WAL and DB path");Path wal=Path.of(args[0]);String before=hashFile(wal);
    var scan=new Scan();Path cp=wal.resolveSibling(wal.getFileName()+".checkpoint");
    String checkpointBefore=Files.exists(cp)?hashFile(cp):"-";
    long watermark=Files.exists(cp)?JournalCheckpoint.readEach(cp,scan::accept):0;
    System.out.printf("NATURAL_CHECKPOINT_WATERMARK %d checkpointEvents=%d%n",watermark,scan.count);
    long seq=watermark;var crc=new CRC32C();
    try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
      for(int first;(first=in.read())!=-1;){
        must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"WAL magic");
        int n=in.readInt();must(n>=10&&n<=64*1024*1024,"frame length");byte[] b=new byte[n];in.readFully(b);crc.reset();crc.update(b);must((int)crc.getValue()==in.readInt(),"CRC");
        must(b[0]==4&&ByteBuffer.wrap(b,2,8).getLong()==++seq,"version/sequence");
        scan.accept(PlacementJournal.decode(b));
      }
    }
    var found=scan.found;var started=scan.started;var done=scan.done;var ids=scan.ids;var ack=scan.ack;int other=scan.other;
  System.out.printf("NATURAL_WAL_SCAN frames=%d ids=%d started=%d completed=%d ack=%d otherMatchingRoots=%d%n",seq,ids.size(),started.size(),done.size(),ack.size(),other);
  System.out.printf("NATIVE_PROTECTED_CELL_WAL_WRITES %d oldVaultTargetACK=%s%n",scan.collisionWrites,ack.containsKey(new ChunkPos(-30,223)));must(scan.collisionWrites==0,"Terra wrote native Vault coordinate");
  if(found==null){System.out.println("NATURAL_EXPECTED_ROOT_ABSENT no direct generation used");throw new AssertionError("candidate was not naturally placed at pinned site");}
  System.out.printf("NATURAL_ROOT_COMMITTED identity=%s rotation=%d writes=%d actors=%d targetChunks=%d origin=%d,%d,%d%n",found.key().stableId(),found.key().rotationQuarterTurns(),found.writes().size(),found.blockEntities().size(),found.targetChunks().size(),X,Y,Z);
  long acknowledged=found.targetChunks().stream().filter(ack::containsKey).count();
  System.out.printf("NATURAL_ROOT_FOOTPRINT_ACK %d/%d sourceComplete=%s%n",acknowledged,found.targetChunks().size(),done.contains(found.key().anchor()));
  must(done.contains(found.key().anchor()),"root source not completed");
  must(found.writes().size()==174680&&found.blockEntities().size()==3,"actual WAL root intent geometry differs from exact native authored root");
  checkDb(Path.of(args[1]),found,ack);must(before.equals(hashFile(wal)),"WAL unexpectedly changed");must(checkpointBefore.equals(Files.exists(cp)?hashFile(cp):"-"),"checkpoint changed");
  System.out.println(acknowledged==found.targetChunks().size()?"NATURAL_FULL_FOOTPRINT_DB_READBACK_PASS actual full target footprint and exact actor intents; natural site/art/client/host separate":"NATURAL_PARTIAL_DB_READBACK_PASS acknowledged footprint and actor intents only");
 }
}
