package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

/** Actual compiled guard: no inappropriate site may write even one block. */
public final class GranularFootingObsidianBearingWitness {
    record Site(String mode,long seed,int x,int y,int z){}
    static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
    public static void main(String[] args)throws Exception{
        require(args.length==2,"authored proof, guard proof");
        Path proof=Path.of(args[0]),guardProof=Path.of(args[1]);
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();require(loaded.size()==1,"one pack");
        var pack=loaded.iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);var provider=pack.getBiomeProvider();var handle=platform.getWorldHandle();
        var air=handle.air();var stone=handle.createBlockState("minecraft:stone");var water=handle.createBlockState("minecraft:water");var powder=handle.createBlockState("minecraft:white_concrete_powder");var sand=handle.createBlockState("minecraft:sand");
        String root="fantasy_dark_citadel";var script=pack.getRegistry(Structure.class).getByID(root).orElseThrow();
        var shape=NaturalArchitectureRouteWitness.shape(proof,root,0,platform,List.of());require(shape.cells().size()==457470,"authored size");
        Map<NaturalArchitectureRouteWitness.Point,Integer> bottoms=new HashMap<>();
        for(String l:Files.readAllLines(guardProof.resolve("bottoms.tsv"))){var t=l.split("\t");bottoms.put(new NaturalArchitectureRouteWitness.Point(Integer.parseInt(t[0]),Integer.parseInt(t[2])),Integer.parseInt(t[1]));}
        require(bottoms.size()==2747,"foundation size");
        var first=bottoms.entrySet().stream().sorted(Comparator.comparingInt((Map.Entry<NaturalArchitectureRouteWitness.Point,Integer> e)->e.getKey().x()).thenComparingInt(e->e.getKey().z())).findFirst().orElseThrow();
        var looseControl=new NaturalArchitectureRouteWitness.Pos(first.getKey().x(),first.getValue()-1,first.getKey().z());
        var looseWater=new NaturalArchitectureRouteWitness.Pos(first.getKey().x(),first.getValue()-2,first.getKey().z());
        var carvedRow=Files.readString(guardProof.resolve("carved-cell.tsv")).trim().split("\t");
        var carved=new NaturalArchitectureRouteWitness.Pos(Integer.parseInt(carvedRow[0]),Integer.parseInt(carvedRow[1]),Integer.parseInt(carvedRow[2]));
        require(shape.cells().get(carved).isAir(),"expected explicitly carved chamber air");
        var slope=shape.cells().keySet().stream().filter(p->p.y()>=100).sorted(Comparator.comparingInt(NaturalArchitectureRouteWitness.Pos::x).thenComparingInt(NaturalArchitectureRouteWitness.Pos::z).thenComparingInt(NaturalArchitectureRouteWitness.Pos::y)).findFirst().orElseThrow();
        var writeBounds=new Bounds3i(shape.minX(),shape.minY()-16,shape.minZ(),shape.maxX(),shape.maxY(),shape.maxZ());
        var readBounds=new Bounds3i(shape.minX(),shape.minY()-17,shape.minZ(),shape.maxX(),shape.maxY(),shape.maxZ());
        var profile=new ScriptBoundsProfile("overworld",root,writeBounds,readBounds,457470+2747*16,1400000,0,List.of(root),"separate reviewed dry-guard proof");
        for(var site:List.of(new Site("flat",20261227,0,96,0),new Site("dry-gap",20261228,0,96,0),new Site("carved-rock",20261227,0,96,0),new Site("loose-powder",20261227,0,96,0),new Site("loose-sand",20261227,0,96,0),new Site("loose-water",20261227,0,96,0),new Site("carved-water",20261227,0,96,0),new Site("wet",20261227,0,96,0),new Site("void",20261227,0,96,0),new Site("slope",20261227,0,96,0),new Site("isolated-foot",20261227,0,96,0))){
            Map<NaturalArchitectureRouteWitness.Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
            java.util.function.Function<NaturalArchitectureRouteWitness.Pos,BlockState> base=p->{
                int wx=site.x+p.x(),wy=site.y+p.y(),wz=site.z+p.z();
                if(site.mode.startsWith("natural")){var k=new NaturalArchitectureRouteWitness.Point(wx>>4,wz>>4);var cap=cache.computeIfAbsent(k,n->{var c=new NativeTidalTerrain.Capture(air);generator.generateChunkData(c,new NativeTidalTerrain.World(site.seed),provider,n.x(),n.z());return c;});return cap.getBlock(wx&15,wy,wz&15);}
                return switch(site.mode){case "flat"->p.y()<0?stone:air;case "loose-sand"->p.equals(looseControl)?sand:p.y()<0?stone:air;case "loose-powder"->p.equals(looseControl)?powder:p.y()<0?stone:air;case "loose-water"->p.equals(looseControl)?powder:p.equals(looseWater)?water:p.y()<0?stone:air;case "carved-rock"->p.equals(carved)||p.y()<0?stone:air;case "carved-water"->p.equals(carved)?water:p.y()<0?stone:air;case "dry-gap"->p.y()< -5?stone:air;case "wet"->p.y()<=0?water:air;case "void"->air;case "isolated-foot"->Objects.equals(bottoms.get(new NaturalArchitectureRouteWitness.Point(p.x(),p.z())),p.y())?stone:air;case "slope"->p.equals(slope)||p.y()<0?stone:air;default->throw new AssertionError();};
            };
            var guard=new PlacementRuntimeGuard(profile,site.x,site.y,site.z,Bounds3i.QuarterTurn.NONE);
            Map<NaturalArchitectureRouteWitness.Pos,BlockState> writes=new HashMap<>();long[] reads={0},attempts={0};
            WritableWorld world=(WritableWorld)Proxy.newProxyInstance(GranularFootingObsidianBearingWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
                if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                return switch(m.getName()){
                    case "getSeed"->site.seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;
                    case "getMinHeight"->-64;case "getMaxHeight"->320;
                    case "getBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeRead(x,y,z,true);reads[0]++;var k=new NaturalArchitectureRouteWitness.Pos(x-site.x,y-site.y,z-site.z);yield writes.containsKey(k)?writes.get(k):base.apply(k);}
                    case "setBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeWrite(x,y,z);guard.beforeImplicitWriteRead(x,y,z,true);attempts[0]++;var k=new NaturalArchitectureRouteWitness.Pos(x-site.x,y-site.y,z-site.z);require(writes.put(k,(BlockState)a[3])==null,"unexpected duplicate write");yield null;}
                    default->throw new IllegalStateException("unexpected "+m.getName());};
            });
            boolean ok=script.generate(Vector3Int.of(site.x,site.y,site.z),world,new Random(site.seed),Rotation.NONE);
            if(!Set.of("flat","dry-gap","carved-rock","loose-powder","loose-sand").contains(site.mode)){
                guard.abort();require(!ok&&attempts[0]==0&&writes.isEmpty(),"unsuitable site wrote blocks "+site.mode);
                System.out.printf("GRANULAR_FOOTING_OBSIDIAN_BEARING_REFUSAL mode=%s reads=%d writes=0 baseChunks=%d%n",site.mode,reads[0],cache.size());continue;
            }
            require(ok,"positive guard did not succeed "+site.mode);var snap=guard.complete();
            Map<NaturalArchitectureRouteWitness.Pos,BlockState> expected=new HashMap<>(shape.cells());int support=0;
            for(var e:bottoms.entrySet()){
                int x=e.getKey().x(),z=e.getKey().z(),y=e.getValue();var bottom=new NaturalArchitectureRouteWitness.Pos(x,y,z);

                for(int d=1;d<=16;d++){var p=new NaturalArchitectureRouteWitness.Pos(x,y-d,z);if(!Set.of("minecraft:air","minecraft:white_concrete_powder","minecraft:snow","minecraft:sand","minecraft:red_sand","minecraft:gravel").contains(NativeTidalTerrain.id(base.apply(p))))break;require(expected.put(p,handle.createBlockState("minecraft:polished_blackstone_bricks"))==null,"support overlap");support++;}
            }
            require(writes.size()==expected.size()&&snap.writes()==expected.size(),"wrong positive geometry "+writes.size()+" vs "+expected.size());int actorCount=0;
            for(var e:writes.entrySet()){require(expected.containsKey(e.getKey())&&NativeTidalTerrain.id(e.getValue()).equals(NativeTidalTerrain.id(expected.get(e.getKey()))),"changed original or added bad support "+e.getKey());if(e.getValue() instanceof PNXBlockEntityState)actorCount++;}
            require(actorCount==10,"actor count");System.out.printf("GRANULAR_FOOTING_OBSIDIAN_BEARING_PASS mode=%s original=457470 support=%d reads=%d total=%d actors=%d%n",site.mode,support,reads[0],writes.size(),actorCount);
        }
    }
}
