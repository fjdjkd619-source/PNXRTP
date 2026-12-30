import java.lang.reflect.Proxy;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.PNXAdapter;
import org.powernukkitx.terra.delegate.PNXChunkDelegate;
import com.dfsek.terra.api.world.ServerWorld;
/** Execute the actual packaged delegate against the pinned upstream interface classfiles. */
public final class ShippedChunkAccessProbe {
    static void require(boolean value,String what){if(!value)throw new AssertionError(what);}
    public static void main(String[] args) {
        Registries.BLOCK.init(); var state=PNXAdapter.adapt(BlockAir.STATE);
        int[] loc={12,-4}, calls=new int[2], xyz=new int[3];boolean[] physics={false};
        IChunk chunk=(IChunk)Proxy.newProxyInstance(IChunk.class.getClassLoader(),new Class<?>[]{IChunk.class},(p,m,a)->switch(m.getName()){
            case "getX" -> loc[0]; case "getZ" -> loc[1]; default -> throw new AssertionError("bypassed world with native "+m.getName());});
        ServerWorld world=(ServerWorld)Proxy.newProxyInstance(ServerWorld.class.getClassLoader(),new Class<?>[]{ServerWorld.class},(p,m,a)->{
            switch(m.getName()){
            case "getMinHeight":return -64; case "getMaxHeight":return 319;
            case "getBlockState":calls[0]++;break; case "setBlockState":calls[1]++;physics[0]=(boolean)a[4];break;
            default:throw new AssertionError("unexpected world access "+m);
            }
            for(int i=0;i<3;i++)xyz[i]=(int)a[i];return m.getName().startsWith("set")?null:state;
        });
        var delegate=new PNXChunkDelegate(world,chunk);
        delegate.setBlock(1,70,2,state,true);
        require(physics[0]&&java.util.Arrays.equals(xyz,new int[]{193,70,-62}),"lost absolute position or physics");
        delegate.setBlock(0,-64,15,state);
        require(!physics[0]&&java.util.Arrays.equals(xyz,new int[]{192,-64,-49}),"lower corner/physics");
        require(delegate.getBlock(15,319,0)==state&&java.util.Arrays.equals(xyz,new int[]{207,319,-64}),"upper corner or stale read");
        for(int[] q:new int[][]{{16,70,0},{-1,70,0},{0,70,16},{0,70,-1},{0,320,0},{0,-65,0}}){
            delegate.setBlock(q[0],q[1],q[2],state);require(delegate.getBlock(q[0],q[1],q[2]).isAir(),"out-of-range read");
        }
        loc[1]=Integer.MIN_VALUE;delegate.setBlock(0,70,0,state,true);require(delegate.getBlock(0,70,0).isAir(),"integer overflow");
        require(calls[0]==1&&calls[1]==2,"invalid access touched transaction sink");
        System.out.println("PASS shipped ChunkAccess: transaction paths, absolute XZ, physics, height/overflow/invalid local bounds");
    }
}
