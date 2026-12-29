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
public final class RegisteredBorealPierSearch {
    static final String ROOT="fantasy_snow_labyrinth", FEATURE="FANTASY_SNOW_LABYRINTHS";
    static final int WIDTH=1408,PADDING=128,SALT=51117;
    private static final Set<String> STABLE=Set.of("stone","deepslate","dirt","coarse_dirt","grass_block","dirt_with_roots",
            "moss_block","andesite","diorite","granite","tuff","calcite","clay","sandstone","red_sandstone","terracotta",
            "mud","packed_mud","podzol","mycelium","cobblestone","blackstone","basalt","smooth_basalt","pale_moss_block","smooth_sandstone","white_terracotta","light_gray_terracotta","yellow_concrete","yellow_terracotta","orange_terracotta","packed_ice","blue_ice","snow_block","rooted_dirt");
    private static boolean stableBearing(BlockState state){
        String id=state.getAsString(false);
        return solid(state)&&id.startsWith("minecraft:")&&STABLE.contains(id.substring(10));
    }
    record Pad(int x,int y,int z,int width,int distance){}
    static final Set<String> LOOSE=Set.of("minecraft:air","minecraft:gravel","minecraft:sand","minecraft:red_sand");
    static Map<Integer,List<Pad>> pads(Path proof,Map<Point,Integer> bottoms,Shape shape)throws Exception{
        return pads(proof,bottoms,shape,11423,258,false);
    }
    static Map<Integer,List<Pad>> pads(Path proof,Map<Point,Integer> bottoms,Shape shape,int expectedCells,int expectedGroups,boolean allowSingleLayer)throws Exception{
        var groups=new TreeMap<Integer,List<Pad>>();
        Map<Integer,Set<Pos>> cells=new TreeMap<>();Set<Pos> seen=new HashSet<>(),doubleLayer=new HashSet<>();
        for(String line:Files.readAllLines(proof.resolve("slab_cells.tsv"))){
            var t=line.split("\t");int i=Integer.parseInt(t[0]);Pos p=new Pos(Integer.parseInt(t[1]),Integer.parseInt(t[2]),Integer.parseInt(t[3]));
            must(Objects.equals(bottoms.get(new Point(p.x(),p.z())),p.y())&&seen.add(p),"not an exact unique bottom");
            must(solid(shape.cells().get(p)),"solid slab");
            var next=shape.cells().get(new Pos(p.x(),p.y()+1,p.z()));if(next!=null&&solid(next))doubleLayer.add(p);
            else must(allowSingleLayer,"two solid slab layers");
            cells.computeIfAbsent(i,k->new HashSet<>()).add(p);
        }
        must(seen.size()==expectedCells,"all slab cells represented");
        Map<Pos,Integer> reserved=new HashMap<>();
        for(String line:Files.readAllLines(proof.resolve("piers.tsv"))){
            var t=Arrays.stream(line.split("\t")).mapToInt(Integer::parseInt).toArray();
            int i=t[0],y=t[1],j=t[2],x=t[3],z=t[4],w=t[5],d=t[6];
            var list=groups.computeIfAbsent(i,k->new ArrayList<>());must(j==list.size()&&(w==1||w==2)&&d<=12,"bounded pad options");
            Pad pad=new Pad(x,y,z,w,d);list.add(pad);
            if(allowSingleLayer&&cells.get(i).stream().anyMatch(p->!doubleLayer.contains(p)))
                must(cells.get(i).size()==1&&w==1&&d==0&&j==0,"single layer requires exact individual bearing");
            var q=new ArrayDeque<Pos>();var distance=new HashMap<Pos,Integer>();
            for(int dx=0;dx<w;dx++)for(int dz=0;dz<w;dz++){
                Pos p=new Pos(x+dx,y,z+dz);
                must(seen.contains(p),"pad not in slab");Integer prior=reserved.putIfAbsent(p,i);must(prior==null||prior==i,"pad overlap");
                for(int depth=1;depth<=12;depth++)must(!shape.cells().containsKey(new Pos(p.x(),y-depth,p.z())),"support overlaps authored cell");
                distance.put(p,0);q.add(p);
            }
            while(!q.isEmpty()){
                Pos p=q.remove();int n=distance.get(p);if(n==12)continue;
                for(Pos next:List.of(new Pos(p.x()+1,y,p.z()),new Pos(p.x()-1,y,p.z()),new Pos(p.x(),y,p.z()+1),new Pos(p.x(),y,p.z()-1)))
                    if(doubleLayer.contains(next)&&distance.putIfAbsent(next,n+1)==null)q.add(next);
            }
            int measured=cells.get(i).stream().mapToInt(p->distance.getOrDefault(p,999)).max().orElseThrow();
            must(measured==d&&measured<=12,"invalid connected slab distance "+i+" "+measured+" "+d);
        }
        must(groups.keySet().equals(cells.keySet())&&groups.size()==expectedGroups,"all exact groups covered");
        return groups;
    }
    static int expectedSupport(Map<Integer,List<Pad>> groups,java.util.function.Function<Pos,BlockState> base,Map<Pos,BlockState> expected,BlockState masonry){
        return expectedSupport(groups,base,expected,masonry,RegisteredBorealPierSearch::stableBearing);
    }
    static int expectedSupport(Map<Integer,List<Pad>> groups,java.util.function.Function<Pos,BlockState> base,Map<Pos,BlockState> expected,BlockState masonry,java.util.function.Predicate<BlockState> bearing){
        int count=0;
        for(var group:groups.values()){
            List<Pos> selected=null;
            for(var p:group){
                var trial=new ArrayList<Pos>();boolean viable=true;
                for(int dx=0;dx<p.width();dx++)for(int dz=0;dz<p.width();dz++){
                    boolean supported=false;
                    for(int d=1;d<=13;d++){
                        Pos at=new Pos(p.x()+dx,p.y()-d,p.z()+dz);BlockState state=base.apply(at);
                        if(bearing.test(state)){supported=true;break;}
                        if(!LOOSE.contains(state.getAsString(false)))break;
                        if(d<=12)trial.add(at);
                    }
                    if(!supported)viable=false;
                }
                if(viable){selected=trial;break;}
            }
            if(selected==null)return -1;
            for(Pos p:selected){must(expected.put(p,masonry)==null,"overlapping support");count++;}
        }
        return count;
    }
    record ApproachResult(int end,int footing,int added){}
    static final int[] ENDS={0,1,-1,2,-2,3,-3,4,-4,5,-5,6,-6,7,-7,8,-8};
    static int floorAt(int end,int z,int entry){return (int)Math.round(end*(z-entry)/11.0);}
    static boolean dry(BlockState b){return stableBearing(b)||LOOSE.contains(b.getAsString(false));}
    static boolean air(BlockState b){return b.getAsString(false).equals("minecraft:air");}
    static ApproachResult expectedApproach(java.util.function.Function<Pos,BlockState> base,Map<Pos,BlockState> expected,PNXPlatform platform){
        return expectedApproach(base,expected,platform,69);
    }
    static ApproachResult expectedApproach(java.util.function.Function<Pos,BlockState> base,Map<Pos,BlockState> expected,PNXPlatform platform,int entry){
        return expectedApproach(base,expected,platform,entry,RegisteredBorealPierSearch::stableBearing,false);
    }
    static ApproachResult expectedApproach(java.util.function.Function<Pos,BlockState> base,Map<Pos,BlockState> expected,PNXPlatform platform,int entry,java.util.function.Predicate<BlockState> bearing,boolean authoredEntry){
        java.util.function.Predicate<BlockState> dry=b->bearing.test(b)||LOOSE.contains(b.getAsString(false));
        final int exit=entry+12;
        var handle=platform.getWorldHandle();var masonry=handle.createBlockState("minecraft:polished_deepslate");var quartz=handle.createBlockState("minecraft:smooth_quartz");var lantern=handle.createBlockState("minecraft:sea_lantern");var clear=handle.air();
        for(int end:ENDS){
            boolean viable=true;var supports=new ArrayList<Pos>();
            for(int x=-1;x<=1;x++){
                boolean lane=false;
                for(int feet:new int[]{end+1,end+2,end}){
                    if(bearing.test(base.apply(new Pos(x,feet-1,exit)))&&air(base.apply(new Pos(x,feet,exit)))&&air(base.apply(new Pos(x,feet+1,exit)))
                            &&(feet!=end||air(base.apply(new Pos(x,feet+2,exit)))))lane=true;
                }
                if(!lane)viable=false;
            }
            if(!authoredEntry)for(int x=-2;x<=2;x++)for(int y=1;y<=3;y++)if(!dry.test(base.apply(new Pos(x,y,entry))))viable=false;
            for(int z=entry+1;z<exit;z++){
                int y=floorAt(end,z,entry);
                for(int x=-2;x<=2;x++){
                    for(int dy=0;dy<=3;dy++)if(!dry.test(base.apply(new Pos(x,y+dy,z))))viable=false;
                    boolean stable=false;
                    for(int d=1;d<=13;d++){
                        Pos p=new Pos(x,y-d,z);var b=base.apply(p);
                        if(bearing.test(b)){stable=true;break;}
                        if(!LOOSE.contains(b.getAsString(false)))break;
                        if(d<=12)supports.add(p);
                    }
                    if(!stable)viable=false;
                }
            }
            if(!viable)continue;
            for(Pos p:supports)must(expected.put(p,masonry)==null,"approach support overlaps authored cells");
            if(!authoredEntry)for(int x=-2;x<=2;x++)for(int y=1;y<=3;y++)must(expected.put(new Pos(x,y,entry),clear)==null,"forecourt headroom overlaps");
            for(int z=entry+1;z<exit;z++){
                int y=floorAt(end,z,entry);
                for(int x=-2;x<=2;x++){
                    must(expected.put(new Pos(x,y,z),Math.abs(x)==2?masonry:quartz)==null,"approach floor overlap");
                    for(int dy=1;dy<=3;dy++){
                        BlockState b=Math.abs(x)==2&&dy==1&&z<exit-1?(z==entry+3||z==entry+7?lantern:masonry):clear;
                        must(expected.put(new Pos(x,y+dy,z),b)==null,"approach clearance overlap");
                    }
                }
            }
            return new ApproachResult(end,supports.size(),authoredEntry?220:235);
        }
        return null;
    }
    record Range(int min,int max,String biome,Feature feature){}
    record Result(boolean placed,int unsupported,int goals,long reads,int writes,int support,int chunks,String last){}
    static void must(boolean condition,String detail){if(!condition)throw new AssertionError(detail);}

