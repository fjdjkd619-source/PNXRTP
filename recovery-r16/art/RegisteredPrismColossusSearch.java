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

/** Actual native compiled guard, fresh detached terrain and independent
 * exact bearing+approach+full geometry and all goals. No whole scheduler or
 * other decorator collision, art or frequency acceptance claimed. */
public final class RegisteredPrismColossusSearch {
    static final String ROOT="fantasy_prism_engine",FEATURE="FANTASY_PRISM_ENGINES";
    static final int ENTRY=40,WIDTH=1408,PADDING=128,SALT=51095;
    static final Set<String> STABLE=Set.of("stone","deepslate","dirt","coarse_dirt","grass_block","dirt_with_roots","rooted_dirt","moss_block","andesite","diorite","granite","tuff","calcite","clay","sandstone","red_sandstone","terracotta","mud","packed_mud","podzol","mycelium","cobblestone","blackstone","basalt","smooth_basalt","pale_moss_block","smooth_sandstone","white_terracotta","light_gray_terracotta","yellow_concrete","yellow_terracotta","orange_terracotta","packed_ice","blue_ice","snow_block","amethyst_block","mossy_cobblestone");
    static boolean stable(BlockState b){String s=b.getAsString(false);return solid(b)&&s.startsWith("minecraft:")&&STABLE.contains(s.substring(10));}
    static boolean dry(BlockState b){return stable(b)||RegisteredBorealPierSearch.LOOSE.contains(b.getAsString(false));}
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    record Site(long seed,int x,int y,int z,int quarter,String biome){}
    record Range(int min,int max,String biome,Feature feature){}
    record Result(boolean placed,int writes,int support,int goals,int lanes,long reads,String last){}
    static Result test(Site site,Function<Pos,BlockState> base,Structure script,PNXPlatform platform,com.dfsek.terra.api.config.ConfigPack pack,
                       com.dfsek.terra.api.world.chunk.generation.ChunkGenerator generator,com.dfsek.terra.api.world.biome.generation.BiomeProvider provider,
                       Shape authored,Set<Pos> shell,Map<Integer,List<RegisteredBorealPierSearch.Pad>> pads,ScriptBoundsProfile profile)throws Exception{
        Map<Pos,BlockState> writes=new HashMap<>();long[] reads={0};String[] last={"-"};boolean[] running={true};
        var guard=new PlacementRuntimeGuard(profile,site.x,site.y,site.z,Bounds3i.QuarterTurn.values()[site.quarter]);
        var world=(WritableWorld)Proxy.newProxyInstance(RegisteredPrismColossusSearch.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
            if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
            return switch(m.getName()){
                case "getSeed"->site.seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;case "getMinHeight"->-64;case "getMaxHeight"->320;
                case "getBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];if(running[0]){guard.beforeRead(x,y,z,true);reads[0]++;}var q=rotated(new Pos(x-site.x,y-site.y,z-site.z),(4-site.quarter)%4);var b=writes.containsKey(q)?writes.get(q):base.apply(q);if(running[0])last[0]=q+"="+b.getAsString(false);yield b;}
                case "setBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeWrite(x,y,z);guard.beforeImplicitWriteRead(x,y,z,true);var q=rotated(new Pos(x-site.x,y-site.y,z-site.z),(4-site.quarter)%4);must(writes.put(q,(BlockState)a[3])==null,"duplicate write");yield null;}
                default->throw new IllegalStateException("unexpected "+m.getName());};});
        boolean ok=script.generate(Vector3Int.of(site.x,site.y,site.z),world,new Random(site.seed),new Rotation[]{Rotation.NONE,Rotation.CCW_90,Rotation.CW_180,Rotation.CW_90}[site.quarter]);running[0]=false;
        if(!ok){guard.abort();must(writes.isEmpty(),"refusal changed block(s)");return new Result(false,0,0,0,0,reads[0],last[0]);}
        var snap=guard.complete();Map<Pos,BlockState> expected=new HashMap<>(authored.cells());
        for(var p:authored.cells().keySet())must(p.y()>=5?base.apply(p).isAir():dry(base.apply(p)),"independent body proof");
        for(var p:shell)must(p.y()>=5?base.apply(p).isAir():dry(base.apply(p)),"independent exterior shell proof");
        int support=RegisteredBorealPierSearch.expectedSupport(pads,base,expected,platform.getWorldHandle().createBlockState("minecraft:polished_deepslate"),RegisteredPrismColossusSearch::stable);
        must(support>=0,"independent bearing proof");
        var approach=RegisteredBorealPierSearch.expectedApproach(base,expected,platform,ENTRY,RegisteredPrismColossusSearch::stable,true);must(approach!=null,"independent approach");support+=approach.footing();
        must(writes.keySet().equals(expected.keySet())&&snap.writes()==expected.size(),"exact write coordinates differ");int actors=0;
        for(var e:writes.entrySet()){must(NativeTidalTerrain.id(e.getValue()).equals(NativeTidalTerrain.id(expected.get(e.getKey()))),"exact native block mismatch");if(e.getValue() instanceof PNXBlockEntityState)actors++;}must(actors==11,"actual actor cardinality");
        var cells=new HashMap<Pos,BlockState>();writes.forEach((p,b)->cells.put(rotated(p,site.quarter),b));var targets=authored.goals().stream().map(g->new Goal(g.label(),rotated(g.pos(),site.quarter))).toList();
        var traversal=new Shape(cells,targets,-76,76,-25,133,-76,76);var visited=route(traversal,world,site.x,site.y,site.z);
        int goals=(int)targets.stream().filter(g->visited.contains(g.pos())).count(),lanes=0;
        for(int x=-1;x<=1;x++){boolean found=false;for(int y=-9;y<=10;y++)if(visited.contains(rotated(new Pos(x,y,ENTRY+12),site.quarter)))found=true;if(found)lanes++;}
        return new Result(true,writes.size(),support,goals,lanes,snap.reads(),"-");
    }
    @SuppressWarnings({"rawtypes","unchecked"}) public static void main(String[] args)throws Exception{
        Path proof=Path.of(args[0]),guardProof=Path.of(args[1]),out=Path.of(args[2]);int cap=Integer.parseInt(args[3]);boolean plains=args.length>=5&&args[4].equals("--plains");boolean targeted=args.length==6;var targetKeys=new HashSet<String>();var targetSeeds=new TreeSet<Long>();if(targeted)for(String row:Files.readAllLines(Path.of(args[5])).stream().skip(1).toList()){var t=row.split("\t");targetKeys.add(t[0]+"/"+t[1]+"/"+t[3]);targetSeeds.add(Long.parseLong(t[0]));}must(cap>=1&&cap<=120,"bounded search");
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var pack=platform.getConfigRegistry().entries().iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);var provider=pack.getBiomeProvider();var handle=platform.getWorldHandle();var air=handle.air();var stone=handle.createBlockState("minecraft:stone");var water=handle.createBlockState("minecraft:water");var sculk=handle.createBlockState("minecraft:sculk");
        var goals=new ArrayList<Goal>();for(String row:Files.readAllLines(proof.resolve("goals.tsv"))){var t=row.split("\t");goals.add(new Goal(t[1],new Pos(Integer.parseInt(t[2]),Integer.parseInt(t[3]),Integer.parseInt(t[4]))));}
        var authored=shape(proof,ROOT,0,platform,goals);must(authored.cells().size()==179502&&goals.size()==26,"exact authored model");
        var shell=new HashSet<Pos>();for(var row:Files.readAllLines(guardProof.resolve("shell.tsv"))){var t=row.split("\t");shell.add(new Pos(Integer.parseInt(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2])));}must(shell.size()==5817,"exact shell");
        var bottoms=new HashMap<Point,Integer>();for(var row:Files.readAllLines(guardProof.resolve("bottoms.tsv"))){var t=row.split("\t");bottoms.put(new Point(Integer.parseInt(t[0]),Integer.parseInt(t[2])),Integer.parseInt(t[1]));}
        var pads=RegisteredBorealPierSearch.pads(guardProof,bottoms,authored,5721,344,true);
        var profile=OrigenBoundsCatalog.requireProfile(ROOT);must(OrigenBoundsCatalog.PACK_SOURCE.equals(plains?"archive-sha256:ec4b2de341a1141c3ae5225938b22f4b324d9a0fd4d17e1c1ef83e7da13f7d6d":"archive-sha256:c4a9bcfde0021b877d77006e05b654f8ba6cfb5c546adcddd33a0df5a0070417")&&profile.maxBlockWrites()==240182&&profile.maxBlockReads()==548326,"exact guarded lexical bounds");
        var script=pack.getRegistry(Structure.class).getByID(ROOT).orElseThrow();
        Pos wet=authored.cells().keySet().stream().filter(p->p.y()<0).findFirst().orElseThrow();Pos blocked=authored.cells().keySet().stream().filter(p->p.y()>25).findFirst().orElseThrow();
        for(String mode:List.of("flat","gap","wet-body","protected","void-foot","wet-approach")){
            Function<Pos,BlockState> base=p->{if(mode.equals("wet-body")&&p.equals(wet)||mode.equals("wet-approach")&&p.x()==0&&p.z()==ENTRY+1&&p.y()>=-10&&p.y()<=10)return water;if(mode.equals("protected")&&p.equals(blocked))return sculk;if(mode.equals("void-foot")&&p.y()< -13)return air;return p.y()<(mode.equals("gap")?-5:0)?stone:air;};
            var r=test(new Site(20261227,0,96,0,0,mode),base,script,platform,pack,generator,provider,authored,shell,pads,profile);
            must(r.placed()==Set.of("flat","gap").contains(mode),"synthetic result "+mode+" "+r);if(r.placed())must(r.goals()==26&&r.lanes()==3,"synthetic route");System.out.println("PRISM_GUARD_CONTROL "+mode+" "+r);
        }
        var stage=pack.getStages().stream().filter(s->s instanceof StringIdentifiable i&&i.getID().equals("structures")).findFirst().orElseThrow();int resolution=(Integer)field(stage,"resolution");boolean blend=(Boolean)field(stage,"doBlending");double amplitude=(Double)field(stage,"blendAmplitude");NoiseSampler sampler=(NoiseSampler)field(stage,"blendSampler");var key=(PropertyKey)field(stage,"biomeFeaturesKey");Feature target=null;
        for(var biome:provider.getBiomes()){var props=biome.getContext().get(key);Map<?,?> stageMap=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);var items=(List<?>)stageMap.get(stage);if(items!=null)for(var item:items){Feature f=(Feature)item;if(f.getID().equals(FEATURE))target=f;}}
        must(target!=null,"registered feature");
        try(var writer=Files.newBufferedWriter(out,StandardOpenOption.CREATE_NEW)){
            writer.write("seed\tx\ty\tz\tbiome\tquarter\tplaced\twrites\tsupport\tgoals\tlanes\treads\tchunks\tlast\n");writer.flush();
            for(long seed:targeted?targetSeeds.stream().mapToLong(Long::longValue).toArray():plains?new long[]{0,1,20261227,20261228}:new long[]{20261227,20261228}){
                int grid=0,sites=0,accepted=0;
                SEARCH:for(int ring=0;ring<=(plains?64:35);ring++)for(int gx=-ring;gx<=ring;gx++)for(int gz=-ring;gz<=ring;gz++){
                    if(Math.max(Math.abs(gx),Math.abs(gz))!=ring)continue;grid++;Random rand=new Random((MathUtil.murmur64(MathUtil.squash(gx,gz))^seed)+SALT);int x=gx*(WIDTH+PADDING)+rand.nextInt(WIDTH),z=gz*(WIDTH+PADDING)+rand.nextInt(WIDTH);must(target.getDistributor().matches(x,z,seed),"native distributor mismatch");if(targeted&&!targetKeys.contains(seed+"/"+x+"/"+z))continue;
                    int tx=Math.floorDiv(x,resolution)*resolution,tz=Math.floorDiv(z,resolution)*resolution;int bx=tx+(blend?(int)(sampler.noise(seed,tx,tz)*amplitude):0),bz=tz+(blend?(int)(sampler.noise(seed+1,tx,tz)*amplitude):0);
                    // Optional coarse native provider filter only for the
                    // broader rare-plains diagnostic search. It may omit a
                    // vertically thin match, so not exhaustive frequency.
                    if(plains&&!targeted){boolean relevant=false;
                        var sample=provider.getBaseBiome(bx,bz,seed);if(sample.isPresent()&&sample.get().getID().equals("FANTASY_WHISPERING_PLAINS"))relevant=true;
                        if(!relevant)for(int py:new int[]{68,96,128,160,185})if(provider.getBiome(bx,py,bz,seed).getID().equals("FANTASY_WHISPERING_PLAINS")){relevant=true;break;}
                        if(!relevant)continue;
                    }
                    var ranges=new ArrayList<Range>();var cache=new HashMap<Point,NativeTidalTerrain.Capture>();Function<Pos,BlockState> absolute=p->{if(p.y()< -64||p.y()>319)return air;var c=cache.computeIfAbsent(new Point(p.x()>>4,p.z()>>4),n->{var cc=new NativeTidalTerrain.Capture(air);generator.generateChunkData(cc,new NativeTidalTerrain.World(seed),provider,n.x(),n.z());return cc;});return c.getBlock(p.x()&15,p.y(),p.z()&15);};
                    var world=(WritableWorld)Proxy.newProxyInstance(RegisteredPrismColossusSearch.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);return switch(m.getName()){case "getSeed"->seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;case "getMinHeight"->-64;case "getMaxHeight"->320;case "getBlockState"->absolute.apply(new Pos((int)a[0],(int)a[1],(int)a[2]));default->throw new IllegalStateException(m.getName());};});
                    provider.getColumn(bx,bz,world).forRanges(resolution,(min,max,biome)->{try{var props=biome.getContext().get(key);Map<?,?> stageMap=(Map<?,?>)props.getClass().getMethod("getFeatures").invoke(props);var items=(List<?>)stageMap.get(stage);if(items!=null)for(var item:items){Feature f=(Feature)item;if(f.getID().equals(FEATURE))ranges.add(new Range(min,max,biome.getID(),f));}}catch(ReflectiveOperationException e){throw new IllegalStateException(e);}});
                    for(var range:ranges){var ys=new ArrayList<Integer>();range.feature.getLocator().getSuitableCoordinates(new Column<>(x,z,world).clamp(range.min,range.max)).forEach(ys::add);
                        for(int y:ys){sites++;var selected=range.feature.getStructure(world,x,y,z);String root=selected instanceof IdentifiedStructure id?id.getID():selected instanceof StringIdentifiable id?id.getID():selected.getClass().getName();must(root.equals(ROOT),"actual registered root");
                            for(int q=0;q<4;q++){final int turn=q;Function<Pos,BlockState> local=p->{var r=rotated(p,turn);return absolute.apply(new Pos(x+r.x(),y+r.y(),z+r.z()));};var r=test(new Site(seed,x,y,z,q,range.biome),local,selected,platform,pack,generator,provider,authored,shell,pads,profile);writer.write(String.join("\t",""+seed,""+x,""+y,""+z,range.biome,""+q,""+r.placed,""+r.writes,""+r.support,""+r.goals,""+r.lanes,""+r.reads,""+cache.size(),r.last)+"\n");writer.flush();if(r.placed&&r.goals==26&&r.lanes==3){accepted++;System.out.printf("PRISM_NATIVE_SITE_PASS seed=%d x=%d y=%d z=%d q=%d %s%n",seed,x,y,z,q,r);}}
                            if((accepted>0&&!targeted)||sites>=cap)break SEARCH;
                        }
                    }
                }
                System.out.printf("PRISM_REGISTERED_SEARCH seed=%d grid=%d exactLocatorSites=%d acceptedRotations=%d%n",seed,grid,sites,accepted);
            }
        }
    }
}
