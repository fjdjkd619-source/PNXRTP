package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.util.*;

public final class NativeReadOnlyMountWitness {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 interface IO{void run()throws IOException;}
 static void refuse(IO f)throws IOException{try{f.run();throw new AssertionError("expected read-only refusal");}catch(IOException e){System.out.println("REFUSED "+e.getMessage());}}
 static Path index(Path wal){Path root=Path.of(wal+".indexes");return Files.isDirectory(root.resolve(".ready"))?root.resolve(".ready"):root;}
 public static void main(String[]args)throws Exception{
  Path original=Path.of(args[0]),root=Files.createDirectory(Path.of(args[1]));String world=args[2],sha=SealedRegionalWal.sha(original);
  long size=Files.size(original),sequence=0,cut=0,off=0;must(size>1048576,"source size");
  JournalCommittedDiskUsage.registerRoot(root.toAbsolutePath().normalize());
  Path prefix=root.resolve("prefix.wal"),tail=root.resolve("mounted-tail.wal"),full=root.resolve("reference.wal");
  var targets=new TreeSet<ChunkPos>();var anchors=new TreeSet<ChunkPos>();var acks=new TreeMap<ChunkPos,String>();
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(original)));var a=Files.newOutputStream(prefix);var b=Files.newOutputStream(tail);var c=Files.newOutputStream(full)){
   for(SealedRegionalWal.Frame frame;(frame=SealedRegionalWal.next(in,sequence+1,world))!=null;){
    sequence++;byte[] raw=frame.raw();c.write(raw);
    if(off+raw.length<=size-1048576){a.write(raw);cut++;}
    else{
     b.write(raw);JournalEvent event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));
     if(event instanceof JournalEvent.PlacementCommitted p)targets.addAll(p.record().targetChunks());
     if(event instanceof JournalEvent.AnchorStarted x)anchors.add(x.anchor());
     if(event instanceof JournalEvent.AnchorCompleted x)anchors.add(x.anchor());
     if(event instanceof JournalEvent.ChunkApplied x){targets.add(x.target());acks.put(x.target(),x.digest());}
    }
    off+=raw.length;
   }
  }
  must(cut>0&&sequence>cut&&SealedRegionalWal.sha(full).equals(sha),"exact source split");
  PlacementJournal.PrefixState state;long prepStart=System.nanoTime();
  try(var nativePrefix=new PlacementJournal(prefix)){state=nativePrefix.readOnlyPrefixStateForTest();must(state.sequence()==cut,"prefix sequence");}
  var base=NativeShardCatalog.build(index(prefix),root.resolve("catalog"),new NativeShardCatalog.Identity(world,SealedRegionalWal.sha(prefix),cut,Files.size(prefix)));
  double prepMs=(System.nanoTime()-prepStart)/1e6;
  String tailSha=SealedRegionalWal.sha(tail);long t=System.nanoTime();
  var open=NativeShardCatalog.open(root.resolve("catalog"),base.trust());
  var spec=new PlacementJournal.ReadOnlyMount(root.resolve("catalog"),open,state,world,tailSha,sequence-cut,Files.size(tail));
  try(var mounted=PlacementJournal.openReadOnlyTailForTest(tail,spec)){
   double mountMs=(System.nanoTime()-t)/1e6;var ms=mounted.stats();
   long refStart=System.nanoTime();
   try(var reference=new PlacementJournal(full)){
    double referenceMs=(System.nanoTime()-refStart)/1e6;var rs=reference.stats();
    must(ms.lastSequence()==rs.lastSequence()&&ms.walBytes()==rs.walBytes()&&ms.eventCount()==rs.eventCount()&&ms.placementCount()==rs.placementCount()&&ms.startedAnchorCount()==rs.startedAnchorCount()&&ms.completedAnchorCount()==rs.completedAnchorCount()&&ms.appliedChunkCount()==rs.appliedChunkCount(),"native mounted counters parity");
    int checked=0,aChecked=0,ackChecked=0;long records=0;PlacementRecord first=null;
    for(var target:targets){if(checked>=16)break;var actual=mounted.placementsFor(target);var expected=reference.placementsFor(target);
     must(actual.equals(expected),"native mounted placement list mismatch");must(mounted.placementDigestFor(target).equals(reference.placementDigestFor(target)),"native mounted digest mismatch");
     records+=actual.size();if(first==null&&!actual.isEmpty())first=actual.getFirst();checked++;
    }
    for(var anchor:anchors){if(aChecked>=32)break;must(mounted.isAnchorStarted(world,anchor)==reference.isAnchorStarted(world,anchor)&&mounted.isAnchorCompleted(world,anchor)==reference.isAnchorCompleted(world,anchor),"native anchor parity");aChecked++;}
    for(var ack:acks.entrySet()){must(mounted.isChunkApplied(world,ack.getKey(),ack.getValue())==reference.isChunkApplied(world,ack.getKey(),ack.getValue()),"native ACK parity");ackChecked++;}
    must(records>0&&checked>0&&first!=null,"native exact query coverage");
    PlacementRecord sample=first;refuse(()->mounted.appendPlacement(sample));refuse(()->mounted.compact());refuse(()->mounted.writeCheckpoint(root.resolve("bad.checkpoint")));refuse(()->mounted.checkpointSnapshot());
    must(SealedRegionalWal.sha(tail).equals(tailSha)&&SealedRegionalWal.sha(full).equals(sha)&&SealedRegionalWal.sha(original).equals(sha),"mount or source changed authoritative bytes");
    System.out.printf(Locale.ROOT,"NATIVE_READONLY_MOUNT_PASS frames=%d prefix=%d tail=%d exactTargets=%d exactRecords=%d anchors=%d acks=%d offlineExportMs=%.3f mountedConstructorMs=%.3f nativeTailRecoverMs=%.3f fullNativeConstructorMs=%.3f sameCounters=true writesRefused=true%n",sequence,cut,sequence-cut,checked,records,aChecked,ackChecked,prepMs,mountMs,ms.recoveryDurationNanos()/1e6,referenceMs);
   }
  }
 }
}
