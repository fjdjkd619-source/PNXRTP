package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.utils.ItemHelper;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

/** Actual compiled guard: no inappropriate site may write even one block. */
public final class NativeEverbloomVariantWitness {
    record Site(String mode,long seed,int x,int y,int z){}
    static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
    public static void main(String[] args)throws Exception{
        require(args.length==4,"exact authored proof, guard proof, marker TSV, candidate tree");
        require(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:"+args[3]),"exact new candidate bounds");
        Path proof=Path.of(args[0]),guardProof=Path.of(args[1]);
        Registries.EFFECT.init();Registries.POTION.init();Registries.BLOCK.init();Registries.ITEM.init();org.powernukkitx.item.enchantment.Enchantment.init();Registries.BLOCKENTITY.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();require(loaded.size()==1,"one pack");
        var pack=loaded.iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);var provider=pack.getBiomeProvider();var handle=platform.getWorldHandle();
        var air=handle.air();var stone=handle.createBlockState("minecraft:stone");var water=handle.createBlockState("minecraft:water");
        String root="fantasy_canopy_walk";var script=pack.getRegistry(Structure.class).getByID(root).orElseThrow();
        var goals=new ArrayList<NaturalArchitectureRouteWitness.Goal>();
        for(String line:Files.readAllLines(proof.resolve("goals.tsv"))){var t=line.split("\\t");require(t[0].equals(root),"goal root");goals.add(new NaturalArchitectureRouteWitness.Goal(t[1],new NaturalArchitectureRouteWitness.Pos(Integer.parseInt(t[2]),Integer.parseInt(t[3]),Integer.parseInt(t[4]))));}
        var shape=NaturalArchitectureRouteWitness.shape(proof,root,0,platform,goals);require(shape.cells().size()==288275&&goals.size()==40,"exact authored size/goals");
        var markers=new HashMap<NaturalArchitectureRouteWitness.Pos,CompoundTag>();
        for(var line:Files.readAllLines(Path.of(args[2]))){var t=line.split("\\t");if(t[1].equals(root))markers.put(new NaturalArchitectureRouteWitness.Pos(Integer.parseInt(t[2]),Integer.parseInt(t[3]),Integer.parseInt(t[4])),SpongeSnbtParser.parseCompound(new String(Base64.getDecoder().decode(t[5]),java.nio.charset.StandardCharsets.UTF_8)));}
        require(markers.size()==6,"six exact author marker chest positions");
        Map<NaturalArchitectureRouteWitness.Point,Integer> bottoms=new HashMap<>();
        for(String l:Files.readAllLines(guardProof.resolve("bottoms.tsv"))){var t=l.split("\t");bottoms.put(new NaturalArchitectureRouteWitness.Point(Integer.parseInt(t[0]),Integer.parseInt(t[2])),Integer.parseInt(t[1]));}
        require(bottoms.size()==1897,"foundation size");
        var slope=shape.cells().keySet().stream().filter(p->p.y()>=5).sorted(Comparator.comparingInt(NaturalArchitectureRouteWitness.Pos::x).thenComparingInt(NaturalArchitectureRouteWitness.Pos::z).thenComparingInt(NaturalArchitectureRouteWitness.Pos::y)).findFirst().orElseThrow();
        var profile=OrigenBoundsCatalog.requireProfile(root);
        require(platform.dependencyReach(pack)==256&&pack.getStages().size()==13,"exact pack reach");
        for(var site:List.of(new Site("flat",20261227,0,96,0),new Site("dry-gap",20261228,0,96,0),new Site("wet",20261227,0,96,0),new Site("void",20261227,0,96,0),new Site("slope",20261227,0,96,0),new Site("isolated-foot",20261227,0,96,0),new Site("natural",20261227,-31358,68,21682))){
            Map<NaturalArchitectureRouteWitness.Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
            java.util.function.Function<NaturalArchitectureRouteWitness.Pos,BlockState> base=p->{
                int wx=site.x+p.x(),wy=site.y+p.y(),wz=site.z+p.z();
                if(site.mode.startsWith("natural")){var k=new NaturalArchitectureRouteWitness.Point(wx>>4,wz>>4);var cap=cache.computeIfAbsent(k,n->{var c=new NativeTidalTerrain.Capture(air);generator.generateChunkData(c,new NativeTidalTerrain.World(site.seed),provider,n.x(),n.z());return c;});return cap.getBlock(wx&15,wy,wz&15);}
                return switch(site.mode){case "flat"->p.y()<0?stone:air;case "dry-gap"->p.y()< -5?stone:air;case "wet"->p.y()<=0?water:air;case "void"->air;case "isolated-foot"->Objects.equals(bottoms.get(new NaturalArchitectureRouteWitness.Point(p.x(),p.z())),p.y())?stone:air;case "slope"->p.equals(slope)||p.y()<0?stone:air;default->throw new AssertionError();};
            };
            var guard=new PlacementRuntimeGuard(profile,site.x,site.y,site.z,Bounds3i.QuarterTurn.NONE);
            Map<NaturalArchitectureRouteWitness.Pos,BlockState> writes=new HashMap<>();long[] reads={0},attempts={0};boolean[] placing={true};
            WritableWorld world=(WritableWorld)Proxy.newProxyInstance(NativeEverbloomVariantWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
                if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                return switch(m.getName()){
                    case "getSeed"->site.seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;
                    case "getMinHeight"->-64;case "getMaxHeight"->320;
                    case "getBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];if(placing[0]){guard.beforeRead(x,y,z,true);reads[0]++;}var k=new NaturalArchitectureRouteWitness.Pos(x-site.x,y-site.y,z-site.z);yield writes.containsKey(k)?writes.get(k):base.apply(k);}
                    case "setBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];require(placing[0],"write after placement");guard.beforeWrite(x,y,z);guard.beforeImplicitWriteRead(x,y,z,true);attempts[0]++;var k=new NaturalArchitectureRouteWitness.Pos(x-site.x,y-site.y,z-site.z);require(writes.put(k,(BlockState)a[3])==null,"unexpected duplicate write");yield null;}
                    default->throw new IllegalStateException("unexpected "+m.getName());};
            });
            boolean ok=script.generate(Vector3Int.of(site.x,site.y,site.z),world,new Random(site.seed),Rotation.NONE);
            if(!Set.of("flat","dry-gap","natural").contains(site.mode)){
                guard.abort();require(!ok&&attempts[0]==0&&writes.isEmpty(),"unsuitable site wrote blocks "+site.mode);
                System.out.printf("STRICT_EVERBLOOM_BEARING_REFUSAL mode=%s reads=%d writes=0 baseChunks=%d%n",site.mode,reads[0],cache.size());continue;
            }
            require(ok,"positive guard did not succeed "+site.mode);var snap=guard.complete();placing[0]=false;
            Map<NaturalArchitectureRouteWitness.Pos,BlockState> expected=new HashMap<>(shape.cells());int support=0;
            for(var e:bottoms.entrySet()){
                int x=e.getKey().x(),z=e.getKey().z(),y=e.getValue();var bottom=new NaturalArchitectureRouteWitness.Pos(x,y,z);

                for(int d=1;d<=12;d++){var p=new NaturalArchitectureRouteWitness.Pos(x,y-d,z);if(!base.apply(p).isAir())break;require(expected.put(p,handle.createBlockState("minecraft:stone_bricks"))==null,"support overlap");support++;}
            }
            require(writes.size()==expected.size()&&snap.writes()==expected.size(),"wrong positive geometry "+writes.size()+" vs "+expected.size());int actorCount=0;
            for(var e:writes.entrySet()){require(expected.containsKey(e.getKey())&&NativeTidalTerrain.id(e.getValue()).equals(NativeTidalTerrain.id(expected.get(e.getKey()))),"changed original or added bad support "+e.getKey());if(e.getValue() instanceof PNXBlockEntityState)actorCount++;}
            require(actorCount==8,"actor count");
            var matched=new HashMap<>(markers);int stacks=0;
            var key=new PlacementKey("luna-everbloom-proof",site.seed,ChunkPos.fromBlock(site.x,site.z),"fixture",root,site.x,site.y,site.z,0,1);
            for(var e:writes.entrySet())if(e.getValue() instanceof PNXBlockEntityState actor){
                var raw=SpongeSnbtParser.parseCompound(actor.snbt());
                var pos=e.getKey();var want=matched.remove(pos);
                if(want==null){require(!raw.contains(PnxStructureLoot.MARKER),"unexpected marker");continue;}
                require(Arrays.equals(PnxBlockEntityNbtCodec.encode(raw),PnxBlockEntityNbtCodec.encode(want)),"compiled marker mismatch "+pos);
                var chosen=PnxStructureLoot.resolve(key,site.x+pos.x(),site.y+pos.y(),site.z+pos.z(),"Chest",raw);
                var intent=PnxBlockEntityNbtCodec.toIntent(site.x+pos.x(),site.y+pos.y(),site.z+pos.z(),"Chest",chosen);
                for(var item:PnxBlockEntityNbtCodec.fromIntent(intent).getList("Items",CompoundTag.class).getAll()){require(!ItemHelper.read(item.copy()).isNull(),"native air item");stacks++;}
            }
            require(matched.isEmpty(),"missing actual marker chest");
            var reachable=NaturalArchitectureRouteWitness.route(shape,world,site.x,site.y,site.z);
            long routes=goals.stream().filter(g->reachable.contains(g.pos())).count();
            require(routes==40,"native route goals "+routes+"/40");
            System.out.printf("NATIVE_EVERBLOOM_VARIANT_PASS mode=%s original=288275 support=%d reads=%d total=%d actors=%d markers=6 variedStacks=%d routes=%d/40%n",site.mode,support,reads[0],writes.size(),actorCount,stacks,routes);
        }
    }
}
