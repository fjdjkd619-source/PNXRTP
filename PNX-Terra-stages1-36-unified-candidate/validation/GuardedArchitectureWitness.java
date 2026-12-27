package org.powernukkitx.terra;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.config.ConfigPack;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.chunk.generation.ChunkGenerator;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.registry.Registries;
/** Check actual unchanged guard on negative control and a real surface with solid corners.
 * Uses pinned generator base queries, bounded writes isolated from any Level. Not a natural
 * feature/distributor, persistent native placement, player, carver or build-quality check. */
public final class GuardedArchitectureWitness {
    record Slot(String id,int dx,int dz) {}
    static final Slot[] SLOTS={new Slot("fantasy_cliffside_library",15,13),new Slot("fantasy_harbor_guildhall",15,12),
        new Slot("fantasy_orchard_estate",15,15),new Slot("fantasy_pilgrim_hospice",14,13),new Slot("fantasy_royal_archive",15,15)};
    record W(ExactGeometryProbe.Recorder rec,WritableWorld world){}
    static W create(ConfigPack p,ChunkGenerator g,BlockState air,BlockState stone,long seed){
        var rec=new ExactGeometryProbe.Recorder(p,g,air,stone,seed);
        var world=(WritableWorld)Proxy.newProxyInstance(GuardedArchitectureWitness.class.getClassLoader(),new Class[]{WritableWorld.class},(o,m,args)->{
            if(!m.isDefault() && m.getName().equals("getBlockState")){
                if(++rec.reads>5_000_000)throw new IllegalStateException("guarded probe read budget");
                var k=rec.pos(args);var v=rec.writes.get(k);
                return v==null?g.getBlock((WritableWorld)o,k.x(),k.y(),k.z(),p.getBiomeProvider()):v;
            }
            return rec.invoke(o,m,args);
        });
        return new W(rec,world);
    }
    static int surface(ConfigPack p,ChunkGenerator g,WritableWorld w,int x,int z){
        for(int y=318;y>=1;y--){var b=g.getBlock(w,x,y,z,p.getBiomeProvider());if(b.isAir())continue;
            return b.getBlockType().isSolid()&&!b.getBlockType().isWater()?y+1:-1;}
        return -1;
    }
    static List<ExactGeometryProbe.Pos> occ(ExactGeometryProbe.Recorder rec){
        return rec.writes.entrySet().stream().filter(e->!e.getValue().isAir()).map(Map.Entry::getKey).toList();
    }
    public static void main(String[] args)throws Exception{
        long seed=Long.parseLong(args[0]);var out=Path.of(args[1]);Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("config pack cardinality");
        var p=packs.iterator().next();if(platform.dependencyReach(p)!=256)throw new AssertionError("private/changed source must fail closed");
        var g=p.getGeneratorProvider().newInstance(p);var h=platform.getWorldHandle();var air=h.air();var stone=h.createBlockState("minecraft:stone");
        var probe=create(p,g,air,stone,seed);Map<Long,Integer> heights=new HashMap<>();
        java.util.function.BiFunction<Integer,Integer,Integer> at=(x,z)->heights.computeIfAbsent(((long)x<<32)^(z&0xffffffffL),k->surface(p,g,probe.world,x,z));
        var all=new ArrayList<String>();all.add("id\tseed\tx\ty\tz\tlowest_corner_surface\thighest_corner_surface\treads\twrites\toccupied_nonair\tmaterial_blind_d4");
        for(var s:SLOTS){
            var obj=p.getRegistry(Structure.class).getByID(s.id).orElseThrow();var no=create(p,g,air,stone,seed);
            if(obj.generate(Vector3Int.of(0,96,0),no.world,new Random(seed),Rotation.NONE)||no.rec.attempts!=0||no.rec.reads!=0||!no.rec.failure.isEmpty())
                throw new AssertionError("negative control unexpectedly wrote or passed: "+s.id);
            boolean yes=false;
            outer:for(int step=0;step<=8;step++)for(int ix=-step;ix<=step;ix++)for(int iz=-step;iz<=step;iz++){
                if(Math.max(Math.abs(ix),Math.abs(iz))!=step)continue;
                int x=ix*16,z=iz*16,y=at.apply(x,z);if(y<1)continue;
                int min=320,max=-64;boolean supported=true;
                for(int dx:new int[]{-s.dx,s.dx})for(int dz:new int[]{-s.dz,s.dz}){
                    int q=at.apply(x+dx,z+dz);min=Math.min(min,q);max=Math.max(max,q);
                    var block=g.getBlock(probe.world,x+dx,y-1,z+dz,p.getBiomeProvider());
                    if(q<y || q>y+8 || !block.getBlockType().isSolid() || block.getBlockType().isWater())supported=false;
                }
                if(!supported)continue;
                var w=create(p,g,air,stone,seed);
                if(!obj.generate(Vector3Int.of(x,y,z),w.world,new Random(seed),Rotation.NONE))continue;
                var cells=occ(w.rec);if(cells.isEmpty()||!w.rec.failure.isEmpty())throw new AssertionError("positive empty/failure "+s.id);
                all.add(String.join("\t",s.id,""+seed,""+x,""+y,""+z,""+min,""+max,""+w.rec.reads,""+w.rec.attempts,""+cells.size(),ExactGeometryProbe.geometry(cells)));
                yes=true;break outer;
            }
            if(!yes)throw new AssertionError("no surface witness found in bounded grid for "+s.id);
        }
        Files.write(out,all,StandardOpenOption.CREATE_NEW);System.out.println("PASS "+SLOTS.length+" real sampler-negative and positive surface cases, seed="+seed);
    }
}
