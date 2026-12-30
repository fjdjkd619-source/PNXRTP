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
public final class NativeLabGuardAltitudePanel {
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
 record Sample(int x,int y,int z,Set<String> materials){}
 static Map<String,List<Sample>> loadSamples(Path p)throws Exception{
  var ret=new HashMap<String,List<Sample>>();for(String line:Files.readAllLines(p).subList(1,Files.readAllLines(p).size())){var s=line.split("\t");ret.computeIfAbsent(s[0],k->new ArrayList<>()).add(new Sample(Integer.parseInt(s[1]),Integer.parseInt(s[2]),Integer.parseInt(s[3]),Set.of(s[4].split(","))));}return ret;
 }
 static List<Integer> candidateYs(Route route,NativeAuthorNaturalSitePanel.Terrain t,int x,int z,BiomeProvider provider,long seed,List<Sample> samples){
  must(samples!=null&&!samples.isEmpty(),"no exact guard samples");int qx=Math.floorDiv(x,4)*4,qz=Math.floorDiv(z,4)*4;int center=t.surface(x,z);
  boolean underground=route.mode.equals("excavation_lab")&&route.category.contains("underground");
  int low=NativeTidalTerrain.LOW-route.read[1],high=NativeTidalTerrain.MAX-route.read[4];int preferred=center==Integer.MIN_VALUE?64:center;
  if(!underground){low=Math.max(low,Math.max(route.minY,preferred-24));high=Math.min(high,Math.min(route.maxY,preferred+24));}
  if(low>high)return List.of();var order=new ArrayList<Integer>();for(int y=low;y<=high;y++)order.add(y);order.sort(Comparator.comparingInt(y->Math.abs(y-preferred)));
  var accepted=new ArrayList<Integer>();int checked=0;for(int y:order){if(!route.biomes.contains(provider.getBiome(qx,y,qz,seed).getID()))continue;checked++;
   boolean ok=true;for(Sample a:samples){String id=NativeTidalTerrain.id(t.at(x+a.x,y+a.y,z+a.z));if(!a.materials.contains(id)){ok=false;break;}}
   if(ok){accepted.add(y);if(accepted.size()==3)break;}
  }return accepted;
 }
 public static void main(String[] args)throws Exception{
  var samples=loadSamples(Path.of(args[4]));var lines=Files.readAllLines(Path.of(args[0]));var routes=new ArrayList<Route>();var modes=Set.of(args[2].split(","));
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
      boolean match=false;for(int y:new int[]{64,96,128,192,-48,-27,0,32}){biomeChecks++;if(r.biomes.contains(provider.getBiome(qx,y,qz,seed).getID())){match=true;break;}}
      if(!match)continue;
      observed.add(r.root);tries.merge(r.root,1,Integer::sum);
      var terrain=new NativeAuthorNaturalSitePanel.Terrain(seed,generator,provider,air);var ys=candidateYs(r,terrain,x,z,provider,seed,samples.get(r.root));
      if(ys.isEmpty()){out.write(String.join("\t",r.root,r.mode,""+seed,""+x,"-",""+z,"-","no-sampled-guard-altitude","0","0","0","-","-","-","-")+"\n");out.flush();}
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
  System.out.printf("LAB_NATIVE_GUARD_ALTITUDE_PANEL roots=%d observed=%d accepted=%d grid=%d biomeChecks=%d terrainChunks=%d noNaturalRouteActivation=true%n",routes.size(),observed.size(),done.size(),grid,biomeChecks,generated);
 }
}
