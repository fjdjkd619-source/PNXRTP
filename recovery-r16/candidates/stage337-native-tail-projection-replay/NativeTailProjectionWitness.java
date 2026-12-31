package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.nio.channels.*;
import java.util.*;

public final class NativeTailProjectionWitness {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static JournalEvent decode(SealedRegionalWal.Frame f)throws IOException{byte[] raw=f.raw();return PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));}
 static Path index(Path wal){Path root=Path.of(wal+".indexes");return Files.isDirectory(root.resolve(".ready"))?root.resolve(".ready"):root;}
 public static void main(String[]args)throws Exception{
  Path original=Path.of(args[0]),root=Files.createDirectory(Path.of(args[1]));String world=args[2],sha=SealedRegionalWal.sha(original);long size=Files.size(original);must(size>1048576,"native WAL too small");
  JournalCommittedDiskUsage.registerRoot(root.toAbsolutePath().normalize());
  Path prefix=root.resolve("prefix.wal"),tail=root.resolve("tail-copy.bin"),full=root.resolve("full.wal");
  long sequence=0,off=0,cut=0,tailCount=0;var targets=new TreeSet<ChunkPos>();var anchors=new TreeSet<ChunkPos>();var acks=new TreeMap<ChunkPos,String>();
  try(var locked=FileChannel.open(original,StandardOpenOption.READ,StandardOpenOption.WRITE);var lock=locked.tryLock()){
   must(lock!=null&&lock.isValid()&&!lock.isShared(),"stopped original authority");
   try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(original)));var a=Files.newOutputStream(prefix);var b=Files.newOutputStream(tail);var all=Files.newOutputStream(full)){
    for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,sequence+1,world))!=null;){
     sequence++;byte[] raw=f.raw();all.write(raw);
     if(off+raw.length<=size-1048576){a.write(raw);cut++;}
     else{
      b.write(raw);tailCount++;var e=decode(f);
      if(e instanceof JournalEvent.PlacementCommitted p)targets.addAll(p.record().targetChunks());
      if(e instanceof JournalEvent.AnchorStarted x)anchors.add(x.anchor());
      if(e instanceof JournalEvent.AnchorCompleted x)anchors.add(x.anchor());
      if(e instanceof JournalEvent.ChunkApplied x){targets.add(x.target());acks.put(x.target(),x.digest());}
     }
     off+=raw.length;
    }
   }
  }
  must(cut>0&&tailCount>0&&off==size&&Files.size(tail)<=8*1024*1024&&SealedRegionalWal.sha(full).equals(sha),"exact bounded split");
  var reconstructed=SealedRegionalWal.digest();for(Path p:List.of(prefix,tail))try(var in=Files.newInputStream(p)){byte[] buf=new byte[65536];for(int n;(n=in.read(buf))!=-1;)reconstructed.update(buf,0,n);}
  must(SealedRegionalWal.hex(reconstructed.digest()).equals(sha),"reconstructed prefix+tail identity");
  long prep=System.nanoTime();long basePlacements;
  try(var standardPrefix=new PlacementJournal(prefix)){
   var st=standardPrefix.stats();must(st.lastSequence()==cut,"native prefix watermark");basePlacements=st.placementCount();
  }
  String prefixSha=SealedRegionalWal.sha(prefix);
  var catalog=NativeShardCatalog.build(index(prefix),root.resolve("catalog"),new NativeShardCatalog.Identity(world,prefixSha,cut,Files.size(prefix)));
  double offlineExportMs=(System.nanoTime()-prep)/1e6;
  long start=System.nanoTime();var opened=NativeShardCatalog.open(root.resolve("catalog"),catalog.trust());
  try(var overlay=new ProjectionOverlay(root.resolve("catalog"),opened,root.resolve("tail-overlay"))){
   var projection=new NativeTailProjection(overlay,world,cut);double mountMs=(System.nanoTime()-start)/1e6;
   long t=System.nanoTime();
   try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(tail)))){
    for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,projection.lastApplied()+1,world))!=null;)projection.accept(f);
   }
   double tailMs=(System.nanoTime()-t)/1e6;
   must(projection.events()==tailCount&&projection.lastApplied()==sequence,"mounted chronological tail coverage");
   long refStart=System.nanoTime();
   try(var reference=new PlacementJournal(full)){
    double referenceMs=(System.nanoTime()-refStart)/1e6;must(reference.stats().lastSequence()==sequence,"full native reference watermark");
    int checked=0,anchorChecks=0,ackChecks=0;long placements=0;
    for(var target:targets){
     if(checked>=16)break;var a=projection.placements(target);var b=reference.placementsFor(target);
     must(a.equals(b),"native tail placement list parity "+target);
     must(projection.digest(target).equals(reference.placementDigestFor(target)),"native tail placement digest parity "+target);
     placements+=a.size();checked++;
    }
    for(var anchor:anchors){if(anchorChecks>=32)break;must(projection.started(anchor)==reference.isAnchorStarted(world,anchor)&&projection.completed(anchor)==reference.isAnchorCompleted(world,anchor),"native tail anchor parity");anchorChecks++;}
    for(var ack:acks.entrySet()){must(projection.applied(ack.getKey(),ack.getValue())==reference.isChunkApplied(world,ack.getKey(),ack.getValue()),"native tail ACK parity");ackChecks++;}
    must(checked>0&&placements>0,"actual target reference coverage");
    must(SealedRegionalWal.sha(original).equals(sha)&&SealedRegionalWal.sha(full).equals(sha),"source or full native reference WAL changed");
    System.out.printf(Locale.ROOT,"NATIVE_TAIL_PROJECTION_PASS frames=%d prefix=%d tail=%d basePlacements=%d shards=%d offlineExportMs=%.3f mountMs=%.3f tailReplayMs=%.3f fullNativeReplayMs=%.3f exactTargets=%d exactPlacements=%d anchors=%d acks=%d sourceSHA=%s%n",sequence,cut,tailCount,basePlacements,catalog.trust().shardCount(),offlineExportMs,mountMs,tailMs,referenceMs,checked,placements,anchorChecks,ackChecks,sha);
   }
  }
 }
}
