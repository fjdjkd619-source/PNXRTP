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
import java.util.function.Function;
import static org.powernukkitx.terra.NaturalArchitectureRouteWitness.*;

/** Actual compiled TerraScript against native detached terrain, independently
 * selects exact bearing pads and certified natural cave paths. */
public final class HollowAbyssGuardNativeWitness {
    static final Set<String> ROCK=Set.of("stone","deepslate","andesite","diorite","granite","tuff","calcite","clay","sandstone","red_sandstone","terracotta","mud","packed_mud","dripstone_block","pale_moss_block","moss_block","dirt_with_roots","rooted_dirt","dirt","smooth_basalt");
    static final Set<String> EXTRA=Set.of("air","pale_oak_wood","podzol","mycelium","sand","brown_mushroom_block");
    static String id(BlockState b){return NativeTidalTerrain.id(b).replaceFirst("^minecraft:","");}
    static boolean body(BlockState b){return ROCK.contains(id(b))||EXTRA.contains(id(b));}
    static Pos pos(String[] t,int i){return new Pos(Integer.parseInt(t[i]),Integer.parseInt(t[i+1]),Integer.parseInt(t[i+2]));}
    static Pos below(Pos p,int d){return new Pos(p.x(),p.y()-d,p.z());}
    static void require(boolean x,String m){if(!x)throw new AssertionError(m);}
    record Pad(int y,int x,int z,int width){}
    record Site(long seed,int x,int y,int z,int q,String mode){}
    public static void main(String[] args)throws Exception{
        Path proof=Path.of(args[0]),guard=Path.of(args[1]);
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var pack=platform.getConfigRegistry().entries().iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);var provider=pack.getBiomeProvider();var handle=platform.getWorldHandle();
        var air=handle.air();var water=handle.createBlockState("minecraft:water");var pier=handle.createBlockState("minecraft:polished_deepslate");
        String root="fantasy_echo_labyrinth";var script=pack.getRegistry(Structure.class).getByID(root).orElseThrow();
        List<Goal> goals=new ArrayList<>();for(String l:Files.readAllLines(proof.resolve("goals.tsv"))){var t=l.split("\t");goals.add(new Goal(t[1],pos(t,2)));}require(goals.size()==24,"goals");
        var authored=shape(proof,root,0,platform,goals);require(authored.cells().size()==449699,"body size");
        List<Pos> shell=Files.readAllLines(guard.resolve("shell.tsv")).stream().map(l->pos(l.split("\t"),0)).toList();
        Map<Integer,List<Pad>> pads=new TreeMap<>();for(String l:Files.readAllLines(guard.resolve("piers.tsv"))){String[] t=l.split("\t");pads.computeIfAbsent(Integer.parseInt(t[0]),k->new ArrayList<>()).add(new Pad(Integer.parseInt(t[1]),Integer.parseInt(t[3]),Integer.parseInt(t[4]),Integer.parseInt(t[5])));}
        var routes=new TreeMap<Integer,Map<String,List<Pos>>>();for(String l:Files.readAllLines(guard.resolve("templates.tsv")).stream().skip(1).toList()){var t=l.split("\t");routes.computeIfAbsent(Integer.parseInt(t[0]),k->new HashMap<>()).computeIfAbsent(t[1],k->new ArrayList<>()).add(pos(t,2));}
        var sites=new ArrayList<Site>();for(int q=0;q<4;q++){sites.add(new Site(20261227,-6923,7,-8948,q,"natural"));sites.add(new Site(20261228,-5471,20,17789,q,"natural"));}sites.add(new Site(20261227,-6923,7,-8948,0,"wet"));sites.add(new Site(20261227,-6923,7,-8948,0,"void-foot"));
        var profile=OrigenBoundsCatalog.requireProfile(root);require(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:f864d7d22db39fa90014747666188980b730d0a4d8a3ac26442de360efc6896d")&&profile.maxBlockWrites()==475398&&profile.maxBlockReads()==981483,"exact lexical proof required");
        Pos wet=authored.cells().keySet().iterator().next();var firstPads=pads.get(0);
        for(var site:sites){
            Map<Point,NativeTidalTerrain.Capture> cache=new HashMap<>();
            Function<Pos,BlockState> base=p->{if(site.mode.equals("wet")&&p.equals(wet))return water;if(site.mode.equals("void-foot")&&p.y()<-57&&firstPads.stream().anyMatch(a->p.x()>=a.x&&p.x()<a.x+a.width&&p.z()>=a.z&&p.z()<a.z+a.width))return air;var r=rotated(p,site.q);int wx=site.x+r.x(),wy=site.y+r.y(),wz=site.z+r.z();require(wy>=-64&&wy<320,"vertical bounds");var c=cache.computeIfAbsent(new Point(wx>>4,wz>>4),n->{var cc=new NativeTidalTerrain.Capture(air);generator.generateChunkData(cc,new NativeTidalTerrain.World(site.seed),provider,n.x(),n.z());return cc;});return c.getBlock(wx&15,wy,wz&15);};
            boolean good=authored.cells().keySet().stream().allMatch(p->body(base.apply(p)))&&shell.stream().allMatch(p->body(base.apply(p)));
            var expected=new HashMap<Pos,BlockState>(authored.cells());int support=0,chosen=-1;
            if(good)for(var opts:pads.values()){
                Map<Pos,BlockState> selected=null;
                for(var a:opts){var add=new HashMap<Pos,BlockState>();boolean ok=true;for(int x=a.x;x<a.x+a.width;x++)for(int z=a.z;z<a.z+a.width;z++){Pos p=new Pos(x,a.y,z);int d=1;while(d<=12&&base.apply(below(p,d)).isAir()){add.put(below(p,d),pier);d++;}if(!ROCK.contains(id(base.apply(below(p,d)))))ok=false;}if(ok){selected=add;break;}}
                if(selected==null){good=false;break;}support+=selected.size();for(var e:selected.entrySet())require(expected.put(e.getKey(),e.getValue())==null,"overlap support");
            }
            Pos endpoint=null;if(good)for(var e:routes.entrySet()){var r=e.getValue();if(!r.get("support").stream().allMatch(p->ROCK.contains(id(base.apply(p))))||!r.getOrDefault("clear",List.of()).stream().allMatch(p->base.apply(p).isAir()||ROCK.contains(id(base.apply(p))))||!r.get("pocket").stream().allMatch(p->base.apply(p).isAir())||!r.get("side").stream().allMatch(p->body(base.apply(p))))continue;chosen=e.getKey();endpoint=r.get("goal").getFirst();for(var p:r.getOrDefault("clear",List.of()))require(expected.put(p,air)==null,"carve overlap");break;}
            good&=chosen>=0;if(good)for(int x=-3;x<=3;x++)for(int y=1;y<=5;y++)require(expected.put(new Pos(x,y,-59),air)==null,"gate overlap");
            var writes=new HashMap<Pos,BlockState>();long[] reads={0},attempts={0};boolean[] inScript={true};var readTrace=new ArrayDeque<String>();var runtime=new PlacementRuntimeGuard(profile,site.x,site.y,site.z,Bounds3i.QuarterTurn.values()[site.q]);
            WritableWorld world=(WritableWorld)Proxy.newProxyInstance(HollowAbyssGuardNativeWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);return switch(m.getName()){
                case "getSeed"->site.seed;case "getPack"->pack;case "getGenerator"->generator;case "getBiomeProvider"->provider;case "getMinHeight"->-64;case "getMaxHeight"->320;
                case "getBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];if(inScript[0])runtime.beforeRead(x,y,z,true);reads[0]++;var k=rotated(new Pos(x-site.x,y-site.y,z-site.z),(4-site.q)%4);var b=writes.containsKey(k)?writes.get(k):base.apply(k);if(inScript[0]){if(readTrace.size()==8)readTrace.removeFirst();readTrace.add(k+"="+b.getAsString(false));}yield b;}
                case "setBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];runtime.beforeWrite(x,y,z);runtime.beforeImplicitWriteRead(x,y,z,true);attempts[0]++;var k=rotated(new Pos(x-site.x,y-site.y,z-site.z),(4-site.q)%4);require(writes.put(k,(BlockState)a[3])==null,"duplicate write");yield null;}
                default->throw new IllegalStateException("unexpected "+m.getName());};});
            boolean ok=script.generate(Vector3Int.of(site.x,site.y,site.z),world,new Random(site.seed),new Rotation[]{Rotation.NONE,Rotation.CCW_90,Rotation.CW_180,Rotation.CW_90}[site.q]);inScript[0]=false;
            require(ok==good,"independent admission differs "+site+" chosen="+chosen+" expected="+good+" actual="+ok+" reads="+reads[0]+" last="+readTrace);
            if(!ok){runtime.abort();require(writes.isEmpty()&&attempts[0]==0,"refused site modified "+site);System.out.printf("ABYSS_GENERIC_REFUSED %s reads=%d writes=0%n",site,reads[0]);continue;}
            var snap=runtime.complete();require(writes.keySet().equals(expected.keySet()),"write set differs "+writes.size()+" vs "+expected.size());int actors=0;for(var e:writes.entrySet()){require(id(e.getValue()).equals(id(expected.get(e.getKey()))),"state differs "+e.getKey());if(e.getValue() instanceof PNXBlockEntityState)actors++;}require(actors==11,"actor count");
            var rotatedWrites=new HashMap<Pos,BlockState>();writes.forEach((p,b)->rotatedWrites.put(rotated(p,site.q),b));var targets=new ArrayList<Goal>();for(var g:goals)targets.add(new Goal(g.label(),rotated(g.pos(),site.q)));targets.add(new Goal("natural-pocket",rotated(endpoint,site.q)));
            var traversal=new Shape(rotatedWrites,targets,-109,109,-57,39,-109,109);var seen=route(traversal,world,site.x,site.y,site.z);require(targets.stream().allMatch(g->seen.contains(g.pos())),"blocked route "+targets.stream().filter(g->!seen.contains(g.pos())).toList());
            System.out.printf("ABYSS_GENERIC_PASS %s template=%d support=%d writes=%d actors=%d goals=%d/%d reads=%d chunks=%d%n",site,chosen,support,writes.size(),actors,targets.size(),targets.size(),snap.reads(),cache.size());
        }
    }
}
