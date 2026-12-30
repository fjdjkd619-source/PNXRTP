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
public final class StrictBorealPierWitness {
    record Site(String mode,long seed,int x,int y,int z){}
    static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
    public static void main(String[] args)throws Exception{
        boolean dragon=args.length==3&&Set.of("--dragon","--dragon-exact").contains(args[2]);
        boolean dragonExact=dragon&&args[2].equals("--dragon-exact");
        boolean hourglass=args.length==3&&args[2].equals("--hourglass-exact");
        boolean astral=args.length==3&&args[2].equals("--astral-sky");
        require(astral||hourglass||dragon||args.length==3&&args[2].equals("--deluxe")||args.length==4&&args[2].equals("--deluxe")&&(args[3].equals("--approach")||args[3].equals("--engineered")),"authored proof, guard proof");
        int authored=astral?313329:hourglass?364527:dragon?404276:296000;boolean engineered=astral||hourglass||dragon||args.length==4&&args[3].equals("--engineered");boolean approach=astral||hourglass||dragon||args.length==4;int entry=astral?13:hourglass?75:dragon?78:69;
        Path proof=Path.of(args[0]),guardProof=Path.of(args[1]);
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();require(loaded.size()==1,"one pack");
        var pack=loaded.iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);var provider=pack.getBiomeProvider();var handle=platform.getWorldHandle();
        var air=handle.air();var stone=handle.createBlockState("minecraft:stone");var water=handle.createBlockState("minecraft:water");var snow=handle.createBlockState("minecraft:snow_block");var powder=handle.createBlockState("minecraft:powder_snow");var gravel=handle.createBlockState("minecraft:gravel");var sculk=handle.createBlockState("minecraft:sculk");
        String root=astral?"fantasy_astral_gate":hourglass?"fantasy_glasshouse":dragon?"fantasy_dragon_roost":"fantasy_snow_labyrinth";var script=pack.getRegistry(Structure.class).getByID(root).orElseThrow();
        var shape=NaturalArchitectureRouteWitness.shape(proof,root,0,platform,List.of());require(shape.cells().size()==authored,"authored size");
        Map<NaturalArchitectureRouteWitness.Point,Integer> bottoms=new HashMap<>();
        for(String l:Files.readAllLines(guardProof.resolve("bottoms.tsv"))){var t=l.split("\t");bottoms.put(new NaturalArchitectureRouteWitness.Point(Integer.parseInt(t[0]),Integer.parseInt(t[2])),Integer.parseInt(t[1]));}
        require(bottoms.size()==(astral?321:hourglass?16245:dragon?10622:11423),"foundation size");
        var pads=astral?RegisteredBorealPierSearch.pads(guardProof,bottoms,shape,321,8,true):hourglass?RegisteredBorealPierSearch.pads(guardProof,bottoms,shape,16245,316,true):dragon?RegisteredBorealPierSearch.pads(guardProof,bottoms,shape,10622,786,true):RegisteredBorealPierSearch.pads(guardProof,bottoms,shape);
        var slope=shape.cells().keySet().stream().filter(p->p.y()>=5).sorted(Comparator.comparingInt(NaturalArchitectureRouteWitness.Pos::x).thenComparingInt(NaturalArchitectureRouteWitness.Pos::z).thenComparingInt(NaturalArchitectureRouteWitness.Pos::y)).findFirst().orElseThrow();
        var writeBounds=new Bounds3i(shape.minX(),shape.minY()-12,shape.minZ(),shape.maxX(),shape.maxY(),engineered?entry+11:shape.maxZ());
        var readBounds=new Bounds3i(shape.minX(),shape.minY()-13,shape.minZ(),shape.maxX(),shape.maxY(),engineered?entry+12:shape.maxZ()+(approach?3:0));
        var profile=astral?OrigenBoundsCatalog.requireProfile(root):hourglass?OrigenBoundsCatalog.requireProfile(root):dragonExact?OrigenBoundsCatalog.requireProfile(root):dragon?new ScriptBoundsProfile("overworld",root,writeBounds,readBounds,421983,930030,0,List.of(root),"separate reviewed dragon guard proof"):engineered?OrigenBoundsCatalog.requireProfile(root):new ScriptBoundsProfile("overworld",root,writeBounds,readBounds,authored+11423*12+(engineered?1000:0),1000000,0,List.of(root),"separate reviewed dry-guard proof");
        if(dragonExact)require(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:711c25fe355880dfbda347c285dc0751b8a0ae5f6078c55c99b9a8b4008cafa9")&&profile.maxBlockWrites()==504595&&profile.maxBlockReads()==1114153,
                "exact generated Dragon Oath operation ceiling");
        if(hourglass)require(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:7c9a1f7fdff7cd8bec789cc3b540343b3dde996fbd71b51d7f3089096d01c5b9")&&profile.maxBlockWrites()==463838&&profile.maxBlockReads()==1031547,"exact generated Chronovault operation ceiling");
        if(astral)require(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:f7694b86072267242acfc5267d7f4e7b58fb547e35f9ff7fa1ac3a346e922146")&&profile.maxBlockWrites()==330632&&profile.maxBlockReads()==676141,"exact Astral generated profile");
        if(engineered&&!dragon&&!hourglass&&!astral)require(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:1002554018ac8af0df48d8f58eeb7304a068cef5afb020a32f12e7321e41ba42")&&profile.maxBlockWrites()==375199&&profile.maxBlockReads()==832481,"exact generated engineered profile");
        for(var site:List.of(new Site("flat",20261227,0,96,0),new Site("dry-gap",20261228,0,96,0),new Site("snow-flat",20261227,0,96,0),new Site("powder",20261227,0,96,0),new Site("wet",20261227,0,96,0),new Site("void",20261227,0,96,0),new Site("slope",20261227,0,96,0),new Site("isolated-foot",20261227,0,96,0),new Site("loose-gravel",20261227,0,96,0),new Site("protected-sculk",20261227,0,96,0),new Site("outer-drop",20261227,0,96,0),new Site("outer-rise",20261227,0,96,0),new Site("outer-fall",20261227,0,96,0))){
            if(site.mode.equals("outer-drop")&&!approach||Set.of("outer-rise","outer-fall").contains(site.mode)&&!engineered)continue;
            Map<NaturalArchitectureRouteWitness.Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
            java.util.function.Function<NaturalArchitectureRouteWitness.Pos,BlockState> base=p->{
                int wx=site.x+p.x(),wy=site.y+p.y(),wz=site.z+p.z();
                if(site.mode.startsWith("natural")){var k=new NaturalArchitectureRouteWitness.Point(wx>>4,wz>>4);var cap=cache.computeIfAbsent(k,n->{var c=new NativeTidalTerrain.Capture(air);generator.generateChunkData(c,new NativeTidalTerrain.World(site.seed),provider,n.x(),n.z());return c;});return cap.getBlock(wx&15,wy,wz&15);}
                if(engineered&&p.z()==entry+12&&Set.of("outer-rise","outer-fall").contains(site.mode))
                    return p.y()<=(site.mode.equals("outer-rise")?4:-5)?stone:air;
                if(approach&&p.z()>=entry&&p.x()>=(engineered?-2:-1)&&p.x()<=(engineered?2:1)&&!site.mode.equals("outer-drop"))return p.y()<0?stone:air;
                return switch(site.mode){case "flat","outer-rise","outer-fall"->p.y()<0?stone:air;case "outer-drop"->p.z()>=entry?air:p.y()<0?stone:air;case "snow-flat"->p.y()<0?snow:air;case "powder"->p.y()<0?powder:air;case "dry-gap"->p.y()< -5?stone:air;case "loose-gravel"->p.y()<-8?stone:p.y()<0?gravel:air;case "protected-sculk"->p.y()<-10?stone:p.y()<0?sculk:air;case "wet"->p.y()<=0?water:air;case "void"->air;case "isolated-foot"->Objects.equals(bottoms.get(new NaturalArchitectureRouteWitness.Point(p.x(),p.z())),p.y())?stone:air;case "slope"->p.equals(slope)||p.y()<0?stone:air;default->throw new AssertionError();};
            };
            var guard=new PlacementRuntimeGuard(profile,site.x,site.y,site.z,Bounds3i.QuarterTurn.NONE);
            Map<NaturalArchitectureRouteWitness.Pos,BlockState> writes=new HashMap<>();long[] reads={0},attempts={0};
            WritableWorld world=(WritableWorld)Proxy.newProxyInstance(StrictBorealPierWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
                if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                return switch(m.getName()){
                    case "getSeed"->site.seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;
                    case "getMinHeight"->-64;case "getMaxHeight"->320;
                    case "getBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeRead(x,y,z,true);reads[0]++;var k=new NaturalArchitectureRouteWitness.Pos(x-site.x,y-site.y,z-site.z);yield writes.containsKey(k)?writes.get(k):base.apply(k);}
                    case "setBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeWrite(x,y,z);guard.beforeImplicitWriteRead(x,y,z,true);attempts[0]++;var k=new NaturalArchitectureRouteWitness.Pos(x-site.x,y-site.y,z-site.z);require(writes.put(k,(BlockState)a[3])==null,"unexpected duplicate write");yield null;}
                    default->throw new IllegalStateException("unexpected "+m.getName());};
            });
            boolean ok=script.generate(Vector3Int.of(site.x,site.y,site.z),world,new Random(site.seed),Rotation.NONE);
            if(!Set.of("flat","dry-gap","snow-flat","loose-gravel","outer-rise","outer-fall").contains(site.mode)){
                guard.abort();require(!ok&&attempts[0]==0&&writes.isEmpty(),"unsuitable site wrote blocks "+site.mode);
                System.out.printf("STRICT_%s_BEARING_REFUSAL mode=%s reads=%d writes=0 baseChunks=%d%n",astral?"ASTRAL_SKY":hourglass?"CHRONOVAULT":dragon?"DRAGON":"BOREAL",site.mode,reads[0],cache.size());continue;
            }
            require(ok,"positive guard did not succeed "+site.mode);var snap=guard.complete();
            Map<NaturalArchitectureRouteWitness.Pos,BlockState> expected=new HashMap<>(shape.cells());int support=0;
            support=RegisteredBorealPierSearch.expectedSupport(pads,base,expected,handle.createBlockState("minecraft:polished_deepslate"));
            require(support>=0,"independent selected pad");
            if(engineered){var path=RegisteredBorealPierSearch.expectedApproach(base,expected,platform,entry);require(path!=null,"independent engineered path");if(site.mode.equals("outer-rise"))require(path.end()>0,"uphill slope not selected");if(site.mode.equals("outer-fall"))require(path.end()<0,"downhill slope not selected");support+=path.footing();System.out.printf("ENGINEERED_APPROACH mode=%s end=%d foundation=%d newArchitecture=%d%n",site.mode,path.end(),path.footing(),path.added());}
            require(writes.size()==expected.size()&&snap.writes()==expected.size(),"wrong positive geometry "+writes.size()+" vs "+expected.size());int actorCount=0;
            for(var e:writes.entrySet()){require(expected.containsKey(e.getKey())&&NativeTidalTerrain.id(e.getValue()).equals(NativeTidalTerrain.id(expected.get(e.getKey()))),"changed original or added bad support "+e.getKey());if(e.getValue() instanceof PNXBlockEntityState)actorCount++;}
            require(actorCount==(dragon||hourglass||astral?11:9),"actor count");System.out.printf("STRICT_%s_BEARING_PASS mode=%s original=%d support=%d reads=%d total=%d actors=%d%n",astral?"ASTRAL_SKY":hourglass?"CHRONOVAULT":dragon?"DRAGON":"BOREAL",site.mode,authored,support,reads[0],writes.size(),actorCount);
        }
    }
}
