package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.noise.NoiseSampler;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.registry.key.StringIdentifiable;
import com.dfsek.terra.api.structure.IdentifiedStructure;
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

import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import java.util.function.Function;

import static org.powernukkitx.terra.NaturalArchitectureRouteWitness.*;

/** Exact native wet preflight and genuine blended registered sites. No native
 * block placement in a real world or claimed player swimming/mob-spawn proof. */
public final class LeviathanWetGuardWitness {
    static final String ROOT="fantasy_leviathan_cage",FEATURE="FANTASY_LEVIATHAN_CAGES";
    static final int WIDTH=944,PADDING=128,SALT=48600;
    static final Set<String> WET=Set.of("minecraft:water","minecraft:flowing_water");
    static final Set<String> GEO=Set.of("stone","deepslate","dirt","coarse_dirt","clay","sandstone","red_sandstone","terracotta","mud","packed_mud","andesite","diorite","granite","tuff","calcite","blackstone","basalt","smooth_basalt","obsidian","prismarine","prismarine_bricks","dark_prismarine");
    static void must(boolean condition,String message){if(!condition)throw new AssertionError(message);}
    static boolean wet(BlockState b){return WET.contains(b.getAsString(false));}
    static boolean geo(BlockState b){String s=b.getAsString(false);return s.startsWith("minecraft:")&&GEO.contains(s.substring(10));}
    record ShapeData(Shape shape,Set<Pos> route,Set<Point> feet){}
    record Result(boolean placed,int supports,int actors,long reads,int writes,String last){}
    record Range(int min,int max,String biome,Feature feature){}
    static final Set<String> LOOSE=Set.of("minecraft:sand","minecraft:red_sand","minecraft:gravel");
    record Fit(boolean feasible,String cause,int fill){}
    // Diagnostic only: evaluate unchanged authored geometry at bounded offsets
    // against detached actual terrain BEFORE authoring a new placement policy.
    static Fit fit(ShapeData d,int ox,int oy,int oz,Function<Pos,BlockState> base){
        if(oy-17 < -64 || oy+d.shape().maxY()>60||!wet(base.apply(new Pos(ox,oy+60,oz))))return new Fit(false,"vertical-limit-or-roof-water",0);
        for(Pos p:d.shape().cells().keySet())if(p.y()>0){
            BlockState b=base.apply(new Pos(ox+p.x(),oy+p.y(),oz+p.z()));
            if(!wet(b))return new Fit(false,"superstructure "+p+" "+b.getAsString(false),0);
        }
        for(Pos p:d.route()){
            BlockState b=base.apply(new Pos(ox+p.x(),oy+p.y(),oz+p.z()));
            if(!wet(b))return new Fit(false,"route "+p+" "+b.getAsString(false),0);
        }
        int fill=0;for(Point p:d.feet()){
            BlockState b=base.apply(new Pos(ox+p.x(),oy,oz+p.z()));
            if(!wet(b)&&!geo(b)&&!LOOSE.contains(b.getAsString(false)))return new Fit(false,"foot "+p+" "+b.getAsString(false),fill);
            int depth=1;
            for(;depth<=16;depth++){
                b=base.apply(new Pos(ox+p.x(),oy-depth,oz+p.z()));
                if(!wet(b)&&!LOOSE.contains(b.getAsString(false)))break;
                fill++;
            }
            if(depth==17)b=base.apply(new Pos(ox+p.x(),oy-17,oz+p.z()));
            if(!geo(b))return new Fit(false,"bearing "+p+" depth="+depth+" "+b.getAsString(false),fill);
        }
        return new Fit(true,"dry-stable-bearing-underwater",fill);
    }
    static ShapeData data(Path proof,PNXPlatform platform,int q)throws Exception {
        List<Goal> goals=new ArrayList<>();
        for(String l:Files.readAllLines(proof.resolve("goals.tsv"))){
            var t=l.split("\t");must(t[0].equals(ROOT),"wrong root");
            goals.add(new Goal(t[1],new Pos(Integer.parseInt(t[2]),Integer.parseInt(t[3]),Integer.parseInt(t[4]))));
        }
        var shape=shape(proof,ROOT,q,platform,goals);must(goals.size()==24,"goal count");
        Set<Pos> route=new HashSet<>();
        for(String l:Files.readAllLines(proof.resolve("wet-routes.tsv"))){
            var t=l.split("\t");route.add(rotated(new Pos(Integer.parseInt(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2])),q));
        }
        Set<Point> feet=new HashSet<>();
        for(String l:Files.readAllLines(proof.resolve("footing.tsv"))){
            var t=l.split("\t");feet.add(rotate(Integer.parseInt(t[0]),Integer.parseInt(t[1]),q));
        }
        must(route.stream().noneMatch(shape.cells()::containsKey),"route obstruction");
        must(feet.stream().allMatch(p->shape.cells().containsKey(new Pos(p.x(),0,p.z()))),"foot geometry");
        return new ShapeData(shape,route,feet);
    }
    static Rotation rotation(int q){return switch(q){case 0->Rotation.NONE;case 1->Rotation.CCW_90;case 2->Rotation.CW_180;case 3->Rotation.CW_90;default->throw new AssertionError();};}
    static Result test(Structure script,PNXPlatform platform,com.dfsek.terra.api.config.ConfigPack pack,
            com.dfsek.terra.api.world.chunk.generation.ChunkGenerator generator,ShapeData d,
            ScriptBoundsProfile profile,long seed,int ox,int oy,int oz,int q,Function<Pos,BlockState> base,boolean adaptive)throws Exception{
        var guard=new PlacementRuntimeGuard(profile,ox,oy,oz,Bounds3i.QuarterTurn.values()[q]);
        var writes=new HashMap<Pos,BlockState>();String[] last={"-"};long[] reads={0};
        var world=(WritableWorld)Proxy.newProxyInstance(LeviathanWetGuardWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
            if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
            return switch(m.getName()){
                case "getSeed"->seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->pack.getBiomeProvider();
                case "getMinHeight"->-64;case "getMaxHeight"->320;
                case "getBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeRead(x,y,z,true);reads[0]++;
                    Pos local=new Pos(x-ox,y-oy,z-oz);BlockState state=writes.get(local);if(state==null)state=base.apply(new Pos(x,y,z));last[0]=local+":"+state.getAsString(false);yield state;}
                case "setBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeWrite(x,y,z);guard.beforeImplicitWriteRead(x,y,z,true);
                    must(writes.put(new Pos(x-ox,y-oy,z-oz),(BlockState)a[3])==null,"duplicate write");yield null;}
                default->throw new IllegalStateException("unknown guard access "+m.getName());};
        });
        int chosen=0;boolean feasible=false;
        if(adaptive)for(int lift:new int[]{0,4,8,12,16}){
            if(fit(d,ox,oy+lift,oz,base).feasible()){chosen=lift;feasible=true;break;}
        }
        boolean ok=script.generate(Vector3Int.of(ox,oy,oz),world,new Random(seed),rotation(q));
        if(adaptive)must(feasible==ok,"independent adaptive preflight differs: "+feasible+" / "+ok+" "+last[0]);
        if(!ok){guard.abort();must(writes.isEmpty(),"guard refusal left writes");return new Result(false,0,0,reads[0],0,last[0]);}
        var snap=guard.complete();must(snap.writes()==writes.size(),"physical writes mismatch");
        var expected=new HashMap<Pos,BlockState>();int supports=0;
        for(var e:d.shape().cells().entrySet()){Pos p=e.getKey();expected.put(new Pos(p.x(),p.y()+chosen,p.z()),e.getValue());}
        int limit=adaptive?16:12;
        var masonry=platform.getWorldHandle().createBlockState("minecraft:prismarine_bricks");
        for(Point p:d.feet()){
            int depth=1;
            for(;depth<=limit;depth++){
                BlockState b=base.apply(new Pos(ox+p.x(),oy+chosen-depth,oz+p.z()));
                if(!wet(b)&&!(adaptive&&LOOSE.contains(b.getAsString(false))))break;
                must(expected.put(new Pos(p.x(),chosen-depth,p.z()),masonry)==null,"support replaces authored geometry");supports++;
            }
            must(geo(base.apply(new Pos(ox+p.x(),oy+chosen-depth,oz+p.z()))),"bearing not stable");
        }
        must(expected.size()==writes.size(),"unexpected support/write count");
        int actors=0;for(var e:writes.entrySet()){
            var want=expected.get(e.getKey());must(want!=null&&NativeTidalTerrain.id(want).equals(NativeTidalTerrain.id(e.getValue())),"actual guarded block mismatch "+e.getKey());
            if(e.getValue() instanceof PNXBlockEntityState)actors++;
        }
        must(actors==10,"native actor count");
        for(Pos p:d.route())must(!writes.containsKey(new Pos(p.x(),p.y()+chosen,p.z()))&&wet(base.apply(new Pos(ox+p.x(),oy+p.y()+chosen,oz+p.z()))),"wet route blocked "+p);
        return new Result(true,supports,actors,reads[0],writes.size(),adaptive?"lift="+chosen:"-");
    }
    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception{
        if(args.length!=3&&args.length!=6||!Set.of("controls","natural","fit","adaptive-controls","adaptive-natural").contains(args[2]))
            throw new IllegalArgumentException("proof new TSV controls|natural|fit|adaptive-controls|adaptive-natural [seed x z]");
        boolean targeted=args.length==6;must(!targeted||args[2].equals("adaptive-natural"),"target only in adaptive-natural");
        long selectedSeed=targeted?Long.parseLong(args[3]):0;int selectedX=targeted?Integer.parseInt(args[4]):0,selectedZ=targeted?Integer.parseInt(args[5]):0;
        Path proof=Path.of(args[0]),out=Path.of(args[1]);
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();must(loaded.size()==1,"pack count");
        var pack=loaded.iterator().next();var provider=pack.getBiomeProvider();var generator=pack.getGeneratorProvider().newInstance(pack);
        var handle=platform.getWorldHandle();var water=handle.createBlockState("minecraft:water");var stone=handle.createBlockState("minecraft:stone");
        var lava=handle.createBlockState("minecraft:lava");var air=handle.air();var script=pack.getRegistry(Structure.class).getByID(ROOT).orElseThrow();
        ShapeData[] shapes=new ShapeData[4];for(int q=0;q<4;q++)shapes[q]=data(proof,platform,q);
        var s=shapes[0].shape();
        boolean adaptive=args[2].startsWith("adaptive-");
        var profile=new ScriptBoundsProfile("overworld",ROOT,
                new Bounds3i(s.minX(),adaptive?-16:-12,Math.min(s.minZ(),-78),s.maxX(),s.maxY()+(adaptive?16:0),s.maxZ()),
                new Bounds3i(s.minX(),adaptive?-17:-13,Math.min(s.minZ(),-78),s.maxX(),s.maxY()+(adaptive?18:0),s.maxZ()),
                s.cells().size()+shapes[0].feet().size()*(adaptive?16:12),adaptive?1000000:300000,0,List.of(ROOT),"wet guard isolated witness");
        try(var writer=Files.newBufferedWriter(out,StandardOpenOption.CREATE_NEW)){
            boolean fitScan=args[2].equals("fit");
            writer.write(fitScan?"seed\tx\toriginal_y\tz\tbiome\tlift\tfeasible\tfill\tcause\n":"scenario\tseed\tx\ty\tz\tquarter\tbiome\tplaced\treads\twrites\tsupport\tactors\tlast_read\n");
            if(args[2].endsWith("controls")){
                for(int q=0;q<4;q++){
                    ShapeData d=shapes[q];Point first=d.feet().stream().filter(f->d.shape().cells().containsKey(new Pos(f.x(),1,f.z()))).findFirst().orElseThrow();Pos obstruction=d.route().iterator().next();Pos rock=d.shape().cells().keySet().stream().filter(c->c.y()>5).findFirst().orElseThrow();
                    for(String mode:adaptive?List.of("wet-flat","wet-gap","lift","dry-lane","upper-rock","deep-gap","foot-lava"):List.of("wet-flat","wet-gap","dry-lane","upper-rock","deep-gap","foot-lava")){
                        int oy=adaptive?-20:0;
                        Function<Pos,BlockState> base=worldPos->{
                            Pos p=new Pos(worldPos.x(),worldPos.y()-oy,worldPos.z());
                            if(mode.equals("dry-lane")&&p.x()==obstruction.x()&&p.z()==obstruction.z()&&(adaptive?p.y()>=obstruction.y()&&p.y()<=obstruction.y()+16:p.y()==obstruction.y()))return air;
                            if(mode.equals("upper-rock")&&p.x()==rock.x()&&p.z()==rock.z()&&(adaptive?p.y()>=rock.y()&&p.y()<=rock.y()+16:p.y()==rock.y()))return stone;
                            if(mode.equals("lift")&&p.y()==1&&p.x()==first.x()&&p.z()==first.z())return stone;
                            if(p.x()==first.x()&&p.z()==first.z()){
                                if(mode.equals("wet-gap")&&p.y()==-1)return water;
                                if(mode.equals("deep-gap")&&p.y()>=(adaptive?-17:-13)&&p.y()<0)return water;
                                if(mode.equals("foot-lava")&&p.y()==-1)return lava;
                            }
                            return p.y()<0?stone:water;
                        };
                        var r=test(script,platform,pack,generator,d,profile,20261228,0,oy,0,q,base,adaptive);
                        boolean yes=mode.equals("wet-flat")||mode.equals("wet-gap")||mode.equals("lift");must(r.placed()==yes,"unexpected guard "+mode+" q"+q+" "+r);
                        if(yes&&!mode.equals("lift"))must(r.supports()==(mode.equals("wet-gap")?1:0),"wrong support count");
                        if(mode.equals("lift"))must(r.last().equals("lift=4"),"expected lowest safe lift");
                        row(writer,mode,20261228,0,oy,0,q,"fixture",r);
                    }
                }
                return;
            }
            var stage=pack.getStages().stream().filter(st->st instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();
            int resolution=(Integer)field(stage,"resolution");must(resolution>0&&16%resolution==0,"stage resolution");
            boolean blend=(Boolean)field(stage,"doBlending");double amplitude=(Double)field(stage,"blendAmplitude");
            NoiseSampler sampler=(NoiseSampler)field(stage,"blendSampler");var key=(PropertyKey)field(stage,"biomeFeaturesKey");
            Feature target=null;
            for(var biome:provider.getBiomes()){
                var props=biome.getContext().get(key);var stages=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);
                var items=(List<?>)stages.get(stage);if(items==null)continue;for(var item:items){Feature f=(Feature)item;if(f.getID().equals(FEATURE))target=f;}
            }
            must(target!=null,"native feature missing");
            for(long seed:new long[]{20261227,20261228}){
                if(targeted&&seed!=selectedSeed)continue;
                int grid=0,sites=0,accepted=0;
                SEARCH:for(int ring=0;ring<=28;ring++)for(int gx=-ring;gx<=ring;gx++)for(int gz=-ring;gz<=ring;gz++){
                    if(Math.max(Math.abs(gx),Math.abs(gz))!=ring)continue;grid++;
                    Random rand=new Random((MathUtil.murmur64(MathUtil.squash(gx,gz))^seed)+SALT);
                    int x=gx*(WIDTH+PADDING)+rand.nextInt(WIDTH),z=gz*(WIDTH+PADDING)+rand.nextInt(WIDTH);
                    must(target.getDistributor().matches(x,z,seed),"native distributor");
                    if(targeted&&(x!=selectedX||z!=selectedZ))continue;
                    int tx=Math.floorDiv(x,resolution)*resolution,tz=Math.floorDiv(z,resolution)*resolution;
                    int bx=tx+(blend?(int)(sampler.noise(seed,tx,tz)*amplitude):0),bz=tz+(blend?(int)(sampler.noise(seed+1,tx,tz)*amplitude):0);
                    var cache=new HashMap<Point,NativeTidalTerrain.Capture>();
                    Function<Pos,BlockState> base=p->{
                        if(p.y() < -64||p.y()>319)return air;
                        Point ck=new Point(p.x()>>4,p.z()>>4);var c=cache.computeIfAbsent(ck,k->{var v=new NativeTidalTerrain.Capture(air);generator.generateChunkData(v,new NativeTidalTerrain.World(seed),provider,k.x(),k.z());return v;});
                        return c.getBlock(p.x()&15,p.y(),p.z()&15);
                    };
                    WritableWorld location=(WritableWorld)Proxy.newProxyInstance(LeviathanWetGuardWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
                        if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                        return switch(m.getName()){
                            case "getSeed"->seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;
                            case "getMinHeight"->-64;case "getMaxHeight"->320;case "getBlockState"->base.apply(new Pos((int)a[0],(int)a[1],(int)a[2]));
                            default->throw new IllegalStateException("unknown locator access "+m.getName());};
                    });
                    var ranges=new ArrayList<Range>();
                    provider.getColumn(bx,bz,location).forRanges(resolution,(lo,hi,biome)->{
                        try{var props=biome.getContext().get(key);var stages=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);
                            var items=(List<?>)stages.get(stage);if(items!=null)for(var item:items){Feature f=(Feature)item;if(f.getID().equals(FEATURE))ranges.add(new Range(lo,hi,biome.getID(),f));}}
                        catch(ReflectiveOperationException e){throw new IllegalStateException(e);}
                    });
                    for(var range:ranges){
                        var ys=new ArrayList<Integer>();range.feature().getLocator().getSuitableCoordinates(new Column<>(x,z,location).clamp(range.min(),range.max())).forEach(ys::add);
                        for(int y:ys){
                            var chosen=range.feature().getStructure(location,x,y,z);
                            String root=chosen instanceof IdentifiedStructure id?id.getID():chosen instanceof StringIdentifiable id?id.getID():chosen.getClass().getName();
                            must(root.equals(ROOT),"wrong native selected root "+root);sites++;
                            if(fitScan){
                                for(int lift:new int[]{0,4,8,12,16}){
                                    Fit fit=fit(shapes[0],x,y+lift,z,base);
                                    writer.write(String.join("\t",""+seed,""+x,""+y,""+z,range.biome(),""+lift,""+fit.feasible(),""+fit.fill(),fit.cause())+"\n");writer.flush();
                                    if(fit.feasible()){accepted++;break SEARCH;}
                                }
                                if(sites>=32)break SEARCH;
                            }else if(targeted){
                                for(int q=0;q<4;q++){
                                    var r=test(chosen,platform,pack,generator,shapes[q],profile,seed,x,y,z,q,base,true);
                                    row(writer,"native-targeted",seed,x,y,z,q,range.biome(),r);
                                    if(r.placed())accepted++;
                                }
                                break SEARCH;
                            }else{
                                var r=test(chosen,platform,pack,generator,shapes[0],profile,seed,x,y,z,0,base,adaptive);
                                row(writer,"native",seed,x,y,z,0,range.biome(),r);
                                if(r.placed()){accepted++;break SEARCH;}if(sites>=12)break SEARCH;
                            }
                        }
                    }
                }
                if(targeted)must(sites==1,"exact requested registered locator not found");
                System.out.printf("LEVIATHAN_WET_NATIVE_SEARCH seed=%d grid=%d real_sites=%d accepted=%d%n",seed,grid,sites,accepted);
            }
        }
    }
    static void row(java.io.BufferedWriter w,String mode,long seed,int x,int y,int z,int q,String biome,Result r)throws Exception{
        w.write(String.join("\t",mode,""+seed,""+x,""+y,""+z,""+q,biome,""+r.placed(),""+r.reads(),""+r.writes(),""+r.supports(),""+r.actors(),r.last())+"\n");w.flush();
    }
}