    @SuppressWarnings({"rawtypes","unchecked"})
    public static void main(String[] args)throws Exception{
        boolean dragon=args.length>=5&&Set.of("--dragon","--dragon-exact").contains(args[4]);
        boolean dragonExact=dragon&&!args[4].equals("--dragon");
        boolean hourglass=args.length>=5&&Set.of("--hourglass-exact","--hourglass-prairie").contains(args[4]);
        boolean prairie=hourglass&&args[4].equals("--hourglass-prairie");
        boolean astral=args.length>=5&&args[4].equals("--astral-sky");
        boolean engineered=astral||dragon||hourglass||args.length>=5&&args[4].equals("--deluxe-northern-engineered");
        boolean northern=engineered||args.length>=5&&args[4].equals("--deluxe-northern");
        must(northern,"private deluxe northern pier diagnostic only");
        if(args.length!=5&&args.length!=9)throw new IllegalArgumentException("Boreal proof, pier proof, new TSV, sites-per-seed (1..48), --deluxe-northern [seed x z quarter]");
        boolean targeted=args.length==9;
        long wantedSeed=targeted?Long.parseLong(args[5]):0;int wantedX=targeted?Integer.parseInt(args[6]):0,wantedZ=targeted?Integer.parseInt(args[7]):0;
        int quarter=targeted?Integer.parseInt(args[8]):0;
        must(quarter>=0&&quarter<=3,"quarter-turn range");
        Rotation rotation=switch(quarter){case 0->Rotation.NONE;case 1->Rotation.CCW_90;case 2->Rotation.CW_180;case 3->Rotation.CW_90;default->throw new AssertionError();};
        Bounds3i.QuarterTurn turn=Bounds3i.QuarterTurn.values()[quarter];
        Path proof=Path.of(args[0]),guardProof=Path.of(args[1]),out=Path.of(args[2]);
        String rootId=astral?"fantasy_astral_gate":hourglass?"fantasy_glasshouse":dragon?"fantasy_dragon_roost":ROOT;
        String featureId=astral?"FANTASY_ASTRAL_GATES":prairie?"FANTASY_CHRONOVAULT_PRAIRIE":hourglass?"FANTASY_GLASSHOUSES":dragon?"FANTASY_DRAGON_ROOSTS":northern?"FANTASY_BOREAL_CROWN_STEPPE":FEATURE;
        int width=astral?1408:prairie?2176:hourglass?1408:dragon?2048:northern?2176:WIDTH,padding=astral?128:prairie?256:hourglass?128:dragon?160:northern?256:PADDING,salt=astral?48242:prairie?59217:hourglass?48303:dragon?51041:northern?56891:SALT;
        int entry=astral?13:hourglass?75:dragon?78:69;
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
            var t=l.split("\t");must(t[0].equals(rootId),"wrong goal root");
            goals.add(new Goal(t[1],new Pos(Integer.parseInt(t[2]),Integer.parseInt(t[3]),Integer.parseInt(t[4]))));
        }
        Shape original=shape(proof,rootId,0,platform,goals);Shape shape=quarter==0?original:shape(proof,rootId,quarter,platform,goals);must(shape.cells().size()==(astral?313329:hourglass?364527:dragon?404276:northern?296000:241722)&&goals.size()==(astral?21:hourglass?26:dragon?22:northern?26:21),"exact authored geometry");
        Map<Point,Integer> bottoms=new TreeMap<>(Comparator.comparingInt(Point::x).thenComparingInt(Point::z));
        for(String l:Files.readAllLines(guardProof.resolve("bottoms.tsv"))){var t=l.split("\t");must(bottoms.put(new Point(Integer.parseInt(t[0]),Integer.parseInt(t[2])),Integer.parseInt(t[1]))==null,"duplicate footprint");}
        must(bottoms.size()==(astral?321:hourglass?16245:dragon?10622:11423),"exact footprint");
        var pads=astral?pads(guardProof,bottoms,original,321,8,true):hourglass?pads(guardProof,bottoms,original,16245,316,true):dragon?pads(guardProof,bottoms,original,10622,786,true):pads(guardProof,bottoms,original);
        var profile=astral?OrigenBoundsCatalog.requireProfile(rootId):hourglass?OrigenBoundsCatalog.requireProfile(rootId):dragonExact?OrigenBoundsCatalog.requireProfile(rootId):dragon?new ScriptBoundsProfile("overworld",rootId,
                new Bounds3i(original.minX(),original.minY()-12,original.minZ(),original.maxX(),original.maxY(),entry+11),
                new Bounds3i(original.minX(),original.minY()-13,original.minZ(),original.maxX(),original.maxY(),entry+12),
                421983,930030,0,List.of(rootId),"finite dragon guard witness only; not production catalog"):
                engineered?OrigenBoundsCatalog.requireProfile(ROOT):new ScriptBoundsProfile("overworld",ROOT,
                new Bounds3i(original.minX(),original.minY()-12,original.minZ(),original.maxX(),original.maxY(),engineered?80:original.maxZ()),
                new Bounds3i(original.minX(),original.minY()-13,original.minZ(),original.maxX(),original.maxY(),engineered?81:original.maxZ()+3),
                shape.cells().size()+bottoms.size()*12+(engineered?1000:0),1000000,0,List.of(ROOT),"finite registered locator witness only");

