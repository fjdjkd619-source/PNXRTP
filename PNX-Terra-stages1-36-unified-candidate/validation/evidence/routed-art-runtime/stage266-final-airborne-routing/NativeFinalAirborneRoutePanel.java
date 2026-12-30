package org.powernukkitx.terra;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.util.MathUtil;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.chunk.generation.util.Column;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import java.lang.reflect.Proxy;
import java.lang.reflect.InvocationHandler;
import java.nio.file.*;
import java.util.*;
public final class NativeFinalAirborneRoutePanel {
 record Route(String root,String feature,int altitude,Set<String> biomes,int writes,int actors){}
 static void must(boolean v,String m){if(!v)throw new IllegalStateException(m);}
 static WritableWorld proxy(com.dfsek.terra.api.config.ConfigPack pack,com.dfsek.terra.api.world.biome.generation.BiomeProvider provider,
     NativeAuthorNaturalSitePanel.Terrain terrain,long seed,BlockState stone,boolean hostile,int[] count){
  return (WritableWorld)Proxy.newProxyInstance(NativeFinalAirborneRoutePanel.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,a)->{
   if(m.isDefault())return InvocationHandler.invokeDefault(o,m,a);
   return switch(m.getName()){
    case "getSeed"->seed;case "getPack"->pack;case "getBiomeProvider"->provider;
    case "getMinHeight"->NativeTidalTerrain.LOW;case "getMaxHeight"->NativeTidalTerrain.MAX;
    case "getBlockState"->{int bx=(int)a[0],by=(int)a[1],bz=(int)a[2];count[0]++;yield hostile?stone:terrain.at(bx,by,bz);}
    case "setBlockState"->{int bx=(int)a[0],by=(int)a[1],bz=(int)a[2];must(!hostile&&terrain.at(bx,by,bz).isAir(),"floating placement touched nonempty native terrain");must(!(boolean)a[4],"unexpected native physics flag");count[1]++;if(a[3] instanceof PNXBlockEntityState)count[2]++;yield null;}
    default->throw new IllegalStateException("unknown native world method "+m.getName());};
  });
 }
 @SuppressWarnings({"rawtypes","unchecked"}) public static void main(String[] args)throws Exception{
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();must(packs.size()==1,"one pack");var pack=packs.iterator().next();
  var stage=pack.getStages().stream().filter(v->v instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();
  var fk=stage.getClass().getDeclaredField("biomeFeaturesKey");fk.setAccessible(true);var key=(PropertyKey)fk.get(stage);
  var resolutionField=stage.getClass().getDeclaredField("resolution");resolutionField.setAccessible(true);int resolution=(int)resolutionField.get(stage);
  var blendField=stage.getClass().getDeclaredField("doBlending");blendField.setAccessible(true);must(!(boolean)blendField.get(stage)&&resolution==4,"actual structure stage changed");
  var provider=pack.getBiomeProvider();var generator=pack.getGeneratorProvider().newInstance(pack);var bh=platform.getWorldHandle();var air=bh.air();var stone=bh.createBlockState("minecraft:stone");
  var reg=pack.getRegistry(Feature.class);var expected=new HashMap<String,int[]>();
  for(String row:Files.readAllLines(Path.of(args[0])).subList(1,Files.readAllLines(Path.of(args[0])).size())){var s=row.split("\t");expected.put(s[0],new int[]{Integer.parseInt(s[4]),Integer.parseInt(s[5])});}
  var routes=new ArrayList<Route>();var elevations=Map.of("zephyrglass_sky_cloister",244,"aurewind_skyport",253,"nimbus_hollow_flying_district",248,"starvine_hanging_vineyard",261);
  for(var e:new TreeMap<>(elevations).entrySet()){String root="fantasy_r16_author_"+e.getKey(),feature="R16_AUTHOR_"+e.getKey().toUpperCase(Locale.ROOT);var c=expected.get(root);must(c!=null,"missing geometry");routes.add(new Route(root,feature,e.getValue(),e.getKey().equals("zephyrglass_sky_cloister")?Set.of("SKYFALL_MEADOW","CRYSTAL_HIGHLANDS","CLOUD_FOREST"):Set.of("SKYFALL_MEADOW","CLOUD_FOREST"),c[0],c[1]));}
  if(args.length==3)routes.removeIf(r->!r.root().endsWith(args[2]));must(!routes.isEmpty(),"requested floating witness missing");
  var done=new HashSet<String>();var attempts=new HashMap<String,Integer>();long grid=0,biomeChecks=0,terrainChunks=0;int accepts=0;
  try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW)){
   out.write("root\tseed\tx\ty\tz\tbiome\tverdict\treads\twrites\tactors\tnativeChunks\n");
   outer:for(long seed:new long[]{20261228,20261227,314159265,-15371,0,1,-1,20261229,Long.MIN_VALUE,Long.MAX_VALUE}){
    for(int cx=-64;cx<64;cx++)for(int cz=-64;cz<64;cz++){
     if(done.size()==routes.size())break outer;var rnd=new Random((MathUtil.murmur64(MathUtil.squash(cx,cz))^seed)+59317);int x=cx*256+rnd.nextInt(32),z=cz*256+rnd.nextInt(32);grid++;
     for(Route r:routes){
      if(done.contains(r.root())||attempts.getOrDefault(r.root(),0)>=6)continue;var feature=reg.getByID(r.feature()).orElseThrow();if(!feature.getDistributor().matches(x,z,seed))continue;
      int qx=Math.floorDiv(x,resolution)*resolution,qz=Math.floorDiv(z,resolution)*resolution;
      var actualBiome=provider.getBiome(qx,r.altitude(),qz,seed);String biome=actualBiome.getID();biomeChecks++;if(!r.biomes().contains(biome))continue;
      var props=actualBiome.getContext().get(key);var actual=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);boolean attached=false;
      for(var entry:actual.entrySet())if(((StringIdentifiable)entry.getKey()).getID().equals("structures"))
       for(var f:(List<?>)entry.getValue())if(((Feature)f).getID().equals(r.feature()))attached=true;
      must(attached,"actual candidate biome does not contain selected root");
      final int[] range={Integer.MIN_VALUE,Integer.MIN_VALUE};
      provider.getColumn(qx,qz,new NativeTidalTerrain.World(seed)).forRanges(resolution,(lo,hi,b)->{if(lo<=r.altitude()&&hi>r.altitude()&&b.getID().equals(biome)){range[0]=lo;range[1]=hi;}});
      if(range[0]==Integer.MIN_VALUE)continue;
      attempts.merge(r.root(),1,Integer::sum);var terrain=new NativeAuthorNaturalSitePanel.Terrain(seed,generator,provider,air);int[] c={0,0,0};var world=proxy(pack,provider,terrain,seed,stone,false,c);
      var ys=new ArrayList<Integer>();feature.getLocator().getSuitableCoordinates(new Column<>(x,z,world).clamp(range[0],range[1])).forEach(ys::add);
      must(ys.size()<=1,"multiple fixed altitude locator solutions");String verdict;
      if(ys.isEmpty()){verdict="locator-refused";}else{
       must(ys.getFirst()==r.altitude(),"wrong fixed altitude "+ys);
       Structure script=feature.getStructure(world,x,r.altitude(),z);
       boolean ok=script.generate(Vector3Int.of(x,r.altitude(),z),world,new Random(seed^x^z),Rotation.NONE);
       if(ok){must(c[1]==r.writes()&&c[2]==r.actors(),"actual geometry/actor count changed "+r.root());var negative=new int[3];boolean bad=script.generate(Vector3Int.of(x,r.altitude(),z),proxy(pack,provider,terrain,seed,stone,true,negative),new Random(seed),Rotation.NONE);must(!bad&&negative[1]==0&&negative[2]==0,"hostile terrain wrote");verdict="exact-airborne-guard-accepted";done.add(r.root());accepts++;}
       else{must(c[1]==0&&c[2]==0,"partial writes on unsuitable terrain");verdict="guard-refused-no-writes";}
      }
      terrainChunks+=terrain.generated;out.write(String.join("\t",r.root(),""+seed,""+x,""+r.altitude(),""+z,biome,verdict,""+c[0],""+c[1],""+c[2],""+terrain.generated)+"\n");out.flush();
      System.out.println("AIRBORNE_NATIVE_SITE "+r.root()+" "+verdict+" at "+x+","+r.altitude()+","+z+" biome="+biome);
     }
    }
   }
  }
  System.out.printf("AIRBORNE_NATIVE_PANEL candidates=%d biomeChecks=%d roots=%d accepted=%d terrainChunks=%d effectiveAttachedRoute=true noLiveWorld=true%n",grid,biomeChecks,routes.size(),accepts,terrainChunks);
  must(accepts==routes.size(),"some airborne structures did not pass actual detached native site panel");
 }
}
