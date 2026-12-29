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
  if((args.length!=3&&args.length!=4)||!args[2].matches("[0-9a-f]{64}"))throw new IllegalArgumentException("exact stopped WAL, new DB copy, exact WAL SHA256, optional new strict initial mixed-read TSV");
  boolean strict=args.length==4;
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
  if(strict){must(boundary.complete()&&ack.isEmpty(),"strict mixed footprint requires exact completed unacknowledged envelope");direct=boundary.direct();}
  var subjects=new HashSet<Pos>();for(var r:direct.activeRoots())for(var f:BlockFace.getValues()){int y=r.y()+f.getYOffset();if(y>=-64&&y<=319)for(int layer=0;layer<2;layer++)subjects.add(new Pos(r.x()+f.getXOffset(),y,r.z()+f.getZOffset(),layer));}
  Registries.BLOCK.init();var materials=new TreeMap<String,Integer>();var layerMaterials=new TreeMap<String,Integer>();var secondaryHosts=new TreeMap<String,Integer>();var classes=new TreeMap<String,Integer>();var missing=new TreeMap<ChunkPos,Integer>();
  var physical=new TreeSet<ChunkPos>();int known=0,baseOnly=0,fallable=0,other=0;
  try(DB db=new Iq80DBFactory().open(Path.of(args[1]).toFile(),new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW));var snap=db.getSnapshot()){
   var opts=new ReadOptions().verifyChecksums(true).snapshot(snap);var cache=new HashMap<String,ChunkSection>();
   if(strict)strictMixedFootprint(db,opts,cache,direct,boundary,subjects,Path.of(args[3]));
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
 /** Initial raw read footprint only. Never executes native callbacks or predicts
  * their ordered follow-on writes, scheduled effects, or actor cascades. */
 private static void strictMixedFootprint(DB db,ReadOptions opts,Map<String,ChunkSection> cache,InitialPhysicsOwnerClosure.Plan direct,
      InitialPhysicsOwnerClosure.BoundaryPlan boundary,Set<Pos> subjects,Path output)throws Exception{
  var effect=Set.copyOf(direct.owners());var all=new TreeSet<>(effect);all.addAll(boundary.examinedBoundarySha256().keySet());
  var rows=new ArrayList<String>();rows.add("x\ty\tz\tmaterial\tdepth\tinitialPotential\treadX\treadY\treadZ\tlayer\treadRole\treadState");
  var count=new TreeMap<String,Integer>();
  var ordered=subjects.stream().filter(p->p.layer()==0).sorted(Comparator.comparingInt(Pos::x).thenComparingInt(Pos::y).thenComparingInt(Pos::z)).toList();
  for(var p:ordered){
   must(effect.contains(ChunkPos.fromBlock(p.x,p.z)),"direct subject outside effect owners");
   var state=raw(db,opts,cache,p,all);var block=state.toBlock();var sides=new ArrayList<Pos>();String potential="none";
   int depth=block instanceof BlockLiquid liquid?liquid.getLiquidDepth():-1;
   if(block instanceof BlockFlowingLava){
    sides.add(new Pos(p.x,p.y-1,p.z,0));
    var down=raw(db,opts,cache,sides.getFirst(),all).toBlock();
    for(int i=1;i<6;i++){
     BlockFace f=BlockFace.fromIndex(i);var q=new Pos(p.x+f.getXOffset(),p.y+f.getYOffset(),p.z+f.getZOffset(),0);var q1=new Pos(q.x,q.y,q.z,1);
     sides.add(q);sides.add(q1);var side=raw(db,opts,cache,q,all).toBlock();var secondary=raw(db,opts,cache,q1,all).toBlock();
     if(side instanceof BlockFlowingWater||secondary instanceof BlockFlowingWater){potential=depth==0?"lava_obsidian":depth<=4?"lava_cobblestone":"lava_contact_no_solidification";break;}
     if(down instanceof BlockSoulSoil&&side instanceof BlockBlueIce){potential="lava_basalt";break;}
    }if(potential.equals("none"))potential="lava_schedule_only";
   }else if(block instanceof BlockMagma){
    var q=new Pos(p.x,p.y+1,p.z,0);sides.add(q);var up=raw(db,opts,cache,q,all).toBlock();potential=up instanceof BlockFlowingWater water&&(water.getLiquidDepth()==0||water.getLiquidDepth()==8)?"magma_bubble_column":"magma_no_bubble";
   }else if(block instanceof BlockFallable){
    var q=new Pos(p.x,p.y-1,p.z,0);sides.add(q);var down=raw(db,opts,cache,q,all).toBlock();
    boolean fall=down.isAir()||down instanceof BlockFire||down instanceof BlockLiquid;
    if(down instanceof BlockBubbleColumn){var q1=new Pos(q.x,q.y,q.z,1);sides.add(q1);fall=raw(db,opts,cache,q1,all).toBlock() instanceof BlockLiquid;}
    potential=fall?"gravity_initial_fall":"gravity_initial_supported";
    if(fall){
     var column=new TreeMap<String,Integer>();int y=p.y-1;boolean stop=false;
     for(;y>=-64;y--){var columnState=raw(db,opts,cache,new Pos(p.x,y,p.z,0),all);column.merge(columnState.getIdentifier(),1,Integer::sum);var below=columnState.toBlock();if(!below.isAir()&&!(below instanceof BlockLiquid)&&!(below instanceof BlockFire)){stop=true;break;}}
     must(stop,"no support in exact scoped vertical column "+p);var adjacent=new TreeMap<String,Integer>();
     for(var f:BlockFace.getValues()){int yy=y+1+f.getYOffset();if(yy>=-64&&yy<=319){var neighborState=raw(db,opts,cache,new Pos(p.x+f.getXOffset(),yy,p.z+f.getZOffset(),0),all);adjacent.merge(neighborState.getIdentifier(),1,Integer::sum);}}
     System.out.printf("INITIAL_GRAVEL_COLUMN %d,%d,%d supportY=%d candidateLandingY=%d initialColumn=%s landingNeighbors=%s (not effect prediction)%n",p.x,p.y,p.z,y,y+1,column,adjacent);
    }
   }else if(block instanceof BlockFlowingWater)potential="water_schedule";
   count.merge(potential,1,Integer::sum);
   String base=p.x+"\t"+p.y+"\t"+p.z+"\t"+state.getIdentifier()+"\t"+depth+"\t"+potential;
   if(sides.isEmpty()){rows.add(base+"\t-\t-\t-\t-\t-\t-");continue;}
   for(var q:sides){String role=effect.contains(ChunkPos.fromBlock(q.x,q.z))?"effect":"exterior";count.merge("conditional_read_"+role,1,Integer::sum);rows.add(base+"\t"+q.x+"\t"+q.y+"\t"+q.z+"\t"+q.layer+"\t"+role+"\t"+raw(db,opts,cache,q,all).getIdentifier());}
  }
  Files.write(output,rows,StandardOpenOption.CREATE_NEW);System.out.println("STRICT_INITIAL_MIXED_FOOTPRINT "+count+" rows="+(rows.size()-1)+" no effects/prediction");
 }
 private static BlockState raw(DB db,ReadOptions opts,Map<String,ChunkSection> cache,Pos p,Set<ChunkPos> all)throws Exception{
  must(p.y>=-64&&p.y<=319,"initial callback read outside scoped dimension "+p);var chunk=ChunkPos.fromBlock(p.x,p.z);must(all.contains(chunk),"initial callback read escaped stored envelope "+p);
  int x=chunk.x(),z=chunk.z(),sy=p.y>>4;must(db.get(LevelDBKeyUtil.VERSION.getKey(x,z),opts)!=null&&db.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(x,z),opts)!=null,"initial read lacks stored native physical chunk "+chunk);
  String k=x+","+z+","+sy;var section=cache.get(k);if(section==null&&!cache.containsKey(k)){byte[] bytes=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,sy),opts);section=bytes==null?null:VerifySmokePersistence.decodePhysicalSection(bytes,sy);cache.put(k,section);}
  return section==null?BlockAir.STATE:section.getBlockState(p.x&15,p.y&15,p.z&15,p.layer);
 }

}
