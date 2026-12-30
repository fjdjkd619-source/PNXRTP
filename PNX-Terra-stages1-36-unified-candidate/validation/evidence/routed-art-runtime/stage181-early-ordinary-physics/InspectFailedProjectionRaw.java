package org.powernukkitx.terra.crosschunk.journal;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.block.*;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import org.cloudburstmc.nbt.*;
import java.util.*;
import java.util.zip.CRC32C;
import java.nio.*;
import java.nio.file.*;
import java.io.*;

/** Read-only stopped DB diagnosis for unacknowledged target. No acceptance
 * or changes to original LevelDB; entire WAL CRC/closure checked. */
public final class InspectFailedProjectionRaw {
 static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
 public static void main(String[] args)throws Exception{
  Path wal=Path.of(args[0]),db=Path.of(args[1]);var target=new ChunkPos(Integer.parseInt(args[2]),Integer.parseInt(args[3]));
  List<PlacementRecord> records=new ArrayList<>();Set<ChunkPos> started=new HashSet<>(),done=new HashSet<>(),acked=new TreeSet<>();CRC32C crc=new CRC32C();long seq=0;
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
   for(int first;(first=in.read())!=-1;){must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"frame magic");int len=in.readInt();must(len>=10&&len<=64*1024*1024,"length");byte[] b=new byte[len];in.readFully(b);crc.reset();crc.update(b);must((int)crc.getValue()==in.readInt()&&b[0]==4&&ByteBuffer.wrap(b,2,8).getLong()==++seq,"CRC sequence");var e=PlacementJournal.decode(b);
    switch(e){
     case JournalEvent.AnchorStarted x -> must(started.add(x.anchor()),"duplicate start");
     case JournalEvent.AnchorCompleted x -> must(started.contains(x.anchor())&&done.add(x.anchor()),"invalid done");
     case JournalEvent.ChunkApplied x -> must(acked.add(x.target()),"duplicate ACK");
     case JournalEvent.PlacementCommitted x -> {var rec=x.record();must(started.contains(rec.key().anchor())&&!done.contains(rec.key().anchor()),"out of anchor");if(rec.targetChunks().contains(target))records.add(rec);}
    }
   }
  }
  must(!acked.contains(target),"target already ACKed");
  var deps=CrossChunkDependencyScheduler.expectedAnchors(target,256,256);must(done.containsAll(deps),"incomplete source envelope");
  var winners=PlacementProjection.resolve(records,target);var by=new HashMap<String,PlacementRecord>();for(var r:records)by.put(r.key().stableId(),r);
  System.out.printf("UNACK_PREPHYSICS_STOPPED_DIAGNOSTIC target=%s frames=%d sourceDone=%d requiredEnvelope=%d ACK=%d targetACK=false projected=%d records=%d%n",target,seq,done.size(),deps.size(),acked.size(),winners.size(),records.size());
  Registries.BLOCK.init();Path temp=Files.createTempDirectory("pnx-failed-projection-copy-");
  try{
   try(var paths=Files.list(db)){for(Path f:paths.toList()){must(Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS),"nonregular");Files.copy(f,temp.resolve(f.getFileName()));}}
   try(DB copy=new Iq80DBFactory().open(temp.toFile(),new Options().createIfMissing(false).compressionType(CompressionType.ZLIB_RAW).paranoidChecks(true))){
    ReadOptions ro=new ReadOptions().verifyChecksums(true);
    int x=target.x(),z=target.z();byte[] rawState=copy.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(x,z),ro);
    System.out.printf("RAW_FINALIZATION_STATE %s%n",rawState==null?"missing":ByteBuffer.wrap(rawState).order(ByteOrder.LITTLE_ENDIAN).getInt());
    byte[] extra=copy.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x,z),ro);if(extra!=null)try(var nr=NbtUtils.createReader(new ByteArrayInputStream(extra))){Object t=nr.readTag();if(t instanceof NbtMap n)System.out.printf("EXTRA_KEYS %s projection=%s%n",n.keySet(),n.getString("pnxterra:projection-v1","-"));}
    Map<Integer,ChunkSection> sections=new HashMap<>();
    for(int sy=-4;sy<=19;sy++){byte[] raw=copy.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,sy),ro);if(raw!=null)sections.put(sy,VerifySmokePersistence.decodePhysicalSection(raw,sy));}
    int difference=0;
    for(var e:winners.entrySet()){
     var p=e.getKey();var w=e.getValue();var sec=sections.get(Math.floorDiv(p.y(),16));BlockState actual=sec==null?BlockAir.STATE:sec.getBlockState(p.x()&15,p.y()&15,p.z()&15,p.layer());byte[] expected=w.write().canonicalState();
     if(!Arrays.equals(PnxBlockStateCodec.encode(actual),expected)){difference++;var rec=by.get(w.placementId());var es=PnxBlockStateCodec.decode(expected);System.out.printf("UNACK_RAW_MISMATCH x=%d y=%d z=%d layer=%d expected=%s actual=%s root=%s feature=%s key=%s%n",p.x(),p.y(),p.z(),p.layer(),es,actual,rec.key().structureId(),rec.key().featureId(),w.placementId());}
    }
    System.out.printf("UNACK_RAW_DIAGNOSTIC_COMPLETE projected=%d differing=%d nativeSections=%d noDurabilityAcceptance%n",winners.size(),difference,sections.size());
   }
  }finally{try(var files=Files.walk(temp)){for(Path f:files.sorted(Comparator.reverseOrder()).toList())Files.delete(f);}}
 }
}
