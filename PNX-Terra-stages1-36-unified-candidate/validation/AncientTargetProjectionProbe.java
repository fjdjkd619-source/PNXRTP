package org.powernukkitx.terra.probe;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.object.structures.StructureHelper;
import org.powernukkitx.level.generator.object.structures.jigsaw.Beardifier;
import org.powernukkitx.level.generator.object.structures.jigsaw.ancientcity.AncientCityStructure;
import org.powernukkitx.level.generator.populator.normal.AncientCityPopulator;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockDeepslate;
import org.powernukkitx.math.BlockVector3;
import org.powernukkitx.plugin.PluginBase;
import java.util.*;
public final class AncientTargetProjectionProbe extends PluginBase {
 static void require(boolean test,String m){if(!test)throw new IllegalStateException(m);}
 static final class City extends AncientCityStructure {
  StructureHelper target(Level l,PreparedPlan p,int x,int z){return prepareTargetBlocks(l,p,x,z);}
  List<Beardifier.TerrainAdaptationPiece> terrain(PreparedPlan p){return preparedTerrainAdaptation(p);}
 }
 // Deterministic isolated mock terrain admission; no reads or writes to the actual live world.
 static Beardifier.ColumnProcessor processor(long[] count){
  return (h,b,x,y,z,c)->{
   count[0]++;var o=h.getOrigin();
   if(c<-.15)h.setBlockStateAt(x-o.getX(),y-o.getY(),z-o.getZ(),BlockAir.STATE);
   else if(c>.15&&((x*31L+z*17L+y)&3)==0)h.setBlockStateAt(x-o.getX(),y-o.getY(),z-o.getZ(),BlockDeepslate.PROPERTIES.getDefaultState());
  };
 }
 static Map<Long,Map<BlockVector3,Integer>> map(StructureHelper h,int cx,int cz,boolean all){
  var m=new HashMap<Long,Map<BlockVector3,Integer>>();for(var b:h.getBlocks()){
   if(!all)require(b.getChunkX()==cx&&b.getChunkZ()==cz,"foreign target write");
   m.computeIfAbsent(Level.chunkHash(b.getChunkX(),b.getChunkZ()),unused->new HashMap<>()).put(b.asBlockVector3(),b.getBlockState().blockStateHash());
  }return m;
 }
 @Override public void onEnable(){try{
  Level l=getServer().getDefaultLevel();require(l.getSeed()==20261228L,"seed mismatch");
  int ox=-280,oz=226,y=-51;var city=new City();var origin=new BlockVector3(ox<<4,y,oz<<4);
  var old=new StructureHelper(l,origin);var bounds=city.collectPieceBounds(old,AncientCityPopulator.PLACEMENT.createPostSpreadRandom(l.getSeed(),ox,oz));
  var plan=AncientCityPopulator.preparedPlan(l,l.getGenerator(),ox,oz);require(plan.pieceCount()==bounds.size(),"different counts");
  var terrain=city.terrain(plan);var oldTerrain=terrain.stream().map(a->new Beardifier.TerrainAdaptationPiece(a.boundingBox().moved(-origin.getX(),-origin.getY(),-origin.getZ()),a.groundY()-origin.getY())).toList();
  long[] complete={0};Beardifier.applyBeardBox(old,oldTerrain,processor(complete));var ref=map(old,0,0,true);
  int cells=0,projections=0,marginOnly=0,extent=0;long clippedCalls=0;
  for(var entry:ref.entrySet()){
   int tx=Level.getHashX(entry.getKey()),tz=Level.getHashZ(entry.getKey());extent=Math.max(extent,Math.max(Math.abs(tx-ox),Math.abs(tz-oz)));
   require(l.getChunkIfLoaded(tx,tz)==null,"target loaded before detached projection");
   require(plan.touchesTarget(tx,tz,Beardifier.KERNEL_RADIUS),"target envelope omitted");
   var target=city.target(l,plan,tx,tz);if(target.getBlocks().isEmpty())marginOnly++;
   if ((tx!=ox||tz!=oz)&&target.getBlocks().stream().anyMatch(b->b instanceof org.powernukkitx.block.BlockChest)) {
    target.getBlocks().stream().filter(b->b instanceof org.powernukkitx.block.BlockChest).limit(2).forEach(b->System.out.printf("ANCIENT_NATIVE_CHEST_WITNESS target=%d,%d cell=%d,%d,%d sourceOrigin=%d,%d%n",tx,tz,b.getFloorX(),b.getFloorY(),b.getFloorZ(),ox,oz));
   }
   long[] count={0};Beardifier.applyBeardBoxTarget(target,terrain,processor(count),tx,tz);clippedCalls+=count[0];
   var actual=map(target,tx,tz,false).getOrDefault(entry.getKey(),Map.of());require(actual.equals(entry.getValue()),"ancient cell mismatch "+tx+","+tz+" expected "+entry.getValue().size()+" actual "+actual.size());
   require(l.getChunkIfLoaded(tx,tz)==null,"detached target projection loaded world");
   cells+=actual.size();projections++;
  }
  require(extent<=10,"native search radius truncates sampled envelope");
  System.out.printf("ANCIENT_ADAPTATION_EXACT pieces=%d targetChunks=%d marginOnly=%d cells=%d fullCallbacks=%d clippedCallbacks=%d maxOriginChunkDistance=%d detached=true%n",bounds.size(),projections,marginOnly,cells,complete[0],clippedCalls,extent);
 }catch(Throwable e){e.printStackTrace();throw new IllegalStateException(e);}}
}
