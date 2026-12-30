package org.powernukkitx.terra.probe;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.object.structures.StructureHelper;
import org.powernukkitx.level.generator.object.structures.jigsaw.trialchambers.TrialChambersStructure;
import org.powernukkitx.level.generator.populator.normal.TrialChambersPopulator;
import org.powernukkitx.math.BlockVector3;
import org.powernukkitx.utils.random.Xoroshiro128;
import org.powernukkitx.plugin.PluginBase;
import java.util.*;
public final class NativeTrialProjectionProbe extends PluginBase {
 static void require(boolean test,String message){if(!test)throw new IllegalStateException(message);}
 @Override public void onEnable(){try{
  Level l=getServer().getDefaultLevel();require(l.getSeed()==20261228L,"seed mismatch");
  int ox=-31,oz=218,cx=-30,cz=223;
  var trial=new TrialChambersStructure();
  var m=TrialChambersPopulator.class.getDeclaredMethod("createStructureRandom",long.class,int.class,int.class);m.setAccessible(true);
  var y=TrialChambersPopulator.class.getDeclaredMethod("getGenerationY",org.powernukkitx.utils.random.RandomSourceProvider.class);y.setAccessible(true);
  Xoroshiro128 rnd=(Xoroshiro128)m.invoke(null,l.getSeed(),ox,oz);int oy=(int)y.invoke(null,rnd);
  var old=new StructureHelper(l,new BlockVector3(ox<<4,oy,oz<<4));
  require(l.getChunkIfLoaded(cx,cz)==null,"target already loaded");
  var bounds=trial.collectPieceBounds(old,rnd);
  var plan=TrialChambersPopulator.preparedPlan(l,l.getGenerator(),ox,oz);
  require(plan.pieceCount()==bounds.size(),"different counts");
  var planBounds=plan.bounds();for(int i=0;i<bounds.size();i++){var a=bounds.get(i);var b=planBounds.get(i);require(a.x0==b.x0&&a.y0==b.y0&&a.z0==b.z0&&a.x1==b.x1&&a.y1==b.y1&&a.z1==b.z1,"different bounding box "+i);}
  HashMap<Long,HashMap<BlockVector3,Integer>> ref=new HashMap<>();
  for(var b:old.getBlocks())ref.computeIfAbsent(Level.chunkHash(b.getChunkX(),b.getChunkZ()),unused->new HashMap<>()).put(b.asBlockVector3(),b.getBlockState().blockStateHash());
  int cells=0,projections=0,actors=0;
  for(var entry:ref.entrySet()){
   int tx=Level.getHashX(entry.getKey()),tz=Level.getHashZ(entry.getKey());
   var actual=trial.prepareTrialTarget(l,plan,tx,tz);
   HashMap<BlockVector3,Integer> observed=new HashMap<>();
   for(var b:actual.getBlocks()){require(b.getChunkX()==tx&&b.getChunkZ()==tz,"foreign write");observed.put(b.asBlockVector3(),b.getBlockState().blockStateHash());}
   require(observed.equals(entry.getValue()),"cell mismatch target "+tx+","+tz+" expected "+entry.getValue().size()+" actual "+observed.size());
   cells+=observed.size();projections++;
   if(tx==cx&&tz==cz){
    var vault=actual.getBlocks().stream().filter(b->b.getFloorX()==-472&&b.getFloorY()==-28&&b.getFloorZ()==3571).findFirst().orElseThrow();
    require(vault.getId().equals("minecraft:vault"),"reference vault missing");
    actors=(int)actual.getBlocks().stream().filter(b->b instanceof org.powernukkitx.block.BlockEntityHolder<?>).count();
    System.out.println("TRIAL_TARGET_VAULT_EXACT "+vault.getId()+" actorBlocks="+actors+" localHooks="+actual.getHooks().size());
   }
  }
  require(l.getChunkIfLoaded(cx,cz)==null,"detached plan loaded target");
  System.out.println("TRIAL_PROJECTION_ALL_PASS pieces="+bounds.size()+" targets="+projections+" cells="+cells+" exact=true detached=true");
 }catch(Throwable e){e.printStackTrace();throw new IllegalStateException(e);}}
}
