package org.powernukkitx.terra;

import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.noise.NoiseSampler;
import com.dfsek.terra.api.structure.IdentifiedStructure;
import com.dfsek.terra.api.structure.feature.Feature;
import com.dfsek.terra.api.util.MathUtil;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.chunk.generation.util.Column;
import com.dfsek.terra.api.block.state.BlockState;
import org.powernukkitx.registry.Registries;
import java.io.*;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPInputStream;

/** Real blend-offset stage biome ranges, native distributor and locator on detached
 * base terrain, then bounded traversal over exact authored cells. This does not
 * generate other decoration stages or simulate the Bedrock client. */
public final class NaturalArchitectureRouteWitness {
    record Spec(String root,String feature,int width,int padding,int salt){}
    record Pos(int x,int y,int z){}
    record Point(int x,int z){}
    record Goal(String label,Pos pos){}
    record Shape(Map<Pos,BlockState> cells,List<Goal> goals,int minX,int maxX,int minY,int maxY,int minZ,int maxZ){}
    static Point rotate(int x,int z,int quarter){return switch(quarter){case 0->new Point(x,z);case 1->new Point(-z,x);case 2->new Point(-x,-z);case 3->new Point(z,-x);default->throw new AssertionError();};}
    static Pos rotated(Pos p,int quarter){Point q=rotate(p.x,p.z,quarter);return new Pos(q.x,p.y,q.z);}
    static Object field(Object o,String name)throws Exception{var f=o.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(o);}
    static boolean fluid(BlockState b){String id=NativeTidalTerrain.id(b);return id.equals("minecraft:water")||id.equals("minecraft:lava")||id.equals("minecraft:flowing_water")||id.equals("minecraft:flowing_lava");}
    static boolean passable(BlockState b){return !b.getBlockType().isSolid()&&!fluid(b);}
    static boolean solid(BlockState b){return b.getBlockType().isSolid()&&!fluid(b);}
    static Shape shape(Path proof,String root,int q,PNXPlatform platform,List<Goal> goals)throws Exception{
        Map<String,BlockState> registry=new HashMap<>();Map<Pos,BlockState> cells=new HashMap<>();int minX=999,maxX=-999,minY=999,maxY=-999,minZ=999,maxZ=-999;
        try(var r=new BufferedReader(new InputStreamReader(new GZIPInputStream(Files.newInputStream(proof.resolve(root+".tsv.gz")))))){
            for(String l;(l=r.readLine())!=null;){String[] t=l.split("\t");Pos p=rotated(new Pos(Integer.parseInt(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2])),q);BlockState state=registry.computeIfAbsent(t[3],platform.getWorldHandle()::createBlockState);
                if(cells.put(p,state)!=null)throw new IOException("duplicate authored cell");minX=Math.min(minX,p.x);maxX=Math.max(maxX,p.x);minY=Math.min(minY,p.y);maxY=Math.max(maxY,p.y);minZ=Math.min(minZ,p.z);maxZ=Math.max(maxZ,p.z);}
        }
        if(cells.isEmpty()||cells.size()>2_000_000||maxX-minX>512||maxZ-minZ>512||maxY-minY>384)throw new IOException("bounded authored shape required");
        return new Shape(cells,goals.stream().map(g->new Goal(g.label,rotated(g.pos,q))).toList(),minX,maxX,minY,maxY,minZ,maxZ);
    }
    static BlockState at(Shape shape,WritableWorld world,int ox,int oy,int oz,Pos p){BlockState b=shape.cells.get(p);return b!=null?b:world.getBlockState(ox+p.x,oy+p.y,oz+p.z);}
    static boolean walk(Shape s,WritableWorld w,int x,int y,int z,Pos p){
        return p.x>=s.minX-1&&p.x<=s.maxX+1&&p.z>=s.minZ-1&&p.z<=s.maxZ+1&&p.y>=s.minY&&p.y<=s.maxY+1&&solid(at(s,w,x,y,z,new Pos(p.x,p.y-1,p.z)))&&passable(at(s,w,x,y,z,p))&&passable(at(s,w,x,y,z,new Pos(p.x,p.y+1,p.z)));
    }
    static Set<Pos> route(Shape s,WritableWorld w,int x,int y,int z){
        Pos start=s.goals.getFirst().pos;Set<Pos> seen=new HashSet<>();ArrayDeque<Pos> todo=new ArrayDeque<>();if(walk(s,w,x,y,z,start)){seen.add(start);todo.add(start);}
        int[][] horizontal={{1,0},{-1,0},{0,1},{0,-1}};
        while(!todo.isEmpty()){
            Pos p=todo.removeFirst();for(int[] d:horizontal)for(int dy:new int[]{0,-1,1}){
                Pos q=new Pos(p.x+d[0],p.y+dy,p.z+d[1]);if(seen.contains(q)||!walk(s,w,x,y,z,q))continue;
                if(dy==1&&!passable(at(s,w,x,y,z,new Pos(p.x,p.y+2,p.z))))continue;
                if(dy==-1&&!passable(at(s,w,x,y,z,new Pos(q.x,q.y+2,q.z))))continue;
                seen.add(q);todo.add(q);if(seen.size()>500_000)throw new IllegalStateException("bounded route search exceeded");
            }
        }return seen;
    }
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception{
        if(args.length!=3&&(args.length!=4||!Set.of("--study09","--study10","--study11","--flagship-rift","--flagship-echo","--flagship-forge","--flagship-eclipse","--flagship-suspended").contains(args[3])))throw new IllegalArgumentException("proof dir, goals TSV, new output TSV [--study09|--study10|--study11|--flagship-rift|--flagship-echo|--flagship-forge|--flagship-eclipse|--flagship-suspended]");Path proof=Path.of(args[0]),goalsPath=Path.of(args[1]),out=Path.of(args[2]);
        Map<String,List<Goal>> goalMap=new LinkedHashMap<>();for(String l:Files.readAllLines(goalsPath)){String[] t=l.split("\t");goalMap.computeIfAbsent(t[0],k->new ArrayList<>()).add(new Goal(t[1],new Pos(Integer.parseInt(t[2]),Integer.parseInt(t[3]),Integer.parseInt(t[4]))));}
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();if(loaded.size()!=1)throw new AssertionError("pack count");var pack=loaded.iterator().next();var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();
        var stage=pack.getStages().stream().filter(s->s instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();
        int resolution=(Integer)field(stage,"resolution");if(resolution<=0||16%resolution!=0)throw new AssertionError("stage resolution");
        boolean blend=(Boolean)field(stage,"doBlending");double amplitude=(Double)field(stage,"blendAmplitude");NoiseSampler sampler=(NoiseSampler)field(stage,"blendSampler");var key=(PropertyKey)field(stage,"biomeFeaturesKey");
        Map<String,Feature> nativeFeatures=new HashMap<>();for(var biome:provider.getBiomes()){
            var props=biome.getContext().get(key);Map<?,?> stageMap=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);var items=(List<?>)stageMap.get(stage);if(items==null)continue;for(var item:items){Feature f=(Feature)item;nativeFeatures.put(f.getID(),f);}
        }
        try(var writer=Files.newBufferedWriter(out,StandardOpenOption.CREATE_NEW)){
            writer.write("root\tseed\tx\ty\tz\tbiome\tquarter\toccupied_overlap\tauthored_air_solid_overlap\tfoundation_columns\tunsupported_columns\tmaxGap\tgoal_pass\tgoal_total\treachable_cells\tfailed_goals\tbase_chunks\n");
            var specs=args.length==4&&args[3].equals("--flagship-suspended")?List.of(new Spec("fantasy_worldheart_suspended_forge","FANTASY_WORLDHEART_SUSPENDED_FORGES",2432,256,55109)):args.length==4&&args[3].equals("--flagship-eclipse")?List.of(new Spec("fantasy_sky_burial","FANTASY_SKY_BURIALS",1408,128,51115)):args.length==4&&args[3].equals("--flagship-forge")?List.of(new Spec("fantasy_basalt_furnace","FANTASY_BASALT_FURNACES",1088,128,51018)):args.length==4&&args[3].equals("--flagship-echo")?List.of(new Spec("fantasy_echo_labyrinth","FANTASY_ECHO_LABYRINTHS",1408,128,48600)):args.length==4&&args[3].equals("--flagship-rift")?List.of(new Spec("fantasy_astral_gate","FANTASY_ASTRAL_GATES",1408,128,48242)):args.length==4&&args[3].equals("--study11")?List.of(new Spec("fantasy_tidal_clock","FANTASY_TIDAL_CLOCKS",1408,128,51134)):args.length==4&&args[3].equals("--study10")?List.of(new Spec("fantasy_apothecary_hall","FANTASY_APOTHECARY_HALLS",1088,128,51009),new Spec("fantasy_canyon_station","FANTASY_CANYON_STATIONS",1088,128,51026),new Spec("fantasy_crystal_choir","FANTASY_CRYSTAL_CHOIRS",1408,128,48600)):args.length==4?List.of(new Spec("fantasy_glacial_spire_sanctuary","FANTASY_GLACIAL_SPIRE_SANCTUARIES",1408,128,49303),new Spec("fantasy_orchid_cloister","FANTASY_ORCHID_CLOISTERS",1408,128,51087),new Spec("fantasy_stepped_ziggurat","FANTASY_STEPPED_ZIGGURATS",1408,128,51124),new Spec("fantasy_rune_library","FANTASY_RUNE_LIBRARYS",1088,128,51107),new Spec("fantasy_village","FANTASY_VILLAGES",1024,96,48110)):
                List.of(new Spec("fantasy_coastal_beacon","FANTASY_COASTAL_BEACONS",1408,128,48221),new Spec("fantasy_frost_throne","FANTASY_FROST_THRONES",1408,128,48410),new Spec("fantasy_glasswind_wayhouse","FANTASY_GLASSWIND_WAYHOUSES",1408,128,52621),new Spec("fantasy_gatehouse","FANTASY_GATEHOUSES",1408,128,51057),new Spec("fantasy_bell_tower","FANTASY_BELL_TOWERS",1088,128,51020));
            for(var sp:specs){
                Feature target=nativeFeatures.get(sp.feature);if(target==null)throw new AssertionError("unregistered feature "+sp.feature);boolean foundAny=false;
                for(long seed:new long[]{20261227,20261228}){
                    boolean found=false;int width=sp.width+sp.padding;
                    for(int ring=0;ring<=35&&!found;ring++)for(int gx=-ring;gx<=ring&&!found;gx++)for(int gz=-ring;gz<=ring&&!found;gz++){
                        if(Math.max(Math.abs(gx),Math.abs(gz))!=ring)continue;Random rand=new Random((MathUtil.murmur64(MathUtil.squash(gx,gz))^seed)+sp.salt);int x=gx*width+rand.nextInt(sp.width),z=gz*width+rand.nextInt(sp.width);
                        if(!target.getDistributor().matches(x,z,seed))throw new AssertionError("actual distributor mismatch");
                        int tx=Math.floorDiv(x,resolution)*resolution,tz=Math.floorDiv(z,resolution)*resolution;
                        int blendedX=tx+(blend?(int)(sampler.noise(seed,tx,tz)*amplitude):0),blendedZ=tz+(blend?(int)(sampler.noise(seed+1,tx,tz)*amplitude):0);
                        Map<Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
                        WritableWorld world=(WritableWorld)Proxy.newProxyInstance(NaturalArchitectureRouteWitness.class.getClassLoader(),new Class[]{WritableWorld.class},(p,m,a)->{
                            if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                            return switch(m.getName()){
                                case "getSeed" -> seed;case "getPack" -> pack;case "getGenerator" -> gen;case "getBiomeProvider" -> provider;
                                case "getMinHeight" -> -64;case "getMaxHeight" -> 320;
                                case "getBlockState" -> {int bx=(Integer)a[0],by=(Integer)a[1],bz=(Integer)a[2];if(by < -64||by>319)yield air;Point ck=new Point(bx>>4,bz>>4);var cap=cache.computeIfAbsent(ck,k->{var c=new NativeTidalTerrain.Capture(air);gen.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,k.x,k.z);return c;});yield cap.getBlock(bx&15,by,bz&15);}
                                default -> throw new IllegalStateException("unexpected locator world access "+m.getName());};});
                        record Range(int min,int max,String biome,Feature feature){}var ranges=new ArrayList<Range>();
                        provider.getColumn(blendedX,blendedZ,world).forRanges(resolution,(min,max,biome)->{
                            try{var props=biome.getContext().get(key);Map<?,?> stageMap=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);var items=(List<?>)stageMap.get(stage);if(items!=null)for(var item:items){Feature f=(Feature)item;if(f.getID().equals(sp.feature))ranges.add(new Range(min,max,biome.getID(),f));}}
                            catch(ReflectiveOperationException e){throw new IllegalStateException(e);}
                        });
                        for(var range:ranges){List<Integer> ys=new ArrayList<>();range.feature.getLocator().getSuitableCoordinates(new Column<>(x,z,world).clamp(range.min,range.max)).forEach(ys::add);
                            if(ys.isEmpty())continue;int y=ys.getFirst();var structure=range.feature.getStructure(world,x,y,z);String root=structure instanceof IdentifiedStructure id?id.getID():structure instanceof StringIdentifiable id?id.getID():structure.getClass().getName();if(!root.equals(sp.root))throw new AssertionError("native root "+root);
                            for(int q=0;q<4;q++){
                                Shape s=shape(proof,sp.root,q,platform,goalMap.get(sp.root));Map<Point,Integer> bottom=new HashMap<>();int overlap=0,clearance=0,unsupported=0,maxGap=0;
                                for(var entry:s.cells.entrySet()){Pos p=entry.getKey();BlockState b=entry.getValue(),base=world.getBlockState(x+p.x,y+p.y,z+p.z);if(!b.isAir()&&p.y<=1)bottom.merge(new Point(p.x,p.z),p.y,Math::min);if(p.y>1&&solid(base)){if(b.isAir())clearance++;else overlap++;}}
                                for(var e:bottom.entrySet()){int bx=x+e.getKey().x,bz=z+e.getKey().z,by=y+e.getValue();if(!solid(world.getBlockState(bx,by,bz))&&!solid(world.getBlockState(bx,by-1,bz))){unsupported++;int gap=0;for(int yy=by-1;yy>=-64&&!solid(world.getBlockState(bx,yy,bz));yy--)gap++;maxGap=Math.max(maxGap,gap);}}
                                var seen=route(s,world,x,y,z);
                                if(sp.root.equals("fantasy_echo_labyrinth")) {
                                    // A cave locator at the origin does not prove a usable
                                    // exterior entry 57 blocks away. Audit a bounded strip
                                    // of untouched real base beyond the gate in each turn.
                                    int open=0,blocked=0,wet=0;
                                    for(int zz=-60;zz>=-67;zz--)for(int xx=-3;xx<=3;xx++){
                                        var p=rotate(xx,zz,q);
                                        BlockState feet=world.getBlockState(x+p.x,y+1,z+p.z);
                                        BlockState head=world.getBlockState(x+p.x,y+2,z+p.z);
                                        BlockState floor=world.getBlockState(x+p.x,y,z+p.z);
                                        if(fluid(feet)||fluid(head))wet++;
                                        else if(passable(feet)&&passable(head)&&solid(floor))open++;
                                        else if(solid(feet)||solid(head))blocked++;
                                    }
                                    System.out.printf("ECHO_EXTERIOR_ENTRY seed=%d x=%d y=%d z=%d q=%d walkable=%d/56 solid=%d wet=%d%n",seed,x,y,z,q,open,blocked,wet);
                                }
                                var failed=s.goals.stream().filter(g->!seen.contains(g.pos)).map(Goal::label).toList();writer.write(String.join("\t",sp.root,""+seed,""+x,""+y,""+z,range.biome,""+q,""+overlap,""+clearance,""+bottom.size(),""+unsupported,""+maxGap,""+(s.goals.size()-failed.size()),""+s.goals.size(),""+seen.size(),String.join(";",failed),""+cache.size())+"\n");writer.flush();
                            }found=true;foundAny=true;break;
                        }
                    }
                    if(!found)System.out.println("NO_SITE_IN_BOUNDED_SAMPLE "+sp.root+" seed="+seed);
                }
                System.out.printf("NATIVE_ARCHITECTURE_ROUTE_SITE %s observed=%s (base terrain only; q0 is natural stage orientation)%n",sp.root,foundAny);
            }
        }
    }
}
