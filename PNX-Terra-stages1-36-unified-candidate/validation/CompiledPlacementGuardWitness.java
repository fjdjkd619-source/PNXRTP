package org.powernukkitx.terra;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
/** Run compiled scripts through actual shipped geometric/operation guard in an isolated
 * recording sink at both test seeds and all rotations. Does not emulate journal persistence,
 * full feature scheduling, rotated terrain eligibility, native lighting/physics or player. */
public final class CompiledPlacementGuardWitness {
    public static void main(String[] args)throws Exception{
        long seed=Long.parseLong(args[0]);var ids=Files.readAllLines(Path.of(args[1]));var out=Path.of(args[3]);Map<String,int[]> origin=new HashMap<>();
        for(String row:Files.readAllLines(Path.of(args[2])).subList(1,6)){var c=row.split("\t");if(!c[1].equals(args[0]))throw new IllegalArgumentException("seed mismatch");origin.put(c[0],new int[]{Integer.parseInt(c[2]),Integer.parseInt(c[3]),Integer.parseInt(c[4])});}
        if(origin.size()!=5 || new HashSet<>(ids).size()!=ids.size())throw new AssertionError("unexpected inputs");
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError();
        var p=packs.iterator().next();if(platform.dependencyReach(p)!=256)throw new AssertionError("unexpected narrowed certificate");
        var g=p.getGeneratorProvider().newInstance(p);var h=platform.getWorldHandle();var air=h.air();var stone=h.createBlockState("minecraft:stone");
        int pass=0,fail=0;
        try(var w=Files.newBufferedWriter(out,StandardOpenOption.CREATE_NEW)){
            w.write("id\trotation\torigin\treturn\tguard\treads\twrites\toccupied_nonair\tactual_write_bounds\tfailure\n");
            for(var id:ids)for(var rot:Rotation.values()){
                int[] v=origin.getOrDefault(id,new int[]{0,96,0});
                var rec=new ExactGeometryProbe.Recorder(p,g,air,stone,seed);
                var turn=switch(rot){case NONE->Bounds3i.QuarterTurn.NONE;case CW_90->Bounds3i.QuarterTurn.COUNTERCLOCKWISE_90;case CW_180->Bounds3i.QuarterTurn.HALF;case CCW_90->Bounds3i.QuarterTurn.CLOCKWISE_90;};
                var guard=new PlacementRuntimeGuard(OrigenBoundsCatalog.requireProfile(id),v[0],v[1],v[2],turn);
                var world=(WritableWorld)Proxy.newProxyInstance(CompiledPlacementGuardWitness.class.getClassLoader(),new Class[]{WritableWorld.class},(o,m,args0)->{
                    if(!m.isDefault() && m.getName().equals("getBlockState")){
                        var k=rec.pos(args0);guard.beforeRead(k.x(),k.y(),k.z(),true);
                        if(origin.containsKey(id)){if(++rec.reads>5_000_000)throw new IllegalStateException("reads");var q=rec.writes.get(k);
                            return q==null?g.getBlock((WritableWorld)o,k.x(),k.y(),k.z(),p.getBiomeProvider()):q;}
                    } else if(!m.isDefault() && m.getName().equals("setBlockState")){
                        var k=rec.pos(args0);guard.beforeWrite(k.x(),k.y(),k.z());guard.beforeImplicitWriteRead(k.x(),k.y(),k.z(),true);
                    }
                    return rec.invoke(o,m,args0);
                });
                boolean ok=p.getRegistry(Structure.class).getByID(id).orElseThrow().generate(Vector3Int.of(v[0],v[1],v[2]),world,new Random(seed),rot);
                if(ok&&guard.failureReason()==null&&rec.failure.isEmpty())guard.complete();
                var snap=guard.snapshot();long occupied=rec.writes.values().stream().filter(b->!b.isAir()).count();
                boolean good=ok&&snap.state()==PlacementRuntimeGuard.State.COMPLETED&&occupied>0&&rec.failure.isEmpty();
                if(good)pass++;else fail++;
                w.write(String.join("\t",id,rot.toString(),Arrays.toString(v),""+ok,snap.state().name(),""+snap.reads(),""+snap.writes(),""+occupied,""+snap.observedWrites(),guard.failureReason()==null?rec.failure:guard.failureReason())+"\n");w.flush();
            }
        }
        System.out.printf("Guarded compiled roots %d/%d successful (%d IDs four rotations) seed=%d%n",pass,pass+fail,ids.size(),seed);
        if(fail>0)throw new AssertionError("see actual failed rows: "+fail);
    }
}
