package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.noise.NoiseSampler;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.structure.IdentifiedStructure;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.util.MathUtil;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.chunk.generation.util.Column;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;

import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

import static org.powernukkitx.terra.NaturalArchitectureRouteWitness.*;

/**
 * Finite search of actual registered feature positions, using the native blended
 * biome ranges, distributor, locator and compiled guarded script on detached
 * base terrain. No writes to a real world or to any other stage. Every refusal
 * must have zero attempted writes. A successful site is not a frequency or
 * full world-generation acceptance claim.
 */
public final class BorealLiftFitSearch {
    static final String ROOT="fantasy_snow_labyrinth", FEATURE="FANTASY_SNOW_LABYRINTHS";
    static final int WIDTH=1408,PADDING=128,SALT=51117;
    private static final Set<String> STABLE=Set.of("stone","deepslate","dirt","coarse_dirt","grass_block","dirt_with_roots",
            "moss_block","andesite","diorite","granite","tuff","calcite","clay","sandstone","red_sandstone","terracotta",
            "mud","packed_mud","podzol","mycelium","cobblestone","blackstone","basalt","smooth_basalt","pale_moss_block","smooth_sandstone","white_terracotta","light_gray_terracotta","yellow_concrete","yellow_terracotta","orange_terracotta","packed_ice","blue_ice","snow_block");
    private static boolean stableBearing(BlockState state){
        String id=state.getAsString(false);
        return solid(state)&&id.startsWith("minecraft:")&&STABLE.contains(id.substring(10));
    }
    record Range(int min,int max,String biome,Feature feature){}
    record Result(boolean placed,int unsupported,int goals,long reads,int writes,int support,int chunks,String last){}
    static void must(boolean condition,String detail){if(!condition)throw new AssertionError(detail);}

    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception{
        boolean northern=args.length>=5&&args[4].equals("--deluxe-northern");
        must(northern,"lift fit is a private deluxe northern diagnostic only");
        if(args.length!=4&&args.length!=7&&!(northern&&(args.length==5||args.length==8)))
            throw new IllegalArgumentException("Boreal proof, guard proof, new TSV, sites-per-seed (1..48), optional --deluxe-northern and seed x z");
        Path proof=Path.of(args[0]),guardProof=Path.of(args[1]),out=Path.of(args[2]);
        int start=northern?5:4;boolean targeted=args.length==start+3;
        long wantedSeed=targeted?Long.parseLong(args[start]):0;int wantedX=targeted?Integer.parseInt(args[start+1]):0,wantedZ=targeted?Integer.parseInt(args[start+2]):0;
        String featureId=northern?"FANTASY_BOREAL_CROWN_STEPPE":FEATURE;
        int width=northern?2176:WIDTH,padding=northern?256:PADDING,salt=northern?56891:SALT;
        int cap=Integer.parseInt(args[3]);must(cap>=1&&cap<=48,"bounded search");
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();must(loaded.size()==1,"pack count");
        var pack=loaded.iterator().next();var provider=pack.getBiomeProvider();var generator=pack.getGeneratorProvider().newInstance(pack);
        var handle=platform.getWorldHandle();var air=handle.air();var masonry=handle.createBlockState("minecraft:polished_deepslate");
        var stage=pack.getStages().stream().filter(s->s instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();
        int resolution=(Integer)field(stage,"resolution");must(resolution>0&&16%resolution==0,"stage resolution");
        boolean blend=(Boolean)field(stage,"doBlending");double amplitude=(Double)field(stage,"blendAmplitude");
        NoiseSampler sampler=(NoiseSampler)field(stage,"blendSampler");var key=(PropertyKey)field(stage,"biomeFeaturesKey");
        Feature registered=null;
        for(var biome:provider.getBiomes()){
            var props=biome.getContext().get(key);Map<?,?> stageMap=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);
            var items=(List<?>)stageMap.get(stage);if(items==null)continue;
            for(var item:items){Feature f=(Feature)item;if(f.getID().equals(featureId))registered=f;}
        }
        must(registered!=null,"registered feature missing");
        final Feature target=registered;
        List<Goal> goals=new ArrayList<>();
        for(String l:Files.readAllLines(proof.resolve("goals.tsv"))){
            var t=l.split("\t");must(t[0].equals(ROOT),"wrong goal root");
            goals.add(new Goal(t[1],new Pos(Integer.parseInt(t[2]),Integer.parseInt(t[3]),Integer.parseInt(t[4]))));
        }
        Shape shape=shape(proof,ROOT,0,platform,goals);must(shape.cells().size()==(northern?296000:241722)&&goals.size()==(northern?26:21),"exact authored geometry");
        Map<Point,Integer> bottoms=new TreeMap<>(Comparator.comparingInt(Point::x).thenComparingInt(Point::z));
        for(String l:Files.readAllLines(guardProof.resolve("bottoms.tsv"))){var t=l.split("\t");must(bottoms.put(new Point(Integer.parseInt(t[0]),Integer.parseInt(t[2])),Integer.parseInt(t[1]))==null,"duplicate footprint");}
        must(bottoms.size()==11423,"exact footprint");
        var profile=new ScriptBoundsProfile("overworld",ROOT,
                new Bounds3i(shape.minX(),shape.minY()-12,shape.minZ(),shape.maxX(),shape.maxY(),shape.maxZ()),
                new Bounds3i(shape.minX(),shape.minY()-13,shape.minZ(),shape.maxX(),shape.maxY(),shape.maxZ()),
                shape.cells().size()+bottoms.size()*12,1000000,0,List.of(ROOT),"finite registered locator witness only");

        try(var writer=Files.newBufferedWriter(out,StandardOpenOption.CREATE_NEW)){
            writer.write("seed\tx\tlocator_y\tlift\tplaced_y\tz\tbiome\tverdict\tunstable_or_unsupported_below_final_foot\tgoals\treads\twrites\tsupport\tbase_chunks\tlast_guard_read\n");
            for(long seed:new long[]{20261227,20261228}){
                if(targeted&&seed!=wantedSeed)continue;
                int grid=0,sites=0,accepted=0;
                SEARCH:for(int ring=0;ring<=35;ring++)for(int gx=-ring;gx<=ring;gx++)for(int gz=-ring;gz<=ring;gz++){
                    if(Math.max(Math.abs(gx),Math.abs(gz))!=ring)continue;
                    grid++;
                    Random rand=new Random((MathUtil.murmur64(MathUtil.squash(gx,gz))^seed)+salt);
                    int x=gx*(width+padding)+rand.nextInt(width),z=gz*(width+padding)+rand.nextInt(width);
                    must(target.getDistributor().matches(x,z,seed),"native distributor mismatch");
                    if(targeted&&(x!=wantedX||z!=wantedZ))continue;
                    int tx=Math.floorDiv(x,resolution)*resolution,tz=Math.floorDiv(z,resolution)*resolution;
                    int bx=tx+(blend?(int)(sampler.noise(seed,tx,tz)*amplitude):0),bz=tz+(blend?(int)(sampler.noise(seed+1,tx,tz)*amplitude):0);
                    Map<Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
                    java.util.function.Function<Pos,BlockState> base=p->{
                        if(p.y() < -64||p.y()>319)return air;
                        Point ck=new Point(p.x()>>4,p.z()>>4);
                        var c=cache.computeIfAbsent(ck,k->{var v=new NativeTidalTerrain.Capture(air);generator.generateChunkData(v,new NativeTidalTerrain.World(seed),provider,k.x(),k.z());return v;});
                        return c.getBlock(p.x()&15,p.y(),p.z()&15);
                    };
                    WritableWorld locatorWorld=(WritableWorld)Proxy.newProxyInstance(BorealLiftFitSearch.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
                        if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                        return switch(m.getName()){
                            case "getSeed"->seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;
                            case "getMinHeight"->-64;case "getMaxHeight"->320;
                            case "getBlockState"->base.apply(new Pos((int)a[0],(int)a[1],(int)a[2]));
                            default->throw new IllegalStateException("unknown locator access "+m.getName());};
                    });
                    List<Range> ranges=new ArrayList<>();
                    provider.getColumn(bx,bz,locatorWorld).forRanges(resolution,(min,max,biome)->{
                        try{var props=biome.getContext().get(key);Map<?,?> stageMap=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);
                            var items=(List<?>)stageMap.get(stage);if(items!=null)for(var item:items){Feature f=(Feature)item;if(f.getID().equals(featureId))ranges.add(new Range(min,max,biome.getID(),f));}}
                        catch(ReflectiveOperationException e){throw new IllegalStateException(e);}
                    });
                    for(var range:ranges){
                        List<Integer> ys=new ArrayList<>();range.feature().getLocator().getSuitableCoordinates(new Column<>(x,z,locatorWorld).clamp(range.min(),range.max())).forEach(ys::add);
                        for(int locatedY:ys){
                            var script=range.feature().getStructure(locatorWorld,x,locatedY,z);
                            String root=script instanceof IdentifiedStructure id?id.getID():script instanceof StringIdentifiable id?id.getID():script.getClass().getName();
                            must(root.equals(ROOT),"wrong native selected root "+root);sites++;
                            for(int lift:new int[]{0,4,8,12}){
                            int y=locatedY+lift;if(y+shape.maxY()>319)continue;
                            var guard=new PlacementRuntimeGuard(profile,x,y,z,Bounds3i.QuarterTurn.NONE);
                            Map<Pos,BlockState> writes=new HashMap<>();long[] reads={0};String[] last={"-"};
                            var world=(WritableWorld)Proxy.newProxyInstance(BorealLiftFitSearch.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
                                if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                                return switch(m.getName()){
                                    case "getSeed"->seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;
                                    case "getMinHeight"->-64;case "getMaxHeight"->320;
                                    case "getBlockState"->{int wx=(int)a[0],wy=(int)a[1],wz=(int)a[2];guard.beforeRead(wx,wy,wz,true);reads[0]++;
                                        var pos=new Pos(wx-x,wy-y,wz-z);BlockState state=writes.get(pos);if(state==null)state=base.apply(new Pos(wx,wy,wz));
                                        last[0]=pos+":"+NativeTidalTerrain.id(state);yield state;}
                                    case "setBlockState"->{int wx=(int)a[0],wy=(int)a[1],wz=(int)a[2];guard.beforeWrite(wx,wy,wz);guard.beforeImplicitWriteRead(wx,wy,wz,true);
                                        must(writes.put(new Pos(wx-x,wy-y,wz-z),(BlockState)a[3])==null,"duplicate write");yield null;}
                                    default->throw new IllegalStateException("unknown guarded access "+m.getName());};
                            });
                            boolean ok=script.generate(Vector3Int.of(x,y,z),world,new Random(seed),Rotation.NONE);
                            int unsupported=0,reachable=0,support=0;
                            if(!ok){guard.abort();must(writes.isEmpty(),"guard refusal left writes");}
                            else {
                                var snap=guard.complete();must(snap.writes()==writes.size(),"physical writes mismatch");
                                Map<Pos,BlockState> expected=new HashMap<>(shape.cells());
                                for(var e:bottoms.entrySet()){
                                    int px=e.getKey().x(),pz=e.getKey().z(),py=e.getValue();
                                    for(int d=1;d<=12;d++){
                                            if(!base.apply(new Pos(x+px,y+py-d,z+pz)).isAir())break;
                                            must(expected.put(new Pos(px,py-d,pz),masonry)==null,"support replaces authored geometry");support++;
                                        }
                                    // Check the final bearing surface below the lowest
                                    // authored or added footing, not the replaced cell.
                                    int bottom=py;while(expected.containsKey(new Pos(px,bottom-1,pz))&&bottom>py-12)bottom--;
                                    BlockState under=expected.get(new Pos(px,bottom-1,pz));
                                    if(under==null)under=base.apply(new Pos(x+px,y+bottom-1,z+pz));
                                    if(!stableBearing(under))unsupported++;
                                }
                                must(expected.size()==writes.size(),"geometry/support cardinality");
                                int actors=0;for(var e:writes.entrySet()){
                                    var want=expected.get(e.getKey());must(want!=null&&NativeTidalTerrain.id(want).equals(NativeTidalTerrain.id(e.getValue())),"actual guarded cell mismatch "+e.getKey());
                                    if(e.getValue() instanceof PNXBlockEntityState)actors++;
                                }
                                must(actors==9,"native actor count");
                                var placed=new Shape(writes,goals,shape.minX(),shape.maxX(),shape.minY()-12,shape.maxY(),shape.minZ(),shape.maxZ());
                                var visited=route(placed,locatorWorld,x,y,z);
                                reachable=(int)goals.stream().filter(g->visited.contains(g.pos())).count();

                            }
                            String verdict=!ok?"REFUSED":unsupported==0&&reachable==goals.size()?"GUARD_AND_ROUTE_PASS":"GUARD_PASS_BEARING_OR_ROUTE_OPEN";
                            writer.write(String.join("\t",""+seed,""+x,""+locatedY,""+lift,""+y,""+z,range.biome(),verdict,""+unsupported,""+reachable,""+reads[0],""+writes.size(),""+support,""+cache.size(),ok?"-":last[0])+"\n");writer.flush();
                            if(verdict.equals("GUARD_AND_ROUTE_PASS")){accepted++;break SEARCH;}
                            }
                            if(sites>=cap)break SEARCH;
                        }
                    }
                }
                System.out.printf("BOREAL_LIFT_FIT_SEARCH seed=%d grid=%d exactLocatorSites=%d accepted=%d%n",seed,grid,sites,accepted);
            }
        }
    }
}
