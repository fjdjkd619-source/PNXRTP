package org.powernukkitx.terra;
import org.powernukkitx.level.biome.BiomeID;
import org.powernukkitx.level.generator.biome.BiomePicker;
import org.powernukkitx.level.generator.biome.result.BiomeResult;
import org.powernukkitx.level.generator.populator.normal.AncientCityPopulator;
import org.powernukkitx.utils.random.NukkitRandom;
import org.powernukkitx.utils.random.Xoroshiro128;
import org.powernukkitx.registry.Registries;
import java.util.*;
public final class NativeTerraAncientOriginScan{
 static final class Result extends BiomeResult {Result(int n){super(n);}}
 public static void main(String[] args)throws Exception{
  Registries.BLOCK.init();Registries.BIOME.init();var p=PNXPlatform.getInstance();var pack=p.getConfigRegistry().entries().iterator().next();var provider=pack.getBiomeProvider();
  long seed=20261228L;var picker=new BiomePicker<Result>(new NukkitRandom(seed)){
   @Override public Result pick(int x,int y,int z){return new Result((Integer)provider.getBiome(x,y,z,seed).getPlatformBiome().getHandle());}
  };
  var old=provider.getBiome((-280<<4)+7,-27,(226<<4)+7,seed);
  System.out.printf("OLD_VANILLA_WITNESS actualTerraBiome=%s id=%d selected=%s%n",old.getID(),(Integer)old.getPlatformBiome().getHandle(),
      AncientCityPopulator.PLACEMENT.canGenerate(seed,new Xoroshiro128(seed),-280,226,picker));
  int found=0,checked=0;var r=new Xoroshiro128(seed);
  outer:for(int radius=32;radius<=1024;radius+=32)for(int x=-radius;x<=radius;x++)for(int z=-radius;z<=radius;z++){
   if(Math.max(Math.abs(x),Math.abs(z))<radius-31||!AncientCityPopulator.PLACEMENT.isCandidateChunk(seed,x,z))continue;
   checked++;if(!AncientCityPopulator.PLACEMENT.canGenerate(seed,r,x,z,picker))continue;
   var biome=provider.getBiome((x<<4)+7,-27,(z<<4)+7,seed);if((Integer)biome.getPlatformBiome().getHandle()!=BiomeID.DEEP_DARK)throw new AssertionError("incorrect actual biome");
   System.out.printf("NATIVE_TERRA_ANCIENT_CANDIDATE seed=%d origin=%d,%d nativeBiome=%s id=%d%n",seed,x,z,biome.getID(),BiomeID.DEEP_DARK);if(++found==5)break outer;
  }
  System.out.println("TERRA_CUSTOM_ANCIENT_BIOME_SCAN checkedSpreadCandidates="+checked+" valid="+found);
  if(found==0)throw new AssertionError("no actual Terra ancient city origin");
 }
}
