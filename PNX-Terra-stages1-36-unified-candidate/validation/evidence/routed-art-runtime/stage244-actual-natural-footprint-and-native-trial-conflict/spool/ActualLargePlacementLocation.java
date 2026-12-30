package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.nio.file.*;import java.util.*;import java.util.zip.*;
public final class ActualLargePlacementLocation {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  Path src=Path.of(args[0]),dir=Files.createDirectory(Path.of(args[1])).toAbsolutePath();JournalCommittedDiskUsage.resetForTest();JournalCommittedDiskUsage.registerRoot(dir);JournalCommittedDiskUsage.reconcileRoot();int found=0;long sequences=0;
  try(var a=new JournalEventSpool(dir.resolve("actual.spool"));var in=new DataInputStream(new BufferedInputStream(new GZIPInputStream(Files.newInputStream(src))))){
   var crc=new CRC32C();
   for(int first;(first=in.read())!=-1;){must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"actual WAL magic");int n=in.readInt();must(n>=10&&n<=64*1024*1024,"bounded frame");byte[] b=new byte[n];in.readFully(b);crc.reset();crc.update(b);must((int)crc.getValue()==in.readInt()&&b[0]==4&&ByteBuffer.wrap(b,2,8).getLong()==++sequences,"actual CRC/sequence");
    if(b[1]==1&&n>=1024*1024){
     var e=(JournalEvent.PlacementCommitted)PlacementJournal.decode(b);
     if(e.record().key().stableId().equals("fea61caa7790d4a1f39d24d2a4250a5c98670ef5fc52b1b57d09756467111e5c")){
      must(e.record().writes().size()==174680&&e.record().blockEntities().size()==3,"exact natural root");
      var location=a.appendIndexedCurrentPlacement(b);var fetched=a.readIndexedCurrentPlacement(location);
      must(Arrays.equals(b,fetched),"actual large record bytes");var decoded=(JournalEvent.PlacementCommitted)PlacementJournal.decode(fetched);must(decoded.equals(e),"actual root semantics");
      found++;System.out.printf("ACTUAL_LARGE_LOCATION_PASS bytes=%d pointer=%d sequence=%d writes=%d actors=%d%n",b.length,location.encode().length,e.sequence(),decoded.record().writes().size(),decoded.record().blockEntities().size());
     }
    }
   }
  }
  must(sequences==450000&&found==1,"authoritative sequence/root count");
  System.out.println("ACTUAL_LARGE_LOCATION_SOURCE_CRC_EXACT frames="+sequences);
 }
}
