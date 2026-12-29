package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
/** Independent stopped source projection actor inventory. Does not claim
 * actual native actors were created or that any checkpoint is admissible. */
public final class InspectActualProjectionActors{
 static void must(boolean v,String s)throws IOException{if(!v)throw new IOException(s);}
 public static void main(String[] args)throws Exception{
  if(args.length!=3)throw new IllegalArgumentException("stopped WAL exact SHA256 actual-ready TSV");
  var wal=Path.of(args[0]);var expected=new TreeMap<ChunkPos,String>();
  for(var line:Files.readAllLines(Path.of(args[2]))){var f=line.split("\\t");must(f.length==6&&f[3].equals("1089"),"actual ready TSV");must(expected.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f[4])==null,"duplicate ready target");}
  must(expected.size()==12,"exact observed 12 participants required");var records=new TreeMap<ChunkPos,List<PlacementRecord>>();expected.keySet().forEach(p->records.put(p,new ArrayList<>()));
  var completed=new TreeSet<ChunkPos>();var started=new TreeSet<ChunkPos>();var digest=MessageDigest.getInstance("SHA-256");var crc=new CRC32C();long seq=0,placements=0;
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
   while(true){var header=in.readNBytes(8);if(header.length==0)break;must(header.length==8,"torn header");var h=ByteBuffer.wrap(header);int magic=h.getInt(),len=h.getInt();must(magic==0x50584a31&&len>=10&&len<=64*1024*1024,"frame header");var b=in.readNBytes(len);var tail=in.readNBytes(4);must(b.length==len&&tail.length==4,"torn frame");crc.reset();crc.update(b);must((int)crc.getValue()==ByteBuffer.wrap(tail).getInt()&&b[0]==4&&ByteBuffer.wrap(b,2,8).getLong()==++seq,"CRC sequence");digest.update(header);digest.update(b);digest.update(tail);
    switch(PlacementJournal.decode(b)){
     case JournalEvent.PlacementCommitted c->{var r=c.record();placements++;must(r.key().worldKey().equals("world|20261228|dimension=0"),"world");for(var p:r.targetChunks())if(records.containsKey(p))records.get(p).add(r);}
     case JournalEvent.AnchorStarted c->{must(c.worldKey().equals("world|20261228|dimension=0")&&started.add(c.anchor()),"start");}
     case JournalEvent.AnchorCompleted c->{must(c.worldKey().equals("world|20261228|dimension=0")&&started.contains(c.anchor())&&completed.add(c.anchor()),"complete");}
     case JournalEvent.ChunkApplied c->throw new IOException("unexpected ACK");
    }
   }
  }
  must(HexFormat.of().formatHex(digest.digest()).equals(args[1])&&completed.equals(started),"exact stopped completed WAL identity");
  int tiles=0,actors=0;for(var e:records.entrySet()){
   var p=e.getKey();var r=e.getValue();must(completed.containsAll(CrossChunkDependencyScheduler.expectedAnchors(p,256,256))&&PlacementDigest.compute(r,p).equals(expected.get(p)),"incomplete or changed projection "+p);
   var tileWinners=PlacementProjection.resolveBlockEntities(r,p);int t=tileWinners.size(),a=PlacementProjection.resolveEntitySpawns(r,p).size();tiles+=t;actors+=a;
   System.out.printf("ACTUAL_WAL_PROJECTION %d,%d placementRecords=%d tileIntents=%d entitySpawnIntents=%d physicsIntents=%d%n",p.x(),p.z(),r.size(),t,a,PlacementProjection.resolvePhysics(r,p).size());
   for(var winner:tileWinners.values()){var i=winner.intent();System.out.printf("ACTUAL_WAL_TILE x=%d y=%d z=%d type=%s payloadSHA=%s%n",i.x(),i.y(),i.z(),i.type(),HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(i.payload())));}
  }
  System.out.printf("ACTUAL_WAL_PROJECTION_ACTORS_PASS frames=%d placements=%d targets=12 tiles=%d entities=%d ACK=0%n",seq,placements,tiles,actors);
 }
}
