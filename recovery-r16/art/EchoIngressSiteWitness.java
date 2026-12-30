package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import org.powernukkitx.terra.crosschunk.bounds.*;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

import static org.powernukkitx.terra.NaturalArchitectureRouteWitness.*;

/** Execute the actual compiled exact-site script against detached native terrain.
 * Positive full geometry plus two preflight failure controls. No world writes,
 * no production placement, no proof of the larger cave path to a player. */
public final class EchoIngressSiteWitness {
    static void require(boolean good,String message){if(!good)throw new AssertionError(message);}
    public static void main(String[] args)throws Exception{
        require(args.length==1||args.length==2&&args[1].equals("--abyss"),"exact scoped proof mode");
        boolean abyss=args.length==2;int authored=abyss?449699:332939;
        Path proof=Path.of(args[0]);
        var data=Files.readString(proof.resolve("site.tsv")).strip().split("\t");
        long seed=Long.parseLong(data[0]);int ox=Integer.parseInt(data[1]),oy=Integer.parseInt(data[2]),oz=Integer.parseInt(data[3]);
        var goals=new ArrayList<Goal>();
        for(String row:Files.readAllLines(proof.resolve("goals.tsv"))){
            var t=row.split("\t");goals.add(new Goal(t[0],new Pos(Integer.parseInt(t[1]),Integer.parseInt(t[2]),Integer.parseInt(t[3]))));
        }
        var guard=new LinkedHashMap<Pos,String>();
        for(String row:Files.readAllLines(proof.resolve("guards.tsv"))){
            var t=row.split("\t");guard.put(new Pos(Integer.parseInt(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2])),t[3]);
        }
        var extra=new HashMap<Pos,String>();
        for(String row:Files.readAllLines(proof.resolve("extra.tsv"))){
            var t=row.split("\t");extra.put(new Pos(Integer.parseInt(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2])),t[3]);
        }
        // Select actual proposed rock and a distinct actual support to perturb.
        Pos wet=extra.entrySet().stream().filter(e->e.getValue().equals("carve"))
                .map(Map.Entry::getKey).sorted(Comparator.comparingInt(Pos::z).thenComparingInt(Pos::x).thenComparingInt(Pos::y)).findFirst().orElseThrow();
        var route=Files.readAllLines(proof.resolve("route.tsv"));
        var t=route.get(1).split("\t");
        Pos absentFloor=new Pos(Integer.parseInt(t[0]),Integer.parseInt(t[1])-1,Integer.parseInt(t[2]));
        require(guard.containsKey(wet)&&guard.containsKey(absentFloor),"missing exterior guards");
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();require(packs.size()==1,"pack");
        var pack=packs.iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);
        var provider=pack.getBiomeProvider();var handle=platform.getWorldHandle();var air=handle.air();var water=handle.createBlockState("minecraft:water");
        var structure=pack.getRegistry(Structure.class).getByID("fantasy_echo_labyrinth").orElseThrow();
        var expected=shape(proof,"fantasy_echo_labyrinth",0,platform,goals);
        require(expected.cells().size()==authored+extra.size(),"expected authored plus exact patch");
        // Traversal bounds may include untouched natural cave beyond the final
        // excavation. They are NOT write permission or TerraScript read bounds.
        var traversal=new Shape(expected.cells(),expected.goals(),expected.minX(),expected.maxX(),
                expected.minY(),expected.maxY(),Math.min(-107,expected.minZ()),expected.maxZ());
        Bounds3i wb=new Bounds3i(expected.minX(),expected.minY(),expected.minZ(),expected.maxX(),expected.maxY(),expected.maxZ());
        Set<Pos> readPoints=new HashSet<>(guard.keySet());readPoints.addAll(expected.cells().keySet());
        Bounds3i rb=new Bounds3i(readPoints.stream().mapToInt(Pos::x).min().orElseThrow(),readPoints.stream().mapToInt(Pos::y).min().orElseThrow(),
                readPoints.stream().mapToInt(Pos::z).min().orElseThrow(),readPoints.stream().mapToInt(Pos::x).max().orElseThrow(),
                readPoints.stream().mapToInt(Pos::y).max().orElseThrow(),readPoints.stream().mapToInt(Pos::z).max().orElseThrow());
        var profile=new ScriptBoundsProfile("overworld","fantasy_echo_labyrinth",wb,rb,expected.cells().size(),
                expected.cells().size()+guard.size(),0,List.of("fantasy_echo_labyrinth"),"exact-site diagnostic source and native preflight");
        Map<Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
        java.util.function.Function<Pos,BlockState> base=p->{
            int wx=ox+p.x(),wy=oy+p.y(),wz=oz+p.z();
            if(wy< -64||wy>319)return air;
            var key=new Point(wx>>4,wz>>4);
            var col=cache.computeIfAbsent(key,n->{var c=new NativeTidalTerrain.Capture(air);generator.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,n.x(),n.z());return c;});
            return col.getBlock(wx&15,wy,wz&15);
        };
        for(var e:guard.entrySet())require(base.apply(e.getKey()).getAsString(false).equals(e.getValue()),"exact guard terrain changed");
        // Verify all original and extra cells using real compiled script. The
        // read-only native base is unchanged; recorder owns all writes.
        for(String mode:List.of("native","wet","void-floor")){
            var writes=new HashMap<Pos,BlockState>();long[] reads={0},attempts={0};
            var runtimeGuard=new PlacementRuntimeGuard(profile,ox,oy,oz,Bounds3i.QuarterTurn.NONE);
            boolean[] inScript={true};
            var world=(WritableWorld)Proxy.newProxyInstance(EchoIngressSiteWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)-> {
                if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                return switch(m.getName()){
                    case "getSeed"->seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;
                    case "getMinHeight"->-64;case "getMaxHeight"->320;
                    case "getBlockState"->{
                        require(++reads[0]<=1_800_000,"read cap");
                        if(inScript[0])runtimeGuard.beforeRead((int)a[0],(int)a[1],(int)a[2],true);
                        Pos k=new Pos((int)a[0]-ox,(int)a[1]-oy,(int)a[2]-oz);
                        if(mode.equals("wet")&&k.equals(wet))yield water;
                        if(mode.equals("void-floor")&&k.equals(absentFloor))yield air;
                        yield writes.containsKey(k)?writes.get(k):base.apply(k);
                    }
                    case "setBlockState"->{
                        require(++attempts[0]<=expected.cells().size(),"write cap");
                        runtimeGuard.beforeWrite((int)a[0],(int)a[1],(int)a[2]);
                        runtimeGuard.beforeImplicitWriteRead((int)a[0],(int)a[1],(int)a[2],true);
                        Pos k=new Pos((int)a[0]-ox,(int)a[1]-oy,(int)a[2]-oz);
                        require(expected.cells().containsKey(k),"write outside exact plan "+k);
                        require(writes.put(k,(BlockState)a[3])==null,"duplicate explicit cell");
                        yield null;
                    }
                    default->throw new IllegalStateException("unknown "+m.getName());};
            });
            boolean ok=structure.generate(Vector3Int.of(ox,oy,oz),world,new Random(seed),Rotation.NONE);
            inScript[0]=false;
            if(!mode.equals("native")){
                runtimeGuard.abort();
                require(!ok&&attempts[0]==0&&writes.isEmpty(),"guard permitted cut into mutated site "+mode);
                System.out.printf("ECHO_SITE_PREFLIGHT_REFUSAL seed=%d mode=%s reads=%d writes=0%n",seed,mode,reads[0]);
                continue;
            }
            require(ok&&writes.size()==expected.cells().size(),"actual script rejected or missing writes "+ok+" "+writes.size());
            var snap=runtimeGuard.complete();
            require(snap.writes()==expected.cells().size()&&snap.reads()==expected.cells().size()+guard.size(),"guard cardinality");
            int actors=0,carved=0,gate=0;
            for(var e:writes.entrySet()){
                require(NativeTidalTerrain.id(e.getValue()).equals(NativeTidalTerrain.id(expected.cells().get(e.getKey()))),"native block mapping changed");
                if(e.getValue() instanceof PNXBlockEntityState)actors++;
                if(extra.containsKey(e.getKey())){
                    require(e.getValue().isAir(),"extra write is not air");
                    if(extra.get(e.getKey()).equals("carve")){
                        require(!base.apply(e.getKey()).isAir()&&!fluid(base.apply(e.getKey())),"unplanned exterior excavation");
                        carved++;
                    }else gate++;
                }
            }
            require(actors==(abyss?11:8)&&gate==35&&carved==extra.size()-35,"wrong actor/clearance totals");
            var seen=route(traversal,world,ox,oy,oz);
            require(expected.goals().stream().allMatch(g->seen.contains(g.pos())),"endpoint or internal route blocked "+expected.goals().stream().filter(g->!seen.contains(g.pos())).toList());
            System.out.printf("ECHO_SITE_COMPILED_PASS seed=%d original=%d gate=%d exteriorCarve=%d total=%d actors=%d goals=%d/%d scriptReads=%d totalReads=%d chunks=%d%n",
                    seed,authored,gate,carved,writes.size(),actors,expected.goals().size(),expected.goals().size(),snap.reads(),reads[0],cache.size());
        }
    }
}
