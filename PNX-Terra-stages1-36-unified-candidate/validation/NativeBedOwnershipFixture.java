package org.powernukkitx.terra.validation;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.terra.*;
import org.powernukkitx.terra.delegate.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import org.powernukkitx.terra.crosschunk.finalize.*;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog;
import org.powernukkitx.math.BlockVector3;
import org.powernukkitx.block.BlockBed;
import org.powernukkitx.blockentity.BlockEntityBed;
/** Never install on a live world. Two process loopback/flat, one selected audited root.
 * This is not a full demand closure, player login, or multi-root pair collision proof. */
public final class NativeBedOwnershipFixture extends PluginBase{
 static final String WORLD="bounded-bandit-native-flat-fixture",ID="fantasy_bandit_den", PRIOR="13300b3109d1e15ed8ba33c117bce113d0034705284800c1048175303e24cb0b", COAST="6c622a74684d409c5c74ab5bc905cc6f7ed1487fcc46d4e8641d90532b26c3b1";
 static final int X=15,Y=96,Z=-16;
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void scope(boolean b,String m){check(b,"scope "+m);}
 static IChunk loaded(Level l,ChunkPos p){IChunk c=l.getChunkIfLoaded(p.x(),p.z());check(c!=null&&c.isLoaded()&&c.isInitiated()&&c.getGenerationState()==ChunkGenerationState.COMPLETE,"not fully loaded "+p);return c;}
 @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,this::start,6);}
 void start(){
  try{
   var d=Path.of(".").toRealPath();check(Files.readString(d.resolve(".r16-private-bed-fixture")).equals(d+"\n"),"marker");
   check(getServer().getIp().equals("127.0.0.1")&&getServer().hasWhitelist()&&getServer().getOnlinePlayers().isEmpty(),"not loopback-only");
   boolean write=switch(Files.readString(d.resolve(".r16-private-bed-phase")).trim()){case "write"->true;case "verify"->false;default->throw new AssertionError("phase");};
   Level l=getServer().getDefaultLevel();check(l!=null&&l.getSeed()==20261227&&l.getGenerator().getClass().getName().toLowerCase(Locale.ROOT).contains("flat"),"non-fixture world");
   String tree=Files.readString(d.resolve(".r16-private-bed-pack")).trim();
   check(Set.of(PRIOR,COAST).contains(tree)&&("archive-sha256:"+tree).equals(OrigenBoundsCatalog.class.getField("PACK_SOURCE").get(null)),"wrong candidate catalog");
   var fs=new ArrayList<CompletableFuture<IChunk>>();for(int x=-1;x<=1;x++)for(int z=-2;z<=-1;z++)fs.add(l.requestChunkGenerationToState(x,z,ChunkGenerationState.COMPLETE));
   fs.add(l.requestChunkGenerationToState(4,-2,ChunkGenerationState.COMPLETE));
   CompletableFuture.allOf(fs.toArray(CompletableFuture<?>[]::new)).whenComplete((ok,err)->getServer().getScheduler().scheduleTask(this,()->{
    try{if(err!=null)throw new AssertionError(err);check(getServer().isPrimaryThread()&&getServer().getOnlinePlayers().isEmpty(),"not isolated owner thread");run(l,d,write);}
    catch(Throwable t){getLogger().error("NATIVE_BED_FIXTURE_FAIL",t);}
   }));
  }catch(Throwable t){getLogger().error("NATIVE_BED_FIXTURE_FAIL",t);}
 }
 static void lifecycle(Level l,TerraGenerator gen,Path wal)throws Exception{
  var h=PNXPlatform.getInstance().getWorldHandle();String prop="minecraft:bed[direction=3,head_piece_bit=false,occupied_bit=false]";
  var red=h.createBlockState(prop+"{color:14b}");var plain=h.createBlockState(prop);var blue=h.createBlockState(prop+"{color:11b}");var stone=h.createBlockState("minecraft:stone");
  var origin=Vector3Int.of(69,Y,-20);var a=new ChunkPos(4,-2);var f=Rotation.NONE;
  try(var j=new PlacementJournal(wal);var scheduler=new CrossChunkDependencyScheduler(WORLD,j);var anchor=scheduler.openAnchor(a)){
   var v=new PNXServerWorld(gen,l,anchor,WORLD);
   try(var root=v.beginPlacement("fixture",ID,origin,f)){
    scope(root.accepted(),"root rejected");
    for(int col=69;col<=74;col++)v.setBlockState(col,Y,-20,red,false);
    v.setBlockState(69,Y,-20,stone,false);v.setBlockState(69,Y,-20,plain,false);
    try(var child=v.beginNestedPlacement(ID)){scope(child.accepted(),"abort child");v.setBlockState(70,Y,-20,stone,false);v.setBlockState(70,Y,-20,plain,false);child.abort();}
    try(var child=v.beginNestedPlacement(ID)){scope(child.accepted(),"commit child");v.setBlockState(71,Y,-20,stone,false);v.setBlockState(71,Y,-20,plain,false);scope(child.commit(),"commit A B A");}
    try(var child=v.beginNestedPlacement(ID)){v.setBlockState(72,Y,-20,stone,false);scope(child.commit(),"remove red");}
    try(var child=v.beginNestedPlacement(ID)){v.setBlockState(72,Y,-20,blue,false);scope(child.commit(),"replace blue");}
    v.setBlockState(73,Y,-20,h.createBlockState("minecraft:bed[direction=0,head_piece_bit=false,occupied_bit=false]"),false);
    try(var first=v.beginNestedPlacement(ID)){try(var deeper=v.beginNestedPlacement(ID)){v.setBlockState(74,Y,-20,stone,false);scope(deeper.commit(),"grandchild");}v.setBlockState(74,Y,-20,plain,false);scope(first.commit(),"grandparent");}
    scope(root.commit(),"final commit");
   }
   anchor.finishPopulation();var rows=j.placementsFor(a);check(rows.size()==1,"lifecycle journal");var colors=new TreeMap<Integer,Integer>();
   for(var i:rows.getFirst().blockEntities())colors.put(i.x(),(int)PnxBlockEntityNbtCodec.fromIntent(i).getByte("color"));
   check(colors.equals(Map.of(69,0,70,14,71,0,72,11,73,14,74,0)),"REAL_SCOPE_COLORS "+colors);
   System.out.println("REAL_STAGED_TILE_LIFECYCLE_PASS "+colors);
  }
 }
 static void expectIO(String needle,Checked op)throws Exception{try{op.run();throw new AssertionError("expected refusal "+needle);}catch(java.io.IOException refused){check(refused.toString().contains(needle),"wrong refusal "+refused);}}
 interface Checked{void run()throws Exception;}
 static void preexisting(Level l)throws Exception{
  var cp=new ChunkPos(4,-2);var c=loaded(l,cp);var pos=new PlacementProjection.Position(77,Y,-19,0);var q=new BlockVector3(77,Y,-19);
  var nativeBed=BlockBed.PROPERTIES.getDefaultState();var stone=org.powernukkitx.block.BlockStone.PROPERTIES.getDefaultState();
  c.setBlockState(77&15,Y,-19&15,nativeBed);
  var white=org.powernukkitx.blockentity.BlockEntity.createBlockEntity("Bed",c,new org.powernukkitx.nbt.tag.CompoundTag().putString("id","Bed").putInt("x",77).putInt("y",Y).putInt("z",-19).putByte("color",(byte)0));
  check(white instanceof BlockEntityBed b&&b.color==0&&l.getBlockEntity(q)==white,"could not create fixture representative existing white bed");
  var blockWinners=new TreeMap<PlacementProjection.Position,PlacementProjection.Winner>();blockWinners.put(pos,new PlacementProjection.Winner("fixture",new BlockWrite(77,Y,-19,0,PnxBlockStateCodec.encode(stone))));
  expectIO("incompatible with winning base",()->new PnxChunkHandle(c).applyProjection(blockWinners));
  check(c.getBlockState(77&15,Y,-19&15,0).equals(nativeBed)&&l.getBlockEntity(q)==white,"original tile/base changed after refusal");
  var aux=new TreeMap<PlacementProjection.Position,PlacementProjection.EntityWinner>();aux.put(pos,new PlacementProjection.EntityWinner("fixture",PnxBlockEntityNbtCodec.toIntent(77,Y,-19,"Bed",new org.powernukkitx.nbt.tag.CompoundTag().putByte("color",(byte)14))));
  expectIO("Existing BlockEntity differs",()->PnxBlockEntityIntentApplier.apply(c,aux));
  check(((BlockEntityBed)white).color==0&&white.getNbt().getByte("color")==0&&l.getBlockEntity(q)==white,"foreign white bed recolored");
  var p2=new PlacementProjection.Position(78,Y,-19,0);var q2=new BlockVector3(78,Y,-19);c.setBlockState(78&15,Y,-19&15,stone);
  var only=new TreeMap<PlacementProjection.Position,PlacementProjection.EntityWinner>();only.put(p2,new PlacementProjection.EntityWinner("independent",PnxBlockEntityNbtCodec.toIntent(78,Y,-19,"Bed",new org.powernukkitx.nbt.tag.CompoundTag().putByte("color",(byte)14))));
  expectIO("cannot host Bed",()->PnxBlockEntityIntentApplier.apply(c,only));check(l.getBlockEntity(q2)==null,"orphan created on stone");
  c.setBlockState(78&15,Y,-19&15,nativeBed);var batch=PnxBlockEntityIntentApplier.apply(c,only);check(l.getBlockEntity(q2) instanceof BlockEntityBed b&&b.color==14,"independent valid tile mutation lost");
  PnxBlockEntityIntentApplier.rollback(batch);check(l.getBlockEntity(q2)==null&&l.getBlockEntity(q)==white,"rollback touched preexisting tile");
  System.out.println("NATIVE_EXISTING_TILE_REFUSALS_PASS count=3 auxCompatible=true rollback=true untouchedWhite=true");
 }
 void run(Level l,Path root,boolean write)throws Exception{
  var dir=root.resolve("isolated-placement");if(write)Files.createDirectory(dir);
  var wal=dir.resolve("bandit.wal");check(Files.exists(wal)!=write,"WAL mode");
  var gen=new TerraGenerator(l.getDimensionData(),Map.of("pack","overworld"));gen.setLevel(l);
  check(gen.dependencyReach()==256&&gen.getConfigPack().getStages().size()==13,"catalog not constrained");
  if(write){lifecycle(l,gen,dir.resolve("scopes.wal"));preexisting(l);}
  var origin=Vector3Int.of(X,Y,Z);var a=ChunkPos.fromBlock(X,Z);
  try(var j=new PlacementJournal(wal)){
   if(write)try(var sched=new CrossChunkDependencyScheduler(WORLD,j);var an=sched.openAnchor(a)){
    var v=new PNXServerWorld(gen,l,an,WORLD);var p=new PNXProtoWorld(v,a.x(),a.z());
    try(var t=p.beginPlacement("bounded_fixture",ID,origin,Rotation.NONE)){
     check(t.accepted(),"real guard rejected");check(gen.getConfigPack().getRegistry(Structure.class).getByID(ID).orElseThrow().generate(origin,p,new Random(l.getSeed()),Rotation.NONE),"actual compiled rejected");check(t.commit(),"guard commit");
    }
    v.apply(loaded(l,a));an.finishPopulation();
    for(var i:j.placementsFor(a).getFirst().blockEntities())if(i.type().equals("Bed"))check(l.getBlockEntity(new BlockVector3(i.x(),i.y(),i.z()))==null,"premature default tile");
   }
   var rows=j.placementsFor(a);check(j.isAnchorCompleted(WORLD,a)&&rows.size()==1,"missing selected root");var rec=rows.getFirst();
   check(rec.targetChunks().size()==6&&rec.writes().size()==3808,"unexpected native writes/targets "+rec.writes().size()+"/"+rec.targetChunks());
   if(write){
    var c=new ChunkFinalizationCoordinator<PnxChunkHandle>(WORLD,j,Runnable::run);
    for(var t:rec.targetChunks()){
     var digest=c.projectForLighting(t,()->new PnxChunkHandle(loaded(l,t)));
     var handle=new PnxChunkHandle(loaded(l,t));var prepared=c.prepareProjected(t,()->handle,digest).join();
     check(!prepared.alreadyApplied(),"not fresh");c.persist(prepared,()->handle);
    }
   }
   for(var t:rec.targetChunks())check(j.isChunkApplied(WORLD,t,j.placementDigestFor(t)),"missing ACK "+t);
   int n=0,feet=0,crossed=0;
   for(var b:rec.writes()){
    var c=loaded(l,b.chunk());var s=c.getBlockState(b.x()&15,b.y(),b.z()&15,b.layer());
    check(s.equals(PnxBlockStateCodec.decode(b.canonicalState())),"physical final write "+b.x()+","+b.y()+","+b.z());
   }
   for(var i:rec.blockEntities()){
    if(!i.type().equals("Bed"))continue;n++;var pos=new BlockVector3(i.x(),i.y(),i.z());var ent=l.getBlockEntity(pos);
    check(ent instanceof BlockEntityBed b&&b.color==14&&b.getNbt().getByte("color")==14&&b.getSpawnCompound().getByte("color")==14,"not red typed native tile "+pos);
    check(PnxBlockEntityNbtCodec.fromIntent(i).getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG).equals(ent.getNbt().getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG)),"native tile hash");
    var block=(BlockBed)loaded(l,ChunkPos.fromBlock(i.x(),i.z())).getBlockState(i.x()&15,i.y(),i.z()&15,0).toBlock();if(!block.isHeadPiece()){
     feet++;var dirn=block.getBlockFace();int hx=i.x()+dirn.getXOffset(),hz=i.z()+dirn.getZOffset();
     var c=loaded(l,ChunkPos.fromBlock(hx,hz));check(c.getBlockState(hx&15,i.y(),hz&15,0).toBlock() instanceof BlockBed head&&head.isHeadPiece()&&head.getBlockFace()==dirn&&l.getBlockEntity(new BlockVector3(hx,i.y(),hz)) instanceof BlockEntityBed h&&h.color==14,"unpaired counterpart");
     if((hx>>4)!=(i.x()>>4)||(hz>>4)!=(i.z()>>4))crossed++;
    }
   }
   check(n==20&&feet==10&&crossed==2,"pairs "+n+"/"+feet+"/"+crossed);
   getLogger().info("NATIVE_BED_FIXTURE_PASS phase="+(write?"write":"verify")+" writes=3808 acks=6 redTiles=20 pairs=10 crossChunkPairs=2 color=14 liveClients=0");
  }
 }
}
