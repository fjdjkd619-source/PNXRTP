package org.powernukkitx.terra;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.config.ConfigPack;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.util.MathUtil;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import java.lang.reflect.Proxy;
import java.lang.reflect.InvocationHandler;
import java.nio.file.*;
import java.util.*;
public final class NativeLabSitePanel {
 record Route(String root,String mode,String category,Set<String> biomes,String feature,int minY,int maxY,int[] read,int[] write,int writes,int actors){}
 static void must(boolean v,String m){if(!v)throw new IllegalStateException(m);}
 static int[] box(String s){return Arrays.stream(s.split(",")).mapToInt(Integer::parseInt).toArray();}
 static boolean contains(int[] b,int x,int y,int z){return x>=b[0]&&y>=b[1]&&z>=b[2]&&x<=b[3]&&y<=b[4]&&z<=b[5];}
 static WritableWorld proxy(ConfigPack pack,BiomeProvider provider,NativeAuthorNaturalSitePanel.Terrain terrain,Route route,int x,int y,int z,long seed,int[] count,String[] last){
  return (WritableWorld)Proxy.newProxyInstance(NativeLabSitePanel.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,a)->{
   if(m.isDefault())return InvocationHandler.invokeDefault(o,m,a);
   return switch(m.getName()){
    case "getSeed"->seed;case "getPack"->pack;case "getBiomeProvider"->provider;
    case "getMinHeight"->NativeTidalTerrain.LOW;case "getMaxHeight"->NativeTidalTerrain.MAX;
    case "getBlockState"->{int bx=(int)a[0],by=(int)a[1],bz=(int)a[2];must(contains(route.read,bx-x,by-y,bz-z),"read exceeds exact source bound "+route.root);count[0]++;var b=terrain.at(bx,by,bz);last[0]=NativeTidalTerrain.id(b);last[1]=""+(bx-x);last[2]=""+(by-y);last[3]=""+(bz-z);yield b;}
    case "setBlockState"->{int bx=(int)a[0],by=(int)a[1],bz=(int)a[2];must(contains(route.write,bx-x,by-y,bz-z),"write exceeds exact source bound "+route.root);must(!(boolean)a[4],"unexpected native physics flag");count[1]++;if(a[3] instanceof PNXBlockEntityState)count[2]++;yield null;}
    default->throw new IllegalStateException("unknown native world method "+m.getName());};
  });
 }
 static List<Integer> candidateYs(Route route,NativeAuthorNaturalSitePanel.Terrain t,int x,int z){
  int surface=t.surface(x,z);var ys=new LinkedHashSet<Integer>();
  if(surface!=Integer.MIN_VALUE){
   ys.add(surface);
   if(route.category.contains("underground")){ys.add(surface-8);ys.add(surface-16);}
  }else if(route.category.contains("coastal")||route.category.contains("underwater")||route.category.contains("river")||route.category.contains("marsh")||route.mode.equals("wet_lab")){
   int top=NativeTidalTerrain.MAX;while(top>=NativeTidalTerrain.LOW&&t.at(x,top,z).isAir())top--;
   if(top>=NativeTidalTerrain.LOW&&t.at(x,top,z).getBlockType().isWater()){
    int floor=top;while(floor>=NativeTidalTerrain.LOW&&!t.at(x,floor,z).getBlockType().isSolid())floor--;
    ys.add(top+1);ys.add(top+2);ys.add(top+4);if(floor>=NativeTidalTerrain.LOW)ys.add(floor+1);
   }
  }
  return ys.stream().filter(y->y>=route.minY&&y<=route.maxY&&y+route.read[1]>=NativeTidalTerrain.LOW&&y+route.read[4]<=NativeTidalTerrain.MAX).limit(3).toList();
 }
 public static void main(String[] args)throws Exception{
  var lines=Files.readAllLines(Path.of(args[0]));var routes=new ArrayList<Route>();var modes=Set.of(args[2].split(","));
  for(String row:lines.subList(1,lines.size())){var s=row.split("\t");if(!modes.contains(s[1]))continue;routes.add(new Route(s[0],s[1],s[2],Set.of(s[3].split(",")),s[4],Integer.parseInt(s[5]),Integer.parseInt(s[6]),box(s[7]),box(s[8]),Integer.parseInt(s[9]),Integer.parseInt(s[10])));}
  must(!routes.isEmpty(),"no selected lab roots");
  Registries.BLOCK.init();Registries.BIOME.init();var p=PNXPlatform.getInstance();var pack=p.getConfigRegistry().entries().iterator().next();var provider=pack.getBiomeProvider();var generator=pack.getGeneratorProvider().newInstance(pack);var air=p.getWorldHandle().air();var reg=pack.getRegistry(Feature.class);
  var done=new HashSet<String>();var tries=new HashMap<String,Integer>();var eligible=new HashMap<String,Integer>();var observed=new HashSet<String>();
  int maxTries=Integer.parseInt(args[3]);must(maxTries>=1&&maxTries<=8,"bounded attempts");
  long grid=0,biomeChecks=0,generated=0;
  try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW)){
   out.write("root\tmode\tseed\tx\ty\tz\tbiome\tverdict\treads\twrites\tactors\tlastMaterial\tlastDX\tlastDY\tlastDZ\n");
   outer:for(long seed:new long[]{20261228,20261227,314159265,-15371,0,1,-1,20261229,Long.MIN_VALUE,Long.MAX_VALUE}){
    for(int cx=-64;cx<64;cx++)for(int cz=-64;cz<64;cz++){
     if(done.size()==routes.size())break outer;
     var rnd=new Random((MathUtil.murmur64(MathUtil.squash(cx,cz))^seed)+59317);int x=cx*256+rnd.nextInt(32),z=cz*256+rnd.nextInt(32),qx=Math.floorDiv(x,4)*4,qz=Math.floorDiv(z,4)*4;grid++;
     for(Route r:routes){
      if(done.contains(r.root)||tries.getOrDefault(r.root,0)>=maxTries)continue;var feature=reg.getByID(r.feature).orElseThrow();if(!feature.getDistributor().matches(x,z,seed))continue;
      boolean match=false;for(int y:new int[]{64,96,128,192,-27,0}){biomeChecks++;if(r.biomes.contains(provider.getBiome(qx,y,qz,seed).getID())){match=true;break;}}
      if(!match)continue;
      observed.add(r.root);tries.merge(r.root,1,Integer::sum);
      var terrain=new NativeAuthorNaturalSitePanel.Terrain(seed,generator,provider,air);var ys=candidateYs(r,terrain,x,z);
      if(ys.isEmpty()){out.write(String.join("\t",r.root,r.mode,""+seed,""+x,"-",""+z,"-","no-safe-altitude","0","0","0","-","-","-","-")+"\n");out.flush();}
      for(int y:ys){
       String biome=provider.getBiome(qx,y,qz,seed).getID();if(!r.biomes.contains(biome))continue;
       eligible.merge(r.root,1,Integer::sum);int[] count={0,0,0};String[] last={"-","-","-","-"};
       var world=proxy(pack,provider,terrain,r,x,y,z,seed,count,last);Structure script=feature.getStructure(world,x,y,z);
       boolean ok=script.generate(Vector3Int.of(x,y,z),world,new Random(seed^x^z^y),Rotation.NONE);
       String result;if(ok){must(count[1]==r.writes&&count[2]==r.actors,"exact authored geometry changed "+r.root);done.add(r.root);result="guard-accepted-detached";}
       else{must(count[1]==0&&count[2]==0,"partial writes on unsuitable site");result="guard-refused-no-writes";}
       out.write(String.join("\t",r.root,r.mode,""+seed,""+x,""+y,""+z,biome,result,""+count[0],""+count[1],""+count[2],last[0],last[1],last[2],last[3])+"\n");out.flush();
       if(ok){System.out.println("LAB_TERRAIN_ACCEPTED "+r.root+" "+x+","+y+","+z+" "+biome);break;}
      }
      generated+=terrain.generated;
     }
    }
   }
  }
  for(Route r:routes)System.out.printf("LAB_SITE_RESULT root=%s mode=%s observed=%s attempted=%d eligible=%d accepted=%s%n",r.root,r.mode,observed.contains(r.root),tries.getOrDefault(r.root,0),eligible.getOrDefault(r.root,0),done.contains(r.root));
  System.out.printf("LAB_NATIVE_SITE_PANEL roots=%d observed=%d accepted=%d grid=%d biomeChecks=%d terrainChunks=%d noNaturalRouteActivation=true%n",routes.size(),observed.size(),done.size(),grid,biomeChecks,generated);
 }
}
