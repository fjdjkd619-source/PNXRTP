package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.util.MathUtil;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.chunk.generation.util.Column;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;

/** Actual native padded-grid distributor and feature-stage blend/range/locator
 * selection on real unpopulated NOISE_3D/carver terrain. Finite fixed panel;
 * not global rarity, actual populate ordering, WAL, overlap, client or quality. */
public final class NativeAuthorDistributorPanel {
    record Route(String root,String feature,String biome,int writes,int actors){}
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static Object field(Object o,String n)throws Exception{var f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(o);}
    static int grid(int cell,int width,int cellWidth,Random r){return Math.addExact(Math.multiplyExact(cell,cellWidth),r.nextInt(width));}
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception{
        must(args.length==5,"author-routes, synthetic native geometry TSV, exact catalog tree, fixed cell radius, fresh TSV");must(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:"+args[2]),"exact catalog");int radius=Integer.parseInt(args[3]);must(radius>=1&&radius<=8,"bounded panel");
        Map<String,int[]> counts=new TreeMap<>();var geom=Files.readAllLines(Path.of(args[1]));for(var row:geom.subList(1,geom.size())){var s=row.split("\\t");counts.put(s[0],new int[]{Integer.parseInt(s[4]),Integer.parseInt(s[5])});}
        var routes=new TreeMap<String,Route>();for(var row:Files.readAllLines(Path.of(args[0]))){var s=row.split("\\t",-1);if(s[2].equals("dry_natural")){var c=counts.get(s[0]);must(routes.put(s[1],new Route(s[0],s[1],s[3],c[0],c[1]))==null,"duplicate feature");}}must(!routes.isEmpty(),"no routes");
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();must(packs.size()==1,"one pack");var pack=packs.iterator().next();must(platform.dependencyReach(pack)==256&&pack.getStages().size()==13,"full pack");var provider=pack.getBiomeProvider();var generator=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();var features=pack.getRegistry(Feature.class);
        var stage=pack.getStages().stream().filter(s->s instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();int resolution=(int)field(stage,"resolution");boolean blending=(boolean)field(stage,"doBlending");double amplitude=(double)field(stage,"blendAmplitude");var blend=(com.dfsek.terra.api.noise.NoiseSampler)field(stage,"blendSampler");var key=(PropertyKey)field(stage,"biomeFeaturesKey");must(resolution>=1&&16%resolution==0,"unexpected stage resolution");
        var example=features.getByID(routes.firstKey()).orElseThrow().getDistributor();must(example.getClass().getName().endsWith(".PaddedGridDistributor"),"not pinned padded grid");int width=(int)field(example,"width"),cellWidth=(int)field(example,"cellWidth"),salt=(int)field(example,"salt");
        for(var id:routes.keySet()){var d=features.getByID(id).orElseThrow().getDistributor();must(d.getClass()==example.getClass()&&(int)field(d,"width")==width&&(int)field(d,"cellWidth")==cellWidth&&(int)field(d,"salt")==salt,"mixed grid; independent panel required");}
        System.out.printf("NATIVE_GRID_CONFIG width=%d cellWidth=%d salt=%d resolution=%d blend=%s amplitude=%s dry=%d%n",width,cellWidth,salt,resolution,blending,amplitude,routes.size());
        int[] totals={0,0,0,0,0};var seen=new HashSet<String>();
        try(var out=Files.newBufferedWriter(Path.of(args[4]),StandardOpenOption.CREATE_NEW)){
            out.write("seed\tcellX\tcellZ\tx\tz\tbiome\troot\ty\tresult\treads\twrites\tactors\tlastBaseMaterial\n");
            for(long seed:new long[]{20261227L,20261228L})for(int cx=-radius;cx<=radius;cx++)for(int cz=-radius;cz<=radius;cz++){
                final int cellX=cx,cellZ=cz;var rng=new Random((MathUtil.murmur64(MathUtil.squash(cx,cz))^seed)+salt);int x=grid(cx,width,cellWidth,rng),z=grid(cz,width,cellWidth,rng);must(example.matches(x,z,seed),"grid enumeration not native");int tx=(x>>4)*16+(x&15)/resolution*resolution,tz=(z>>4)*16+(z&15)/resolution*resolution;int qx=tx+(blending?(int)(blend.noise(seed,tx,tz)*amplitude):0),qz=tz+(blending?(int)(blend.noise(seed+1,tx,tz)*amplitude):0);totals[0]++;
                var terrain=new NativeAuthorNaturalSitePanel.Terrain(seed,generator,provider,air);boolean[] routed={false};
                provider.getColumn(qx,qz,new NativeTidalTerrain.World(seed)).forRanges(resolution,(lo,hi,biome)->{
                    try{var props=biome.getContext().get(key);var byStage=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);var selected=byStage.get(stage);if(selected==null)return;
                        for(Object obj:(List<?>)selected){var feature=(Feature)obj;var route=routes.get(feature.getID());if(route==null)continue;must(feature.getDistributor().matches(x,z,seed),"actual selected distributor differs");routed[0]=true;totals[1]++;seen.add(route.root);
                            var baseWorld=(WritableWorld)Proxy.newProxyInstance(NativeAuthorDistributorPanel.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,args0)->{if(m.isDefault())return InvocationHandler.invokeDefault(o,m,args0);return switch(m.getName()){case "getSeed"->seed;case "getPack"->pack;case "getBiomeProvider"->provider;case "getMinHeight"->NativeTidalTerrain.LOW;case "getMaxHeight"->NativeTidalTerrain.MAX;case "getBlockState"->terrain.at((int)args0[0],(int)args0[1],(int)args0[2]);default->throw new AssertionError("unexpected locator "+m.getName());};});
                            var candidates=new ArrayList<Integer>();feature.getLocator().getSuitableCoordinates(new Column<>(x,z,baseWorld).clamp(lo,hi)).forEach(candidates::add);
                            if(candidates.isEmpty()){out.write(String.join("\t",""+seed,""+cellX,""+cellZ,""+x,""+z,biome.getID(),route.root,"-","locator-refused","0","0","0","-")+"\n");out.flush();continue;}
                            for(int y:candidates){totals[2]++;int[] c={0,0,0};String[] last={"-"};var guard=new PlacementRuntimeGuard(OrigenBoundsCatalog.requireVerified(route.root),x,y,z,Bounds3i.QuarterTurn.NONE);
                                var w=(WritableWorld)Proxy.newProxyInstance(NativeAuthorDistributorPanel.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,a0)->{if(m.isDefault())return InvocationHandler.invokeDefault(o,m,a0);return switch(m.getName()){case "getSeed"->seed;case "getPack"->pack;case "getBiomeProvider"->provider;case "getMinHeight"->NativeTidalTerrain.LOW;case "getMaxHeight"->NativeTidalTerrain.MAX;case "getBlockState"->{int bx=(int)a0[0],by=(int)a0[1],bz=(int)a0[2];guard.beforeRead(bx,by,bz,true);c[0]++;BlockState v=terrain.at(bx,by,bz);last[0]=NativeTidalTerrain.id(v);yield v;}case "setBlockState"->{int bx=(int)a0[0],by=(int)a0[1],bz=(int)a0[2];guard.beforeWrite(bx,by,bz);guard.beforeImplicitWriteRead(bx,by,bz,true);must(!(boolean)a0[4],"unexpected physics");c[1]++;if(a0[3] instanceof PNXBlockEntityState){guard.beforeBlockEntityIntent(bx,by,bz);c[2]++;}yield null;}default->throw new AssertionError("unexpected native structure "+m.getName());};});
                                Structure script=feature.getStructure(w,x,y,z);long coordinateSeed=(seed*31+x)*31+z;boolean accepted=script.generate(Vector3Int.of(x,y,z),w,new Random(coordinateSeed*31+y),Rotation.NONE);String verdict;if(accepted){guard.complete();must(c[1]==route.writes&&c[2]==route.actors,"native selected geometry/actor count differs");totals[3]++;verdict="guard-accepted";}else{must(c[1]==0&&c[2]==0,"partial write on unsuitable site");verdict="guard-refused";}
                                out.write(String.join("\t",""+seed,""+cellX,""+cellZ,""+x,""+z,biome.getID(),route.root,""+y,verdict,""+c[0],""+c[1],""+c[2],last[0])+"\n");out.flush();}
                        }
                    }catch(Exception e){throw new RuntimeException(e);}
                });
                if(!routed[0]){out.write(String.join("\t",""+seed,""+cx,""+cz,""+x,""+z,"-","-","-","no-authored-route","0","0","0","-")+"\n");out.flush();}
                totals[4]+=terrain.generated;
            }
        }
        System.out.printf("NATIVE_GRID_PANEL_COMPLETE candidates=%d routesSelected=%d distinctRoutes=%d locatorCandidates=%d accepted=%d terrainChunks=%d no actual population/world/client%n",totals[0],totals[1],seen.size(),totals[2],totals[3],totals[4]);
    }
}
