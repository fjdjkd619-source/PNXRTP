package org.powernukkitx.terra;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

/** Execute the actual compiled draft on the exact natural site and negative controls.
 * Detached base and recorder only; no server placement, visual or world acceptance. */
public final class OrchidDryFoundationWitness {
    record Pos(int x,int y,int z){}
    static void require(boolean good,String message){if(!good)throw new AssertionError(message);}
    public static void main(String[] args)throws Exception{
        var original=load(Path.of(args[0]),false);var support=load(Path.of(args[1]),true);
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();require(packs.size()==1,"pack");
        var pack=packs.iterator().next();var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);
        var structure=pack.getRegistry(Structure.class).getByID("fantasy_orchid_cloister").orElseThrow();
        var air=platform.getWorldHandle().air();var stone=platform.getWorldHandle().createBlockState("minecraft:stone");var water=platform.getWorldHandle().createBlockState("minecraft:water");
        long seed=20261227;int ox=-1129,oy=69,oz=6878;
        var cache=new HashMap<Pos,NativeTidalTerrain.Capture>();
        java.util.function.Function<Pos,BlockState> nativeBase=p->{
            var key=new Pos(p.x>>4,0,p.z>>4);
            var chunk=cache.computeIfAbsent(key,k->{var c=new NativeTidalTerrain.Capture(air);gen.generateChunkData(c,new NativeTidalTerrain.World(seed),provider,k.x,k.z);return c;});
            return chunk.getBlock(p.x&15,p.y,p.z&15);
        };
        for(String mode:List.of("native","wet","void","flat")){
            Map<Pos,BlockState> writes=new HashMap<>();long[] reads={0},attempts={0};
            java.util.function.Function<Pos,BlockState> base=p->switch(mode){
                case "native" -> nativeBase.apply(p);
                case "wet" -> p.y<oy-3?water:air;
                case "void" -> air;
                default -> p.y<oy-3?stone:air;
            };
            var world=(WritableWorld)Proxy.newProxyInstance(OrchidDryFoundationWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)-> {
                if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(p,m,a);
                return switch(m.getName()){
                    case "getSeed"->seed;case "getPack"->pack;case "getGenerator"->gen;case "getBiomeProvider"->provider;
                    case "getMinHeight"->-64;case "getMaxHeight"->320;
                    case "getBlockState"->{require(++reads[0]<=500000,"read cap");var k=new Pos((int)a[0],(int)a[1],(int)a[2]);yield writes.containsKey(k)?writes.get(k):base.apply(k);}
                    case "setBlockState"->{require(++attempts[0]<=1000000,"write cap");var k=new Pos((int)a[0],(int)a[1],(int)a[2]);writes.put(k,(BlockState)a[3]);yield null;}
                    default->throw new IllegalStateException("unknown "+m.getName());};
            });
            boolean ok=structure.generate(Vector3Int.of(ox,oy,oz),world,new Random(seed),Rotation.NONE);
            if(mode.equals("native")){
                require(ok,"native site rejected");
                Map<Pos,String> expected=new HashMap<>(original);
                expected.putAll(support);
                require(writes.size()==expected.size(),"expected "+expected.size()+" got "+writes.size());
                int preserved=0,added=0;
                Map<String,BlockState> resolved=new HashMap<>();
                for(var entry:writes.entrySet()){
                    var q=entry.getKey();String id=NativeTidalTerrain.id(entry.getValue());
                    String literal=expected.get(q);
                    require(literal!=null,"unplanned write "+q);
                    var wanted=resolved.computeIfAbsent(literal,platform.getWorldHandle()::createBlockState);
                    require(Objects.equals(entry.getValue().getHandle(),wanted.getHandle()),"incorrect native state "+q+" "+id+" expected "+literal);
                    if(original.containsKey(q))preserved++;else{require(base.apply(q).isAir(),"support replaced terrain");added++;}
                }
                require(preserved==original.size() && added==support.size(),"authored/support counts");
                System.out.printf("ORCHID_NATIVE_DRY_FOUNDATION_PASS original=%d added=%d reads=%d writes=%d hydratedBaseChunks=%d%n",preserved,added,reads[0],attempts[0],cache.size());
            }else if(mode.equals("wet")||mode.equals("void")){
                require(!ok && writes.isEmpty(),"unsuitable foundation wrote blocks: "+mode);
                System.out.println("ORCHID_REFUSAL_PASS mode="+mode+" writes="+writes.size());
            }else{
                require(ok,"flat supported control failed");
                System.out.println("ORCHID_FLAT_PASS writes="+writes.size()+" reads="+reads[0]);
            }
        }
    }
    static Map<Pos,String> load(Path p,boolean absolute)throws Exception{
        Map<Pos,String> out=new HashMap<>();
        for(String line:Files.readAllLines(p).stream().skip(absolute?1:0).toList()){
            String[] t=line.split("\t");int i=absolute?2:0;
            Pos q=new Pos(Integer.parseInt(t[i])+(absolute?0:-1129),Integer.parseInt(t[i+1])+(absolute?0:69),Integer.parseInt(t[i+2])+(absolute?0:6878));
            require(out.put(q,t[i+3])==null,"duplicate expected cell");
        }
        return out;
    }
}
