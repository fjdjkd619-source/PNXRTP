package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.nio.*;import java.io.*;import java.util.*;import java.util.zip.CRC32C;
public final class SparseClosureObservedContract {
 static final Map<ChunkPos,Set<ChunkPos>> expected=new TreeMap<>();
 static long events, placements, writes, compared, violations;
 static void accept(JournalEvent ev){
  events++;
  if(ev instanceof JournalEvent.PlacementCommitted c){
   var r=c.record();placements++;writes+=r.writes().size();
   for(var target:r.targetChunks()){
     var sources=expected.get(target);if(sources==null)continue;compared++;
     if(!sources.contains(r.key().anchor())){violations++;System.out.printf("SPARSE_OBSERVED_VIOLATION target=%s anchor=%s feature=%s root=%s id=%s%n",target,r.key().anchor(),r.key().featureId(),r.key().structureId(),r.key().stableId());}
   }
  }
 }
 public static void main(String[] args)throws Exception{
   for(String l:Files.readAllLines(Path.of(args[0]))){String[] s=l.split("\t");var set=new TreeSet<ChunkPos>();for(String a:s[2].split(",")){var v=a.split(":");set.add(new ChunkPos(Integer.parseInt(v[0]),Integer.parseInt(v[1])));}expected.put(new ChunkPos(Integer.parseInt(s[0]),Integer.parseInt(s[1])),set);}
   Path wal=Path.of(args[1]),cp=wal.resolveSibling(wal.getFileName()+".checkpoint");long seq=Files.exists(cp)?JournalCheckpoint.readEach(cp,SparseClosureObservedContract::accept):0;
   try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
    for(int first;(first=in.read())!=-1;){if(first!=0x50||in.readUnsignedByte()!=0x58||in.readUnsignedShort()!=0x4a31)throw new IOException("magic");int n=in.readInt();if(n<10||n>64*1024*1024)throw new IOException("frame");byte[] b=new byte[n];in.readFully(b);var crc=new CRC32C();crc.update(b);if((int)crc.getValue()!=in.readInt()||b[0]!=4||ByteBuffer.wrap(b,2,8).getLong()!=++seq)throw new IOException("CRC/sequence");accept(PlacementJournal.decode(b));}
   }
   System.out.printf("SPARSE_OBSERVED_CONTRACT events=%d placements=%d writes=%d targetRefs=%d violations=%d targets=%d%n",events,placements,writes,compared,violations,expected.size());
   if(violations!=0||compared==0)throw new IllegalStateException("exclusion unproved");
 }
}
