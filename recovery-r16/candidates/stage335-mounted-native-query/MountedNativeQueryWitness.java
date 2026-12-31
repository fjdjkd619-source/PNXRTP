package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.channels.*;
import java.util.*;

/** Same native target index and digest API, backed only by authenticated
 * immutable projection/placement roots. Original stopped WAL read separately
 * for expected reference and offline export, not at mount/query time. */
public final class MountedNativeQueryWitness {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String positionKey(String world,ChunkPos c)throws IOException{
  byte[] w=world.getBytes(StandardCharsets.UTF_8);
  return Base64.getUrlEncoder().withoutPadding().encodeToString(ByteBuffer.allocate(12+w.length).putInt(w.length).put(w).putInt(c.x()).putInt(c.z()).array());
 }
 static JournalEvent decode(SealedRegionalWal.Frame frame)throws IOException{
  byte[] f=frame.raw();int n=ByteBuffer.wrap(f,4,4).getInt();return PlacementJournal.decode(Arrays.copyOfRange(f,8,8+n));
 }
 static PlacementRecord load(DurablePlacementLocator.Reader reader,String id)throws IOException{
  var found=reader.get(id);if(found==null)throw new IOException("mounted target references missing placement");
  byte[] f=found.frame();int n=ByteBuffer.wrap(f,4,4).getInt();
  var event=PlacementJournal.decode(Arrays.copyOfRange(f,8,8+n));
  if(!(event instanceof JournalEvent.PlacementCommitted p)||!p.record().key().stableId().equals(id))throw new IOException("mounted placement identity");
  return p.record();
 }
 public static void main(String[]args)throws Exception{
  Path wal=Path.of(args[0]),idx=Path.of(args[1]),root=Files.createDirectory(Path.of(args[2]));String world=args[3];
  JournalCommittedDiskUsage.registerRoot(root.toAbsolutePath().normalize());
  String sha=SealedRegionalWal.sha(wal);long walBytes=Files.size(wal),frames=0;
  var applied=new LinkedHashMap<ChunkPos,JournalEvent.ChunkApplied>();
  var started=new LinkedHashMap<ChunkPos,Long>();var completed=new LinkedHashMap<ChunkPos,Long>();
  try(var file=FileChannel.open(wal,StandardOpenOption.READ,StandardOpenOption.WRITE);var lock=file.tryLock()){
   must(lock!=null&&lock.isValid()&&!lock.isShared(),"stopped source lock");
   try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
    for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,frames+1,world))!=null;){
     frames++;var e=decode(f);
     switch(e){
      case JournalEvent.ChunkApplied a -> {if(applied.size()<6||applied.containsKey(a.target()))applied.put(a.target(),a);}
      case JournalEvent.AnchorStarted a -> {if(started.size()<8||started.containsKey(a.anchor()))started.putIfAbsent(a.anchor(),a.sequence());}
      case JournalEvent.AnchorCompleted a -> {if(completed.size()<8||completed.containsKey(a.anchor()))completed.putIfAbsent(a.anchor(),a.sequence());if(started.size()<8||started.containsKey(a.anchor()))started.putIfAbsent(a.anchor(),a.sequence());}
      case JournalEvent.PlacementCommitted p -> {}
     }
    }
   }
  }
  must(applied.size()>=2&&frames>0,"actual applied targets required");
  var expected=new TreeMap<ChunkPos,TreeMap<String,PlacementRecord>>();for(var t:applied.keySet())expected.put(t,new TreeMap<>());
  long seq=0;long matches=0;Map<UUID,String> expectedOwners=new HashMap<>();
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
   for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,seq+1,world))!=null;){
    seq++;if(f.raw()[9]!=1)continue;var p=(JournalEvent.PlacementCommitted)decode(f);var record=p.record();String id=record.key().stableId();
    for(var t:record.targetChunks())if(expected.containsKey(t)){
     var map=expected.get(t);var previous=map.putIfAbsent(id,record);must(previous==null||previous.equals(record),"native duplicate conflict");
     if(previous==null){matches++;must(matches<100000,"bounded independent reference");}
     for(var actor:record.entitySpawns()){String owner=expectedOwners.putIfAbsent(actor.stableUuid(),id);must(owner==null||owner.equals(id),"global actor owner collision");}
    }
   }
  }
  must(seq==frames&&matches>0,"reference coverage");
  long prep=System.nanoTime();
  var seal=SealedRegionalWal.copyStoppedWal(wal,root.resolve("sealed"),world);
  var locator=DurablePlacementLocator.build(root.resolve("sealed"),seal,root.resolve("locator"),world);
  var catalog=NativeShardCatalog.build(idx,root.resolve("projection"),new NativeShardCatalog.Identity(world,sha,frames,walBytes));
  double prepMs=(System.nanoTime()-prep)/1e6;
  // Begin mount: only authenticated fixed roots, no source WAL traversal or initial
  // derived-index rebuild. All remaining lookups use immutable copied artifacts.
  long start=System.nanoTime();var loc=DurablePlacementLocator.open(root.resolve("locator"),locator.trust());var proj=NativeShardCatalog.open(root.resolve("projection"),catalog.trust());
  var reader=new DurablePlacementLocator.Reader(root.resolve("sealed"),root.resolve("locator"),loc);
  var targets=new JournalTargetIndex((family,key)->NativeShardCatalog.get(root.resolve("projection"),proj,family,key));
  double mountMs=(System.nanoTime()-start)/1e6;
  long queryStart=System.nanoTime();int checks=0;long records=0;
  for(var e:expected.entrySet()){
   ChunkPos target=e.getKey();var map=e.getValue();var ids=new ArrayList<String>();targets.forEach(target,ids::add);
   must(ids.equals(new ArrayList<>(map.keySet()))&&targets.count(target)==map.size(),"native target index exact IDs");
   String actual=PlacementDigest.computeStreaming(target,targets.count(target),consumer->targets.forEach(target,id->consumer.accept(load(reader,id))));
   String reference=PlacementDigest.compute(map.values(),target);
   must(actual.equals(reference),"native target digest mismatch");
   var ack=applied.get(target);byte[] stored=NativeShardCatalog.get(root.resolve("projection"),proj,"applied-chunks",positionKey(world,target));
   must(stored!=null&&stored.length==72&&new String(stored,0,64,StandardCharsets.US_ASCII).equals(ack.digest())&&ByteBuffer.wrap(stored,64,8).getLong()==ack.sequence(),"applied index digest/sequence mismatch");
   must(actual.equals(ack.digest()),"mounted target digest disagrees with actual durable ACK");
   records+=map.size();checks++;
  }
  for(var a:started.entrySet()){byte[] val=NativeShardCatalog.get(root.resolve("projection"),proj,"started-anchors",positionKey(world,a.getKey()));must(val!=null&&val.length==8&&ByteBuffer.wrap(val).getLong()==a.getValue(),"native started anchor sequence");checks++;}
  for(var a:completed.entrySet()){byte[] val=NativeShardCatalog.get(root.resolve("projection"),proj,"completed-anchors",positionKey(world,a.getKey()));must(val!=null&&val.length==8&&ByteBuffer.wrap(val).getLong()==a.getValue(),"native completed anchor sequence");checks++;}
  for(var e:expectedOwners.entrySet()){byte[] val=NativeShardCatalog.get(root.resolve("projection"),proj,"entity-owners",e.getKey().toString());must(val!=null&&new String(val,StandardCharsets.US_ASCII).equals(e.getValue()),"native global actor owner");checks++;}
  double queryMs=(System.nanoTime()-queryStart)/1e6;
  must(SealedRegionalWal.sha(wal).equals(sha),"original native WAL changed");
  System.out.printf(Locale.ROOT,"MOUNTED_NATIVE_QUERY_PASS walFrames=%d locatorIds=%d shardCount=%d offlineExportMs=%.3f rootMountMs=%.3f exactTargetDigests=%d targetRecords=%d checks=%d actorOwners=%d queryMs=%.3f segmentLoads=%d cacheHits=%d originalSHA=%s%n",frames,loc.trust().count(),proj.trust().shardCount(),prepMs,mountMs,applied.size(),records,checks,expectedOwners.size(),queryMs,reader.loads(),reader.hits(),sha);
 }
}
