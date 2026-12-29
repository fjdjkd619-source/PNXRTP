package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsOwnerClosure;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import org.powernukkitx.block.*;
import org.powernukkitx.math.BlockFace;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;
/** Offline material callback inventory, not native dispatch/prediction or production acceptance. */
public final class InspectR16NativePhysics {
 static final String WORLD="world|20261228|dimension=0";
 static void must(boolean v,String s)throws IOException{if(!v)throw new IOException(s);}
 record Pos(int x,int y,int z,int layer){}
 public static void main(String[] args)throws Exception{
  if(args.length!=3||!args[2].matches("[0-9a-f]{64}"))throw new IllegalArgumentException("exact stopped historical WAL, new DB copy, exact WAL SHA256");
  var hash=MessageDigest.getInstance("SHA-256");try(var in=new BufferedInputStream(Files.newInputStream(Path.of(args[0])))){
   byte[] buffer=new byte[65536];for(int n;(n=in.read(buffer))!=-1;)hash.update(buffer,0,n);
  }
  must(HexFormat.of().formatHex(hash.digest()).equals(args[2]),"wrong exact historical WAL");
  var map=new TreeMap<ChunkPos,List<PlacementRecord>>();
  for(int x=-3;x<=3;x++)for(int z=-3;z<=3;z++)map.put(new ChunkPos(x,z),new ArrayList<>());
  var completed=new TreeSet<ChunkPos>();var ack=new TreeMap<ChunkPos,String>();
  long seq=0,placements=0;var crc=new CRC32C();
  try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(Path.of(args[0]))))){
   for(int first;(first=in.read())!=-1;){
    must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"frame magic");
    int n=in.readInt();must(n>=10&&n<=64*1024*1024,"length");byte[] p=in.readNBytes(n);must(p.length==n,"length");
    crc.reset();crc.update(p);must((int)crc.getValue()==in.readInt()&&p[0]==4&&ByteBuffer.wrap(p,2,8).getLong()==++seq,"CRC sequence");
    switch(PlacementJournal.decode(p)){
     case JournalEvent.PlacementCommitted c ->{placements++;var r=c.record();must(r.key().worldKey().equals(WORLD),"world");for(var t:r.targetChunks())if(map.containsKey(t))map.get(t).add(r);}
     case JournalEvent.AnchorCompleted c ->{must(c.worldKey().equals(WORLD)&&completed.add(c.anchor()),"anchor");}
     case JournalEvent.AnchorStarted c ->{must(c.worldKey().equals(WORLD),"start");}
     case JournalEvent.ChunkApplied c ->{must(c.worldKey().equals(WORLD)&&ack.put(c.target(),c.digest())==null,"ack");}
    }
   }
  }
  var available=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();
  for(var e:map.entrySet()){
   var pos=e.getKey();var sources=CrossChunkDependencyScheduler.expectedAnchors(pos,256,256);
   if(!completed.containsAll(sources))continue;
   var d=PlacementDigest.compute(e.getValue(),pos);if(ack.containsKey(pos))must(ack.get(pos).equals(d),"ack digest");
   available.put(pos,new InitialPhysicsOwnerClosure.Projection(pos,d,PlacementProjection.resolvePhysics(e.getValue(),pos)));
  }
  var requested=List.of(new ChunkPos(0,0));var direct=InitialPhysicsOwnerClosure.plan(requested,available);var boundary=InitialPhysicsOwnerClosure.planWithInboundBoundary(requested,available);
  System.out.printf("R16_REFERENCE frames=%d placements=%d closedAnchors=%d completeNearbyProjections=%d/49 ack=%d directOwners=%s directRoots=%d inboundComplete=%s boundary=%s%n",seq,placements,completed.size(),available.size(),ack.size(),direct.owners(),direct.activeRoots().size(),boundary.complete(),boundary.examinedBoundarySha256().keySet());
  var subjects=new HashSet<Pos>();for(var r:direct.activeRoots())for(var f:BlockFace.getValues()){int y=r.y()+f.getYOffset();if(y>=-64&&y<=319)for(int layer=0;layer<2;layer++)subjects.add(new Pos(r.x()+f.getXOffset(),y,r.z()+f.getZOffset(),layer));}
  Registries.BLOCK.init();var materials=new TreeMap<String,Integer>();var layerMaterials=new TreeMap<String,Integer>();var secondaryHosts=new TreeMap<String,Integer>();var classes=new TreeMap<String,Integer>();var missing=new TreeMap<ChunkPos,Integer>();
  var physical=new TreeSet<ChunkPos>();int known=0,baseOnly=0,fallable=0,other=0;
  try(DB db=new Iq80DBFactory().open(Path.of(args[1]).toFile(),new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW));var snap=db.getSnapshot()){
   var opts=new ReadOptions().verifyChecksums(true).snapshot(snap);var cache=new HashMap<String,ChunkSection>();
   for(var s:subjects){
    var chunk=ChunkPos.fromBlock(s.x,s.z);int x=chunk.x(),z=chunk.z(),sy=s.y>>4;
    byte[] version=db.get(LevelDBKeyUtil.VERSION.getKey(x,z),opts),fin=db.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(x,z),opts);
    if(version==null||fin==null){missing.merge(chunk,1,Integer::sum);continue;}
    physical.add(chunk);
    String key=x+","+z+","+sy;var section=cache.get(key);
    if(section==null&&!cache.containsKey(key)){byte[] raw=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,sy),opts);section=raw==null?null:VerifySmokePersistence.decodePhysicalSection(raw,sy);cache.put(key,section);}
    var state=section==null?BlockAir.STATE:section.getBlockState(s.x&15,s.y&15,s.z&15,s.layer);
    if(s.layer==1&&state.equals(BlockAir.STATE))continue; // actual native normal queue skips bare secondary air
    known++;materials.merge(state.getIdentifier(),1,Integer::sum);layerMaterials.merge(s.layer+":"+state.getIdentifier(),1,Integer::sum);
    if(s.layer==1){var host=section==null?BlockAir.STATE:section.getBlockState(s.x&15,s.y&15,s.z&15,0);secondaryHosts.merge(host.getIdentifier()+" + "+state.getIdentifier(),1,Integer::sum);}
    var block=state.toBlock();var cls=block.getClass();var update=cls.getMethod("onUpdate",int.class).getDeclaringClass();var neighbor=cls.getMethod("onNeighborChange",BlockFace.class).getDeclaringClass();
    classes.merge(update.getSimpleName()+"/"+neighbor.getSimpleName(),1,Integer::sum);
    if(update==Block.class&&neighbor==Block.class)baseOnly++;else if(block instanceof BlockFallable)fallable++;else other++;
   }
  }
  System.out.printf("R16_REFERENCE_NATIVE_SUBJECTS uniqueTwoLayers=%d knownNontrivialOrPrimary=%d physicallyStored=%s unknownRaw=%s baseMethods=%d fallable=%d otherOverride=%d%n",subjects.size(),known,physical,missing,baseOnly,fallable,other);
  System.out.println("MATERIALS "+materials);
  System.out.println("LAYER_MATERIALS "+layerMaterials);
  System.out.println("SECONDARY_HOSTS "+secondaryHosts);
  System.out.println("CALLBACK_CLASSES "+classes);
  System.out.println("This is an offline historical profile; no live effects, no predictor or publication authority.");
 }
}