        if(dragonExact)must(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:711c25fe355880dfbda347c285dc0751b8a0ae5f6078c55c99b9a8b4008cafa9")&&profile.maxBlockWrites()==504595&&profile.maxBlockReads()==1114153,
                "exact generated Dragon Oath profile required");
        if(astral)must(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:f7694b86072267242acfc5267d7f4e7b58fb547e35f9ff7fa1ac3a346e922146")&&profile.maxBlockWrites()==330632&&profile.maxBlockReads()==676141,"exact Astral generated profile");
        if(hourglass)must(OrigenBoundsCatalog.PACK_SOURCE.equals(prairie?"archive-sha256:c7a60eeef0039d956a95abafd00749b1a0162769d129d82dce4276e27c240291":"archive-sha256:7c9a1f7fdff7cd8bec789cc3b540343b3dde996fbd71b51d7f3089096d01c5b9")&&profile.maxBlockWrites()==463838&&profile.maxBlockReads()==1031547,"exact Chronovault generated profile");
        if(engineered&&!dragon&&!hourglass&&!astral)must(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:1002554018ac8af0df48d8f58eeb7304a068cef5afb020a32f12e7321e41ba42")&&profile.maxBlockWrites()==375199&&profile.maxBlockReads()==832481,"exact generated engineered profile required");
        try(var writer=Files.newBufferedWriter(out,StandardOpenOption.CREATE_NEW)){
            writer.write("seed\tx\ty\tz\tbiome\tverdict\tunstable_or_unsupported_below_final_foot\tgoals\treads\twrites\tsupport\tbase_chunks\tlast_guard_read\touter_approach_lanes\tengineered_end\tengineered_architecture_cells\n");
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
                    WritableWorld locatorWorld=(WritableWorld)Proxy.newProxyInstance(RegisteredBorealPierSearch.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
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
                        for(int y:ys){
                            var script=range.feature().getStructure(locatorWorld,x,y,z);
                            String root=script instanceof IdentifiedStructure id?id.getID():script instanceof StringIdentifiable id?id.getID():script.getClass().getName();
                            must(root.equals(rootId),"wrong native selected root "+root);sites++;
                            var guard=new PlacementRuntimeGuard(profile,x,y,z,turn);
                            Map<Pos,BlockState> writes=new HashMap<>();long[] reads={0};String[] last={"-"};
                            var world=(WritableWorld)Proxy.newProxyInstance(RegisteredBorealPierSearch.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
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
                            boolean ok=script.generate(Vector3Int.of(x,y,z),world,new Random(seed),rotation);
                            int unsupported=0,reachable=0,support=0,approach=0,added=0;String endHeight="-";
                            if(!ok){guard.abort();must(writes.isEmpty(),"guard refusal left writes");}
                            else {
                                var snap=guard.complete();must(snap.writes()==writes.size(),"physical writes mismatch");
                                Map<Pos,BlockState> expected=new HashMap<>(shape.cells());
                                Map<Pos,BlockState> localSupport=new HashMap<>(original.cells());
                                support=expectedSupport(pads,p->{Pos r=rotated(p,quarter);return base.apply(new Pos(x+r.x(),y+r.y(),z+r.z()));},localSupport,masonry);
                                must(support>=0,"native success without independently selected stable pad");
                                if(engineered){
                                    var path=expectedApproach(p->{Pos r=rotated(p,quarter);return base.apply(new Pos(x+r.x(),y+r.y(),z+r.z()));},localSupport,platform,entry);
                                    must(path!=null,"native success without independently selected approach");
                                    support+=path.footing();added=path.added();endHeight=""+path.end();
                                }
                                for(var e:localSupport.entrySet())if(!original.cells().containsKey(e.getKey()))
                                    must(expected.put(rotated(e.getKey(),quarter),e.getValue())==null,"rotated support overlaps authored block");
                                must(expected.size()==writes.size(),"geometry/support cardinality");
                                int actors=0;for(var e:writes.entrySet()){
                                    var want=expected.get(e.getKey());must(want!=null&&NativeTidalTerrain.id(want).equals(NativeTidalTerrain.id(e.getValue())),"actual guarded cell mismatch "+e.getKey());
                                    if(e.getValue() instanceof PNXBlockEntityState)actors++;
                                }
                                must(actors==(dragon||hourglass||astral?11:9),"native actor count");
                                int minX=shape.minX(),maxX=shape.maxX(),minZ=shape.minZ(),maxZ=shape.maxZ();
                                if(engineered){for(Pos p:writes.keySet()){minX=Math.min(minX,p.x());maxX=Math.max(maxX,p.x());minZ=Math.min(minZ,p.z());maxZ=Math.max(maxZ,p.z());}}
                                var placed=new Shape(writes,shape.goals(),minX,maxX,shape.minY()-12,shape.maxY(),minZ,maxZ);
                                var visited=route(placed,locatorWorld,x,y,z);
                                reachable=(int)shape.goals().stream().filter(g->visited.contains(g.pos())).count();
                                // Separate terrain approach, three lanes beyond the authored forecourt.
                                var approachShape=new Shape(writes,shape.goals(),minX-4,maxX+4,shape.minY()-12,shape.maxY(),minZ-4,maxZ+4);
                                var approachVisited=route(approachShape,locatorWorld,x,y,z);
                                for(int lane=-1;lane<=1;lane++){
                                    boolean accessible=false;
                                    for(int fy=engineered?-9:-3;fy<=(engineered?10:5);fy++)if(approachVisited.contains(rotated(new Pos(lane,fy,engineered?entry+12:72),quarter)))accessible=true;
                                    if(accessible)approach++;
                                }
                                System.out.printf("%s_OUTER_APPROACH seed=%d x=%d z=%d q=%d lanes=%d/3%n",astral?"ASTRAL_SKY":hourglass?"CHRONOVAULT":dragon?"DRAGON":"BOREAL",seed,x,z,quarter,approach);

                            }
                            String verdict=!ok?"REFUSED":unsupported==0&&reachable==goals.size()&&approach==3?"GUARD_AND_ROUTE_PASS":unsupported==0&&reachable==goals.size()?"INTERNAL_ROUTE_PASS_OUTER_OPEN":"GUARD_PASS_BEARING_OR_ROUTE_OPEN";
                            writer.write(String.join("\t",""+seed,""+x,""+y,""+z,range.biome(),verdict,""+unsupported,""+reachable,""+reads[0],""+writes.size(),""+support,""+cache.size(),ok?"-":last[0],""+approach,endHeight,""+added)+"\n");writer.flush();
                            if(verdict.equals("GUARD_AND_ROUTE_PASS")){accepted++;break SEARCH;}
                            if(sites>=cap)break SEARCH;
                        }
                    }
                }
                System.out.printf("REGISTERED_%s_SEARCH seed=%d grid=%d exactLocatorSites=%d accepted=%d%n",astral?"ASTRAL_SKY":hourglass?"CHRONOVAULT":dragon?"DRAGON":"BOREAL",seed,grid,sites,accepted);
            }
        }
    }
}
