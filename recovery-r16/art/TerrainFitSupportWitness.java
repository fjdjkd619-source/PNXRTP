package org.powernukkitx.terra;

import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.chunk.generation.util.Column;
import org.powernukkitx.registry.Registries;
import java.io.*;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPInputStream;

/** Exact detached-terrain support planning experiment, not a production placement policy.
 * Replays observed native locator sites and rotations, proposes bounded foundation fills,
 * rejects steep/immersed/unsupported candidates without changing their feature routes. */
public final class TerrainFitSupportWitness {
    record Point(int x,int z){}
    record Cell(int x,int y,int z){}
    record Base(int y,String material){}
    record Spec(String root,String feature){}
    static final Map<String,Spec> SPECS=Map.of(
        "fantasy_crystal_cathedral",new Spec("fantasy_crystal_cathedral","FANTASY_CRYSTAL_CATHEDRALS"),
        "fantasy_amphitheatre",new Spec("fantasy_amphitheatre","FANTASY_AMPHITHEATRES"),
        "fantasy_caravanserai",new Spec("fantasy_caravanserai","FANTASY_CARAVANSERAIS"),
        "fantasy_glasshouse",new Spec("fantasy_glasshouse","FANTASY_GLASSHOUSES"));
    static Point rotate(Point p,int quarter){return switch(quarter){case 0->p;case 1->new Point(-p.z,p.x);case 2->new Point(-p.x,-p.z);case 3->new Point(p.z,-p.x);default->throw new AssertionError();};}
    static Map<Cell,String> shape(Path file,int quarter)throws IOException{
        var cells=new HashMap<Cell,String>();
        try(var r=new BufferedReader(new InputStreamReader(new GZIPInputStream(Files.newInputStream(file))))){
            for(String l;(l=r.readLine())!=null;){String[] t=l.split("\t");Point p=rotate(new Point(Integer.parseInt(t[0]),Integer.parseInt(t[2])),quarter);var c=new Cell(p.x,Integer.parseInt(t[1]),p.z);
                if(cells.put(c,t[3])!=null)throw new AssertionError("duplicate authored cell");}
        }return cells;
    }
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception{
        if(args.length!=3)throw new IllegalArgumentException("proof directory, observed locator TSV, new output TSV");
        Path proof=Path.of(args[0]),sites=Path.of(args[1]),out=Path.of(args[2]);
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();if(loaded.size()!=1)throw new AssertionError("pack count");var pack=loaded.iterator().next();var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();
        var stage=pack.getStages().stream().filter(s->s instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();
        var field=stage.getClass().getDeclaredField("biomeFeaturesKey");field.setAccessible(true);var key=(PropertyKey)field.get(stage);
        int accepted=0,rejected=0;
        try(var writer=Files.newBufferedWriter(out,StandardOpenOption.CREATE_NEW)){
            writer.write("root\tseed\tx\ty\tz\tquarter\tbase_columns\tmax_rise\tmax_gap\tunsupported_before\tproposed_fill_cells\tunsupported_after\tverdict\n");
            for(String row:Files.readAllLines(sites).stream().skip(1).toList()){
                String[] t=row.split("\t");Spec spec=SPECS.get(t[0]);if(spec==null)continue;
                long seed=Long.parseLong(t[1]);int x=Integer.parseInt(t[2]),y=Integer.parseInt(t[3]),z=Integer.parseInt(t[4]),quarter=Integer.parseInt(t[6]);
                String biome=provider.getBiome(x,y,z,seed).getID();if(!biome.equals(t[5]))throw new AssertionError("site biome changed");
                var props=provider.getBiome(x,y,z,seed).getContext().get(key);Map<?,?> stageMap=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);var items=(List<?>)stageMap.get(stage);
                Feature feature=null;for(Object item:items){Feature f=(Feature)item;if(f.getID().equals(spec.feature))feature=f;}
                if(feature==null||!feature.getDistributor().matches(x,z,seed))throw new AssertionError("site no longer belongs to native distributor");
                var cache=new HashMap<Point,NativeTidalTerrain.Capture>();
                WritableWorld world=(WritableWorld)Proxy.newProxyInstance(TerrainFitSupportWitness.class.getClassLoader(),new Class[]{WritableWorld.class},(p,m,a)->{
                    if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                    return switch(m.getName()){
                        case "getSeed" -> seed;case "getPack" -> pack;case "getGenerator" -> gen;case "getBiomeProvider" -> provider;
                        case "getMinHeight" -> -64;case "getMaxHeight" -> 320;
                        case "getBlockState" -> {int bx=(Integer)a[0],by=(Integer)a[1],bz=(Integer)a[2];if(by < -64||by>319)yield air;Point ck=new Point(bx>>4,bz>>4);var cap=cache.computeIfAbsent(ck,k->{var c=new NativeTidalTerrain.Capture(air);gen.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,k.x,k.z);return c;});yield cap.getBlock(bx&15,by,bz&15);}
                        default -> throw new IllegalStateException("unexpected locator world access "+m.getName());};});
                List<Integer> ys=new ArrayList<>();feature.getLocator().getSuitableCoordinates(new Column<>(x,z,world)).forEach(ys::add);
                if(!ys.contains(y))throw new AssertionError("native locator no longer accepts site");
                var shape=shape(proof.resolve(spec.root+".tsv.gz"),quarter);
                Map<Point,Base> base=new TreeMap<>(Comparator.comparingInt(Point::x).thenComparingInt(Point::z));
                for(var e:shape.entrySet())if(!e.getValue().equals("minecraft:air")&&e.getKey().y<=1){var c=e.getKey();base.merge(new Point(c.x,c.z),new Base(c.y,e.getValue()),(a,b)->a.y<b.y?a:b);}
                var fill=new TreeMap<Cell,String>(Comparator.comparingInt(Cell::x).thenComparingInt(Cell::z).thenComparingInt(Cell::y));
                int rise=Integer.MIN_VALUE,gapMax=0,unsupported=0;boolean collision=false,wet=false;
                for(var e:base.entrySet()){
                    Point p=e.getKey();Base b=e.getValue();int bx=x+p.x,bz=z+p.z,bottom=y+b.y;
                    for(int yy=319;yy>=-64;yy--)if(world.getBlockState(bx,yy,bz).getBlockType().isSolid()){rise=Math.max(rise,yy-y);break;}
                    if(world.getBlockState(bx,bottom,bz).getBlockType().isSolid()||world.getBlockState(bx,bottom-1,bz).getBlockType().isSolid())continue;
                    unsupported++;int gap=0;
                    for(int yy=bottom-1;yy>=-64&&!world.getBlockState(bx,yy,bz).getBlockType().isSolid();yy--){
                        gap++;if(gap<=8){
                            Cell c=new Cell(p.x,yy-y,p.z);if(shape.containsKey(c))collision=true;
                            var state=world.getBlockState(bx,yy,bz);String id=NativeTidalTerrain.id(state);
                            if(id.contains("water")||id.contains("lava"))wet=true;
                            fill.put(c,b.material);
                        }
                    }
                    gapMax=Math.max(gapMax,gap);
                }
                // A conservative prototype budget: eight blocks of support and four above-origin
                // terrain rise. It deliberately refuses extreme slopes, not a production frequency.
                String verdict=rise>4?"REJECT_RISE":gapMax>8?"REJECT_GAP":collision?"REJECT_AUTHORED_COLLISION":wet?"REJECT_FLUID":"PROPOSED_SUPPORTED";
                int after=unsupported;
                if(verdict.equals("PROPOSED_SUPPORTED")){
                    after=0;
                    for(var e:base.entrySet()){
                        Point p=e.getKey();int bottom=e.getValue().y;
                        int yy=bottom;
                        if(world.getBlockState(x+p.x,y+yy,z+p.z).getBlockType().isSolid())continue;
                        yy--;
                        while(fill.containsKey(new Cell(p.x,yy,p.z)))yy--;
                        if(!world.getBlockState(x+p.x,y+yy,z+p.z).getBlockType().isSolid())after++;
                    }
                    if(after!=0||fill.size()>base.size()*8)throw new AssertionError("support plan is not bounded/connected");
                    accepted++;
                }else{rejected++;fill.clear();}
                writer.write(String.join("\t",spec.root,""+seed,""+x,""+y,""+z,""+quarter,""+base.size(),""+rise,""+gapMax,""+unsupported,""+fill.size(),""+after,verdict)+"\n");writer.flush();
            }
        }
        System.out.printf("TERRAIN_SUPPORT_WITNESS proposed=%d rejected=%d (detached, no live structure placement)%n",accepted,rejected);
    }
}
