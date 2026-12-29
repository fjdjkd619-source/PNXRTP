package org.powernukkitx.terra.crosschunk.journal;

import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

/** Compare a stopped experimental native index against independently rebuilt
 * ordinary sharded indexes for precisely the intended prefix. */
public final class NativeDerivedPrefixCompare {
 static final List<String> FAMILIES=List.of("placements","entity-owners","target-pages","target-directory","started-anchors","completed-anchors","applied-chunks");
 public static void main(String[] args)throws Exception{
  if(args.length!=2)throw new IllegalArgumentException("ordinary ready dir, copied derived DB dir");
  Path ref=Path.of(args[0]).toRealPath(),db=Path.of(args[1]).toRealPath();
  if(!ref.endsWith("fixture.wal.indexes/.ready"))throw new IOException("independent native reference required");
  JournalCommittedDiskUsage.registerRoot(ref.getParent().getParent());long[] matched={0};
  var options=new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW);
  try(DB nativeDb=new Iq80DBFactory().open(db.toFile(),options);JournalShardedIndex ordinary=new JournalShardedIndex(ref)){
   for(String family:FAMILIES){long before=matched[0];ordinary.forEach(family,(id,value)->{
     byte[] observed=nativeDb.get((family+"\0"+id).getBytes(StandardCharsets.UTF_8),new ReadOptions().verifyChecksums(true));
     if(!Arrays.equals(value,observed))throw new IOException("exact prefix mismatch "+family+"/"+id);matched[0]++;
   });System.out.println("PREFIX_FAMILY_PASS "+family+" "+(matched[0]-before));}
   long actual=0;try(DBIterator it=nativeDb.iterator(new ReadOptions().verifyChecksums(true))){it.seekToFirst();while(it.hasNext()){it.next();actual++;}}
   if(actual!=matched[0])throw new IOException("extra derived prefix keys");
   System.out.println("NATIVE_DERIVED_PREFIX_EXACT_PASS rows="+actual);
  }
 }
}
