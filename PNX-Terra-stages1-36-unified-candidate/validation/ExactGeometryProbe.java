package org.powernukkitx.terra;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.config.ConfigPack;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.chunk.generation.ChunkGenerator;
import java.lang.reflect.*;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.PNXPlatform;

/** Executes compiled Terra scripts with real block registry on a bounded synthetic flat recording world.
 * NOT a placement/journal/Bedrock/server smoke. Does not publish the source pack or raster assets. */
public final class ExactGeometryProbe {
    record Pos(int x,int y,int z) {}
    static final class Recorder implements InvocationHandler {
        final Map<Pos,BlockState> writes=new HashMap<>();
        final ConfigPack pack; final BlockState air, stone; final ChunkGenerator generator;
        final long seed; long attempts, reads; String failure="";
        Recorder(ConfigPack p, ChunkGenerator g, BlockState a, BlockState s,long n){pack=p;generator=g;air=a;stone=s;seed=n;}
        Object unexpected(String m){failure=m;throw new IllegalStateException(m);}
        public Object invoke(Object proxy, Method m,Object[] a)throws Throwable {
            if(m.isDefault())return InvocationHandler.invokeDefault(proxy,m,a);
            return switch(m.getName()){
                case "getSeed" -> seed;
                case "getGenerator" -> generator;
                case "getBiomeProvider" -> pack.getBiomeProvider();
                case "getPack" -> pack;
                case "getMinHeight" -> -64;
                case "getMaxHeight" -> 320;
                case "getBlockState" -> {if(++reads>5_000_000)yield unexpected("read budget");var k=pos(a);yield writes.getOrDefault(k,k.y<96?stone:air);}
                case "setBlockState" -> {if(++attempts>2_000_000)yield unexpected("write budget");var k=pos(a);if(k.y < -64 || k.y>=320 || Math.abs((long)k.x)>256 || Math.abs((long)k.z)>256)yield unexpected("outside recording domain");writes.put(k,(BlockState)a[3]); yield null;}
                case "toString" -> "flat recording fixture";
                case "equals" -> proxy==a[0];
                case "hashCode" -> System.identityHashCode(proxy);
                default -> unexpected("unsupported:"+m.getName());
            };
        }
        Pos pos(Object[] a){return new Pos((int)a[0],(int)a[1],(int)a[2]);}
    }
    static String geometry(List<Pos> occupied)throws Exception {
        if(occupied.isEmpty())return "-";
        String canonical=null; // eight horizontal symmetries; ignores material, translation and orientation
        for(int variant=0;variant<8;variant++){
            List<Pos> shape=new ArrayList<>(occupied.size()); int mx=Integer.MAX_VALUE,my=mx,mz=mx;
            for(var p:occupied){int x=(variant&4)==0?p.x:p.z,z=(variant&4)==0?p.z:p.x;
                if((variant&1)!=0)x=-x;if((variant&2)!=0)z=-z;
                shape.add(new Pos(x,p.y,z));mx=Math.min(mx,x);my=Math.min(my,p.y);mz=Math.min(mz,z);}
            shape.sort(Comparator.comparingInt(Pos::x).thenComparingInt(Pos::y).thenComparingInt(Pos::z));
            var hash=MessageDigest.getInstance("SHA-256"); var buf=ByteBuffer.allocate(12);
            for(var p:shape){buf.clear();buf.putInt(p.x-mx).putInt(p.y-my).putInt(p.z-mz);hash.update(buf.array());}
            String digest=HexFormat.of().formatHex(hash.digest());if(canonical==null||digest.compareTo(canonical)<0)canonical=digest;
        }
        return canonical;
    }
    public static void main(String[] args)throws Exception{
        long seed=Long.parseLong(args[0]); Path list=Path.of(args[1]),out=Path.of(args[2]);
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();
        if(loaded.size()!=1)throw new IllegalStateException("pack count "+loaded.size());ConfigPack pack=loaded.iterator().next();
        int reach=platform.dependencyReach(pack);
        System.out.println("ACTUAL PACK REACH "+reach);
        if(args.length>3 && reach!=Integer.parseInt(args[3]))throw new IllegalStateException("pack/certificate identity did not fail closed: "+reach);
        var structs=pack.getRegistry(Structure.class);
        var gen=pack.getGeneratorProvider().newInstance(pack);
        var bh=platform.getWorldHandle(); var air=bh.air();var stone=bh.createBlockState("minecraft:stone");
        try(var w=Files.newBufferedWriter(out)){
            w.write("id\tscript_result\treads\twrites\toccupied_nonair\tsizeX\tsizeY\tsizeZ\tnonair_footprint_chunks\tmaterial_blind_d4\trecording_error\n");
            for(String id:Files.readAllLines(list)){
                var rec=new Recorder(pack,gen,air,stone,seed);
                var world=(WritableWorld)Proxy.newProxyInstance(ExactGeometryProbe.class.getClassLoader(),new Class<?>[]{WritableWorld.class},rec);
                var obj=structs.getByID(id).orElseThrow(()->new IllegalStateException("missing "+id));
                boolean ok=obj.generate(Vector3Int.of(0,96,0),world,new Random(seed),Rotation.NONE);
                List<Pos> occ=rec.writes.entrySet().stream().filter(e->!e.getValue().isAir()).map(Map.Entry::getKey).toList();
                var xs=occ.stream().mapToInt(Pos::x).summaryStatistics();var ys=occ.stream().mapToInt(Pos::y).summaryStatistics();var zs=occ.stream().mapToInt(Pos::z).summaryStatistics();
                long chunks=occ.stream().map(p->new Pos(Math.floorDiv(p.x,16),0,Math.floorDiv(p.z,16))).distinct().count();
                w.write(String.join("\t",id,""+ok,""+rec.reads,""+rec.attempts,""+occ.size(),
                    ""+(occ.isEmpty()?0:xs.getMax()-xs.getMin()+1),""+(occ.isEmpty()?0:ys.getMax()-ys.getMin()+1),
                    ""+(occ.isEmpty()?0:zs.getMax()-zs.getMin()+1),""+chunks,geometry(occ),rec.failure.isEmpty()?"none":rec.failure)+"\n");w.flush();
            }
        }
        System.out.println("GEOMETRY_PROBE_COMPLETE "+out);
    }
}
