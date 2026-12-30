package org.powernukkitx.terra;

import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.util.MathUtil;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.chunk.generation.util.Column;
import org.powernukkitx.registry.Registries;
import java.io.*;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPInputStream;

/** Exact real native biome feature/locator, base terrain and authored map.
 * Counts fit and failure witnesses; never calls these decorated world acceptance. */
public final class ArchitecturePlacementWitness {
    record Spec(String root,String feature,int width,int padding,int salt){}
    record Cell(int x,int y,int z,String material){}
    record Point(int x,int z){}
    static List<Cell> cells(Path p)throws IOException {
        List<Cell> result=new ArrayList<>();
        try(var r=new BufferedReader(new InputStreamReader(new GZIPInputStream(Files.newInputStream(p))))){
            for(String l;(l=r.readLine())!=null;){String[] t=l.split("\t");result.add(new Cell(Integer.parseInt(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2]),t[3]));}
        }return result;
    }
    static Point rotate(Point p,int quarter){return switch(quarter){case 0->p;case 1->new Point(-p.z,p.x);case 2->new Point(-p.x,-p.z);case 3->new Point(p.z,-p.x);default->throw new AssertionError();};}
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception {
        if(args.length!=2)throw new IllegalArgumentException("proof directory, new output TSV");
        Path proof=Path.of(args[0]),output=Path.of(args[1]);
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();if(loaded.size()!=1)throw new AssertionError("pack count");var pack=loaded.iterator().next();var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();
        try(var out=Files.newBufferedWriter(output,StandardOpenOption.CREATE_NEW)){
            out.write("root\tseed\tx\ty\tz\tbiome\tquarter\toccupied_cells\toccupied_overlap\tair_clearance_overlap\tabove_origin_overlap\tbase_columns\tunsupported_base_columns\tmax_air_gap_below_base\tbase_terrain_min\tbase_terrain_max\tgenerated_base_chunks\tpoint_query_samples\tpoint_query_solid_mismatches\n");
            for(var sp:List.of(new Spec("fantasy_crystal_cathedral","FANTASY_CRYSTAL_CATHEDRALS",1408,128,49307),
                    new Spec("fantasy_amphitheatre","FANTASY_AMPHITHEATRES",992,128,48232),
                    new Spec("fantasy_caravanserai","FANTASY_CARAVANSERAIS",1408,128,51029),
                    new Spec("fantasy_ancient_rib_vault","FANTASY_ANCIENT_RIB_VAULTS",1408,128,51007),
                    new Spec("fantasy_glasshouse","FANTASY_GLASSHOUSES",1408,128,48303))){
                var shape=cells(proof.resolve(sp.root+".tsv.gz"));
                Map<Point,Integer> bottoms=new HashMap<>();
                long occupied=0;
                for(var c:shape)if(!c.material.equals("minecraft:air")){occupied++;bottoms.merge(new Point(c.x,c.z),c.y,Math::min);}
                var stage=pack.getStages().stream().filter(s->s instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();
                var field=stage.getClass().getDeclaredField("biomeFeaturesKey");field.setAccessible(true);var key=(PropertyKey)field.get(stage);
                Set<String> allowed=new TreeSet<>();Feature feature=null;
                for(var biome:provider.getBiomes()){
                    var props=biome.getContext().get(key);Map<?,?> stageMap=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);var items=(List<?>)stageMap.get(stage);if(items==null)continue;
                    for(var value:items){Feature candidate=(Feature)value;if(candidate.getID().equals(sp.feature)){allowed.add(biome.getID());feature=candidate;}}
                }
                if(feature==null||allowed.isEmpty())throw new AssertionError("unreachable feature "+sp.feature);
                int sites=0;
                for(long seed:new long[]{20261227,20261228}){
                    boolean found=false;int width=sp.width+sp.padding;
                    // Search concentric rings of actual padded-grid origins, not hand-picked flat worlds.
                    for(int ring=0;ring<=60&&!found;ring++)for(int gx=-ring;gx<=ring&&!found;gx++)for(int gz=-ring;gz<=ring&&!found;gz++){
                        if(Math.max(Math.abs(gx),Math.abs(gz))!=ring)continue;
                        Random r=new Random((MathUtil.murmur64(MathUtil.squash(gx,gz))^seed)+sp.salt);
                        int x=gx*width+r.nextInt(sp.width),z=gz*width+r.nextInt(sp.width);
                        if(!feature.getDistributor().matches(x,z,seed))throw new AssertionError("distributor mismatch");
                        // The height prefilter is solely a sampling acceleration, not frequency evidence.
                        if(!allowed.contains(provider.getBiome(x,64,z,seed).getID()))continue;
                        Map<Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
                        WritableWorld world=(WritableWorld)Proxy.newProxyInstance(ArchitecturePlacementWitness.class.getClassLoader(),new Class[]{WritableWorld.class},(p,m,a)->{
                            if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                            return switch(m.getName()){
                                case "getSeed" -> seed;case "getPack" -> pack;case "getGenerator" -> gen;case "getBiomeProvider" -> provider;
                                case "getMinHeight" -> -64;case "getMaxHeight" -> 320;
                                case "getBlockState" -> {int bx=(Integer)a[0],by=(Integer)a[1],bz=(Integer)a[2];if(by < -64||by>319)yield air;Point ck=new Point(bx>>4,bz>>4);var cap=cache.computeIfAbsent(ck,k->{var c=new NativeTidalTerrain.Capture(air);gen.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,k.x,k.z);return c;});yield cap.getBlock(bx&15,by,bz&15);}
                                default -> throw new IllegalStateException("unexpected locator world access "+m.getName());};});
                        List<Integer> ys=new ArrayList<>();feature.getLocator().getSuitableCoordinates(new Column<>(x,z,world)).forEach(ys::add);
                        for(int y:ys){String biome=provider.getBiome(x,y,z,seed).getID();if(!allowed.contains(biome))continue;
                            for(int quarter:new int[]{0,2}){
                                int overlap=0,above=0,clearance=0,unsupported=0,foundationColumns=0,maxGap=0,minTop=320,maxTop=-64,querySamples=0,queryMismatches=0;
                                for(var c:shape){
                                    Point rp=rotate(new Point(c.x,c.z),quarter);
                                    if(!world.getBlockState(x+rp.x,y+c.y,z+rp.z).isAir()){
                                        if(c.material.equals("minecraft:air"))clearance++;
                                        else {overlap++;if(c.y>1)above++;}
                                    }
                                }
                                for(var entry:bottoms.entrySet()){
                                    Point rp=rotate(entry.getKey(),quarter);
                                    int base=y+entry.getValue();
                                    if(entry.getValue()<=1){ foundationColumns++;
                                    if(Math.floorMod(entry.getKey().x,16)==0&&Math.floorMod(entry.getKey().z,16)==0){
                                        for(int yy:new int[]{base,base-1}){
                                            boolean sampled=gen.getBlock(new NativeTidalTerrain.World(seed),x+rp.x,yy,z+rp.z,provider).getBlockType().isSolid();
                                            boolean generated=world.getBlockState(x+rp.x,yy,z+rp.z).getBlockType().isSolid();
                                            querySamples++;if(sampled!=generated)queryMismatches++;
                                        }
                                    }
                                    if(!world.getBlockState(x+rp.x,base,z+rp.z).getBlockType().isSolid()&&!world.getBlockState(x+rp.x,base-1,z+rp.z).getBlockType().isSolid()){
                                        unsupported++;int gap=0;
                                        for(int yy=base-1;yy>=-64&&!world.getBlockState(x+rp.x,yy,z+rp.z).getBlockType().isSolid();yy--)gap++;
                                        maxGap=Math.max(maxGap,gap);
                                    }}
                                    for(int yy=319;yy>=-64;yy--)if(world.getBlockState(x+rp.x,yy,z+rp.z).getBlockType().isSolid()){
                                        minTop=Math.min(minTop,yy);maxTop=Math.max(maxTop,yy);break;
                                    }
                                }
                                out.write(String.join("\t",sp.root,""+seed,""+x,""+y,""+z,biome,""+quarter,""+occupied,""+overlap,""+clearance,""+above,""+foundationColumns,""+unsupported,""+maxGap,""+minTop,""+maxTop,""+cache.size(),""+querySamples,""+queryMismatches)+"\n");out.flush();
                            }
                            found=true;sites++;break;
                        }
                    }
                    if(!found)System.out.printf("NO_SITE_IN_BOUNDED_SAMPLE %s seed=%d%n",sp.root,seed);
                }
                System.out.printf("ARCHITECTURE_LOCATOR_WITNESS %s sites=%d rotations_per_site=2; no decorated-world claim%n",sp.root,sites);
            }
        }
    }
}
