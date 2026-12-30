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

/** Natural distributor + real native locator + terrain-only intersection diagnostic; not decorated world placement. */
public final class NaturalPlacementWitness {
    record Spec(String root,String feature,String stage,int width,int padding,int salt){}
    record Cell(int x,int y,int z,String material){}
    record Point(int x,int z){}
    static List<Cell> cells(Path p)throws IOException {
        List<Cell> result=new ArrayList<>();
        try(var r=new BufferedReader(new InputStreamReader(new GZIPInputStream(Files.newInputStream(p))))){
            for(String l;(l=r.readLine())!=null;){String[] t=l.split("\t");result.add(new Cell(Integer.parseInt(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2]),t[3]));}
        }return result;
    }
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception {
        if(args.length<2||args.length>3||(args.length==3&&!args[2].equals("--large-islands")))throw new IllegalArgumentException("proof directory, output, optional --large-islands");
        boolean large=args.length==3;
        Path proof=Path.of(args[0]),output=Path.of(args[1]);
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();if(loaded.size()!=1)throw new AssertionError("pack count");var pack=loaded.iterator().next();var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();
        try(var out=Files.newBufferedWriter(output,StandardOpenOption.CREATE_NEW)){
            out.write("root\tseed\tx\ty\tz\tbiome\toccupied_draft_cells\tbase_terrain_overlap\toverlap_above_origin\tfoliage_overlap\thighest_overlap_relative_y\troot_bottom_connected_to_solid\n");
            for(var sp:large?List.of(new Spec("fantasy_floating_island","FANTASY_FLOATING_ISLANDS","landforms",4096,128,48051),new Spec("fantasy_floating_island_giant","FANTASY_FLOATING_ISLANDS_GIANT","landforms",8192,128,48053)):List.of(new Spec("fantasy_elder_tree","FANTASY_ELDER_TREE","trees",192,40,49301),new Spec("fantasy_floating_island_small","FANTASY_FLOATING_ISLANDS_SMALL","landforms",3072,128,48052))){
                var shape=cells(proof.resolve(sp.root+".tsv.gz"));
                var stage=pack.getStages().stream().filter(s->s instanceof StringIdentifiable i&&i.getID().equals(sp.stage)).findFirst().orElseThrow();
                var field=stage.getClass().getDeclaredField("biomeFeaturesKey");field.setAccessible(true);var key=(PropertyKey)field.get(stage);
                Set<String> allowed=new TreeSet<>();Feature feature=null;
                for(var biome:provider.getBiomes()){
                    var props=biome.getContext().get(key);Map<?,?> stageMap=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);var items=(List<?>)stageMap.get(stage);if(items==null)continue;
                    for(var value:items){Feature candidate=(Feature)value;if(candidate.getID().equals(sp.feature)){allowed.add(biome.getID());feature=candidate;}}
                }
                if(feature==null||allowed.isEmpty())throw new AssertionError("unreachable natural feature "+sp.feature);
                int matched=0;
                for(long seed:new long[]{20261227,20261228}){
                    int seedMatches=0;int width=sp.width+sp.padding;
                    int limit=large?15:sp.root.contains("island")?8:80;
                    for(int gx=-limit;gx<=limit&&seedMatches<3;gx++)for(int gz=-limit;gz<=limit&&seedMatches<3;gz++){
                        Random r=new Random((MathUtil.murmur64(MathUtil.squash(gx,gz))^seed)+sp.salt);
                        int x=gx*width+r.nextInt(sp.width),z=gz*width+r.nextInt(sp.width);
                        if(!feature.getDistributor().matches(x,z,seed))throw new AssertionError("distributor reproduction mismatch");
                        if(!allowed.contains(provider.getBiome(x,64,z,seed).getID()))continue;
                        Map<Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
                        WritableWorld world=(WritableWorld)Proxy.newProxyInstance(NaturalPlacementWitness.class.getClassLoader(),new Class[]{WritableWorld.class},(p,m,a)->{
                            if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                            return switch(m.getName()){
                                case "getSeed" -> seed;case "getPack" -> pack;case "getGenerator" -> gen;case "getBiomeProvider" -> provider;
                                case "getMinHeight" -> -64;case "getMaxHeight" -> 320;
                                case "getBlockState" -> {int bx=(Integer)a[0],by=(Integer)a[1],bz=(Integer)a[2];if(by < -64||by>319)yield air;Point ck=new Point(bx>>4,bz>>4);var cap=cache.computeIfAbsent(ck,k->{var c=new NativeTidalTerrain.Capture(air);gen.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,k.x,k.z);return c;});yield cap.getBlock(bx&15,by,bz&15);}
                                default -> throw new IllegalStateException("unexpected locator world access "+m.getName());};});
                        List<Integer> ys=new ArrayList<>();feature.getLocator().getSuitableCoordinates(new Column<>(x,z,world)).forEach(ys::add);
                        for(int y:ys){String biome=provider.getBiome(x,y,z,seed).getID();if(!allowed.contains(biome))continue;
                            int overlap=0,above=0,foliage=0,highest=Integer.MIN_VALUE;
                            for(var c:shape){if(y+c.y < -64 || y+c.y >319)throw new AssertionError("world bounds exceed "+sp.root+" y="+y);var b=world.getBlockState(x+c.x,y+c.y,z+c.z);if(!b.isAir()){
                                overlap++;if(c.y>0)above++;if(c.material.endsWith("_leaves"))foliage++;highest=Math.max(highest,c.y);
                            }}
                            boolean rootSupport=!world.getBlockState(x,y-1,z).isAir();
                            out.write(String.join("\t",sp.root,""+seed,""+x,""+y,""+z,biome,""+shape.size(),""+overlap,""+above,""+foliage,highest==Integer.MIN_VALUE?"-":Integer.toString(highest),""+rootSupport)+"\n");out.flush();seedMatches++;matched++;break;
                        }
                    }
                }
                if(matched==0)throw new AssertionError("no native natural site found for "+sp.root);
                System.out.printf("NATURAL_LOCATOR_WITNESS %s %d real base terrain sites; no decorated-world claim%n",sp.root,matched);
            }
        }
    }
}
