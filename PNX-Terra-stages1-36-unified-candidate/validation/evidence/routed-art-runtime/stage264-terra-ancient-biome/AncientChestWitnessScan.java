package org.powernukkitx.terra.probe;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.object.structures.StructureHelper;
import org.powernukkitx.level.generator.object.structures.jigsaw.ancientcity.AncientCityStructure;
import org.powernukkitx.level.generator.populator.normal.AncientCityPopulator;
import org.powernukkitx.plugin.PluginBase;
import java.util.*;
public final class AncientChestWitnessScan extends PluginBase {
 static final class City extends AncientCityStructure {StructureHelper target(Level l,PreparedPlan p,int x,int z){return prepareTargetBlocks(l,p,x,z);}}
 @Override public void onEnable(){var l=getServer().getDefaultLevel();int ox=-42,oz=-66;var city=new City();var plan=AncientCityPopulator.preparedPlan(l,l.getGenerator(),ox,oz);int n=0;
  for(int tx=ox-9;tx<=ox+9;tx++)for(int tz=oz-9;tz<=oz+9;tz++){
   if(!plan.touchesTarget(tx,tz,0)||tx==ox&&tz==oz)continue;
   for(var b:city.target(l,plan,tx,tz).getBlocks())if(b instanceof org.powernukkitx.block.BlockChest){System.out.printf("TERRA_ANCIENT_DETACHED_CHEST origin=%d,%d target=%d,%d cell=%d,%d,%d%n",ox,oz,tx,tz,b.getFloorX(),b.getFloorY(),b.getFloorZ());n++;}
  }
  if(n==0)throw new IllegalStateException("no detached native chest");
  System.out.printf("TERRA_ANCIENT_DETACHED_CHEST_OK pieces=%d chestCandidates=%d%n",plan.pieceCount(),n);
 }
}
