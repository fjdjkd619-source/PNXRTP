package org.powernukkitx.terra;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import java.security.*;
import java.nio.charset.StandardCharsets;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
/** Same installed compiled code and seed, two separately loaded source versions.
 * Hash every ordered actual world read/write plus each final absolute coordinate and native state. */
public final class CompiledRestoredRoostWitness {
    static void number(MessageDigest d,int n){d.update((byte)(n>>>24));d.update((byte)(n>>>16));d.update((byte)(n>>>8));d.update((byte)n);}
    static void emit(MessageDigest d,ExactGeometryProbe.Pos p,BlockState b,Map<BlockState,byte[]> cache){
        number(d,p.x());number(d,p.y());number(d,p.z());byte[] v=cache.computeIfAbsent(b,bs->bs.getAsString(true).getBytes(StandardCharsets.UTF_8));number(d,v.length);d.update(v);
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=1)throw new IllegalArgumentException("fresh TSV required");Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("need one pack");
        var p=packs.iterator().next();if(p.getStages().size()!=13||platform.dependencyReach(p)!=256)throw new AssertionError("wrong pack identity or reduced reach");
        var g=p.getGeneratorProvider().newInstance(p);var h=platform.getWorldHandle();var st=p.getRegistry(Structure.class).getByID("fantasy_dragon_roost").orElseThrow();
        try(var out=Files.newBufferedWriter(Path.of(args[0]),StandardOpenOption.CREATE_NEW)){
            out.write("seed\trotation\tguard\treads\twrites\tuniqueCells\torderedReadWriteSHA256\tfullFinalStateSHA256\n");
            for(long seed:new long[]{20261227,20261228})for(Rotation r:Rotation.values()){
                var turn=switch(r){case NONE->Bounds3i.QuarterTurn.NONE;case CW_90->Bounds3i.QuarterTurn.COUNTERCLOCKWISE_90;case CW_180->Bounds3i.QuarterTurn.HALF;case CCW_90->Bounds3i.QuarterTurn.CLOCKWISE_90;};
                var guard=new PlacementRuntimeGuard(OrigenBoundsCatalog.requireProfile("fantasy_dragon_roost"),17,96,-33,turn);
                var rec=new ExactGeometryProbe.Recorder(p,g,h.air(),h.createBlockState("minecraft:stone"),seed);var ops=MessageDigest.getInstance("SHA-256");var cells=MessageDigest.getInstance("SHA-256");var cache=new IdentityHashMap<BlockState,byte[]>();
                var world=(WritableWorld)Proxy.newProxyInstance(CompiledRestoredRoostWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,a)->{
                    if(!m.isDefault()&&(m.getName().equals("getBlockState")||m.getName().equals("setBlockState"))){
                        var c=rec.pos(a);boolean set=m.getName().equals("setBlockState");
                        if(set){if(a.length>4&&Boolean.TRUE.equals(a[4]))throw new AssertionError("unexpected physics");guard.beforeWrite(c.x(),c.y(),c.z());guard.beforeImplicitWriteRead(c.x(),c.y(),c.z(),true);}else guard.beforeRead(c.x(),c.y(),c.z(),true);
                        Object value=rec.invoke(o,m,a);ops.update((byte)(set?2:1));emit(ops,c,set?(BlockState)a[3]:(BlockState)value,cache);return value;
                    }
                    return rec.invoke(o,m,a);
                });
                if(!st.generate(Vector3Int.of(17,96,-33),world,new Random(seed),r)||guard.failureReason()!=null||!rec.failure.isEmpty()||rec.attempts<1)throw new AssertionError("recording failed "+guard.failureReason()+":"+rec.failure);
                guard.complete();var snap=guard.snapshot();if(snap.writes()>801870||snap.reads()>801870||snap.state()!=PlacementRuntimeGuard.State.COMPLETED)throw new AssertionError("failed operation proof");
                var positions=new ArrayList<>(rec.writes.keySet());positions.sort(Comparator.comparingInt(ExactGeometryProbe.Pos::x).thenComparingInt(ExactGeometryProbe.Pos::y).thenComparingInt(ExactGeometryProbe.Pos::z));for(var c:positions)emit(cells,c,rec.writes.get(c),cache);
                out.write(seed+"\t"+r+"\t"+snap.state()+"\t"+snap.reads()+"\t"+snap.writes()+"\t"+positions.size()+"\t"+HexFormat.of().formatHex(ops.digest())+"\t"+HexFormat.of().formatHex(cells.digest())+"\n");out.flush();
            }
        }
    }
}
