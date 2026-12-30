import com.dfsek.terra.addons.ore.ores.VanillaOre;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.util.collection.MaterialSet;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.handles.PNXWorldHandle;
import java.lang.reflect.Proxy;
import java.util.*;
/** Same real ore implementation and registered states. Only visibility of adjacent XZ terrain differs.
 * This intentionally controlled reproducer is not a full scheduler/order test. */
public final class BoundaryOreReadProbe {
    record Pos(int x,int y,int z){}
    static Set<Pos> run(VanillaOre ore,BlockState air,BlockState stone,boolean neighbourPresent,long rng) {
        Set<Pos> writes=new HashSet<>();
        WritableWorld w=(WritableWorld)Proxy.newProxyInstance(WritableWorld.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(p,m,a)->{
            return switch(m.getName()){
                case "getMinHeight" -> -64; case "getMaxHeight" -> 319;
                case "getBlockState" -> ((int)a[2] >> 4)==1 && !neighbourPresent?air:stone;
                case "setBlockState" -> {writes.add(new Pos((int)a[0],(int)a[1],(int)a[2]));yield null;}
                default -> throw new AssertionError(m.toString());};
        });
        ore.generate(Vector3Int.of(19,62,32),w,new Random(rng),Rotation.NONE);
        return writes;
    }
    public static void main(String[] args) {
        Registries.BLOCK.init();var h=new PNXWorldHandle();
        var stone=h.createBlockState("minecraft:stone");var air=h.createBlockState("minecraft:air");
        var ore=new VanillaOre(h.createBlockState("minecraft:iron_ore"),9,MaterialSet.get(stone),false,1,Map.of());
        long seed=20261227L;
        var full=run(ore,air,stone,true,seed);var sparse=run(ore,air,stone,false,seed);
        if(!full.equals(run(ore,air,stone,true,seed))||!sparse.equals(run(ore,air,stone,false,seed)))throw new AssertionError("same stencil must repeat");
        var delta=new HashSet<>(full);delta.removeAll(sparse);
        if(delta.isEmpty()||!full.containsAll(sparse)||delta.stream().anyMatch(p->(p.z>>4)!=1))throw new AssertionError("expected physical differences only in missing neighbor: "+delta);
        System.out.printf("REPRODUCED real VanillaOre size9, seed=%d origin=(19,62,32): full=%d hidden-neighbor=%d differing write cells=%s%n",seed,full.size(),sparse.size(),delta.stream().sorted(Comparator.comparing(Pos::x).thenComparing(Pos::y).thenComparing(Pos::z)).toList());
    }
}
