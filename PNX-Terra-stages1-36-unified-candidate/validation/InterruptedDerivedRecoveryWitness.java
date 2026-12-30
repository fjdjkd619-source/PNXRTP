package org.powernukkitx.terra.crosschunk.journal;

import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;

/** Reopen interrupted diagnostic WAL on a fresh marked fixture and compare
 * every rebuilt derived key/value against independently recovered ordinary
 * native sharded index. Never opens or modifies the interrupted world. */
public final class InterruptedDerivedRecoveryWitness {
 static final List<String> FAMILIES=List.of("placements","entity-owners","target-pages","target-directory","started-anchors","completed-anchors","applied-chunks");
 static void require(boolean ok,String message)throws IOException{if(!ok)throw new IOException(message);}
 static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)md.update(b,0,n);}return HexFormat.of().formatHex(md.digest());}
 static byte[] key(String family,String id){return (family+"\0"+id).getBytes(StandardCharsets.UTF_8);}
 public static void main(String[] args)throws Exception{
  if(args.length!=5||!Set.of("recover","compare").contains(args[0]))throw new IllegalArgumentException("recover|compare source WAL expected SHA ordinary ready directory fixture root");
  boolean recover=args[0].equals("recover");
  Path source=Path.of(args[1]).toRealPath(),ref=Path.of(args[3]).toRealPath(),root=Path.of(args[4]).toAbsolutePath();
  require(sha(source).equals(args[2])&&ref.endsWith("fixture.wal.indexes/.ready")&&sha(ref.getParent().getParent().resolve("fixture.wal")).equals(args[2]),"exact independent reference required");
  Path dir=root.resolve("plugins/PNX-Terra/journal"),wal=dir.resolve("fixture.wal");
  if(recover){
   Files.createDirectory(root);Files.writeString(root.resolve(".pnxterra-derived-batch-fixture"),"pnxterra-derived-batch-v1\n"+root.toRealPath()+"\n",StandardOpenOption.CREATE_NEW);
   Files.createDirectories(dir);Files.copy(source,wal);
   long t=System.nanoTime();try(var p=new PlacementJournal(wal)){var st=p.stats();require(st.eventCount()==174877&&st.placementCount()==173201&&st.startedAnchorCount()==839&&st.completedAnchorCount()==837&&st.appliedChunkCount()==0,"unexpected recovered interrupted counts");System.out.println("INTERRUPTED_V4_RECOVERY_READY millis="+(System.nanoTime()-t)/1000000+" "+st);}
   require(sha(source).equals(args[2])&&sha(wal).equals(args[2]),"authoritative WAL altered");
   System.out.println("INTERRUPTED_V4_RECOVERY_WAL_UNCHANGED; compare in separately started process");
   return;
  }
  // Existing process-wide journal root must remain bound: the comparison
  // intentionally runs in a distinct JVM, opening only the ordinary root.
  require(sha(source).equals(args[2])&&sha(wal).equals(args[2]),"authoritative WAL altered");
  Path db=dir.resolve("fixture.wal.indexes/fixture-leveldb");require(Files.isDirectory(db),"fixture backend did not rebuild");
  JournalCommittedDiskUsage.registerRoot(ref.getParent().getParent());
  long[] matched={0};
  var options=new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW).cacheSize(8*1024*1024);
  try(DB nativeDb=new Iq80DBFactory().open(db.toFile(),options);JournalShardedIndex ordinary=new JournalShardedIndex(ref)){
   for(String family:FAMILIES){long before=matched[0];ordinary.forEach(family,(id,value)->{
     byte[] observed=nativeDb.get(key(family,id),new ReadOptions().verifyChecksums(true));
     require(Arrays.equals(value,observed),"derived key mismatch "+family+"/"+id);matched[0]++;
   });System.out.println("INTERRUPTED_V4_FAMILY_PASS "+family+" "+(matched[0]-before));}
   long actual=0;try(DBIterator it=nativeDb.iterator(new ReadOptions().verifyChecksums(true))){it.seekToFirst();while(it.hasNext()){it.next();actual++;}}
   require(actual==matched[0],"extra derived keys");System.out.println("INTERRUPTED_V4_EXACT_RECOVERY_PASS rows="+actual+" WAL unchanged; incomplete anchors retained, no world loaded");
  }
  require(sha(source).equals(args[2])&&sha(wal).equals(args[2]),"WAL altered after comparison");
 }
}
