package org.powernukkitx.terra;
import com.dfsek.terra.api.world.*;
import com.dfsek.terra.api.world.info.WorldProperties;
import com.dfsek.terra.api.world.chunk.generation.ProtoChunk;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.structure.Structure;
import java.lang.reflect.Proxy;
import java.util.*;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.terra.delegate.*;

/** Actual Core dimension bounds -> actual shipped adapter accessors -> real pinned NOISE_3D and
 * CheckFunction. A constant-solid synthetic biome makes the otherwise typically-air top observable.
 * This is not a real player, an installed host, or proof of compatibility with an old saved world. */
public final class NativeHeightWitness {
    public static void main(String[] args)throws Exception{
        boolean fixed=switch(args[0]){case "original"->false;case "corrected"->true;default->throw new IllegalArgumentException();};
        Registries.BLOCK.init();Registries.BIOME.init();Registries.GENERATE_STAGE.init();var platform=PNXPlatform.getInstance();var p=platform.getConfigRegistry().entries().iterator().next();
        if(platform.dependencyReach(p)!=256)throw new AssertionError("altered runtime fixture inherited certificate");
        var g=p.getGeneratorProvider().newInstance(p);long seed=20261227;
        for(var de:DimensionEnum.values()){
            var nativeDim=de.getDimensionData();int lo=nativeDim.getMinHeight(),top=nativeDim.getMaxHeight(),ex=Math.addExact(top,1);
            var wrapper=new TerraGenerator(nativeDim,Map.of("pack","overworld"));var pf=TerraGenerator.class.getDeclaredField("worldProperties");pf.setAccessible(true);var actual=(WorldProperties)pf.get(wrapper);
            var server=new PNXServerWorld(wrapper,null);var protoWorld=new PNXProtoWorld(server,0,0);
            var chunk=(IChunk)Proxy.newProxyInstance(NativeHeightWitness.class.getClassLoader(),new Class<?>[]{IChunk.class},(o,m,a)->switch(m.getName()){
                case "getDimensionData"->nativeDim;case "getX"->12;case "getZ"->-4;default->throw new UnsupportedOperationException(m.toString());});
            var proto=new PNXProtoChunk(chunk);int exposed=fixed?ex:top;
            if(actual.getMaxHeight()!=exposed||actual.getMinHeight()!=lo||server.getMaxHeight()!=exposed||server.getMinHeight()!=lo||protoWorld.getMaxHeight()!=exposed||proto.getMaxHeight()!=exposed)throw new AssertionError("inconsistent native/terra limits");
            var worldProps=new WorldProperties(){public long getSeed(){return seed;} public int getMaxHeight(){return actual.getMaxHeight();}public int getMinHeight(){return actual.getMinHeight();}public Object getHandle(){return null;}};
            var writes=new int[ex-lo];var invalid=new ArrayList<Integer>();
            var sink=(ProtoChunk)Proxy.newProxyInstance(NativeHeightWitness.class.getClassLoader(),new Class<?>[]{ProtoChunk.class},(o,m,a)->{
                if(m.getName().equals("getMaxHeight"))return proto.getMaxHeight();
                if(m.getName().equals("setBlock")){int y=(int)a[1];if(y<lo||y>top)invalid.add(y);else if(!((BlockState)a[3]).isAir())writes[y-lo]++;return null;}
                if(m.getName().equals("getHandle"))return null;
                if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(o,m,a);
                throw new UnsupportedOperationException(m.toString());});
            g.generateChunkData(sink,worldProps,p.getBiomeProvider(),0,0);
            if(!invalid.isEmpty()||writes[0]!=256||writes[top-lo-1]!=256||writes[top-lo]!=(fixed?256:0))throw new AssertionError("terrain surface cap "+Arrays.toString(writes)+" invalid="+invalid);
            var h=platform.getWorldHandle();var rec=new ExactGeometryProbe.Recorder(p,g,h.air(),h.createBlockState("minecraft:stone"),seed);int[] calls={0};
            var world=(WritableWorld)Proxy.newProxyInstance(NativeHeightWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,a)->{
                if(!m.isDefault() && m.getName().equals("getMaxHeight"))return protoWorld.getMaxHeight();
                if(!m.isDefault() && m.getName().equals("getMinHeight"))return protoWorld.getMinHeight();
                if(!m.isDefault() && m.getName().equals("getGenerator"))calls[0]++;
                return rec.invoke(o,m,a);});
            var script=p.getRegistry(Structure.class).getByID("fantasy_floating_island").orElseThrow();
            for(int y:new int[]{top-1,top,ex}){
                rec.writes.clear();rec.attempts=rec.reads=0;rec.failure="";calls[0]=0;
                if(!script.generate(Vector3Int.of(0,y,0),world,new Random(seed),Rotation.NONE))throw new AssertionError("script failed");
                boolean expected=y<exposed;
                if(rec.attempts!=(expected?1:0)||!rec.failure.isEmpty()||(calls[0]>0)!=expected)throw new AssertionError("check upper boundary "+de+" y="+y+" read="+calls[0]+" writes="+rec.attempts+" "+rec.failure);
            }
            int[] seen={0};
            var tracking=new PNXServerWorld(wrapper,null){@Override public BlockState getBlockState(int x,int y,int z){if(x!=193||z!=-62||y<lo||y>top)throw new AssertionError("out of native range");seen[0]++;return h.createBlockState("minecraft:stone");}};
            var local=new PNXChunkDelegate(tracking,chunk);if(local.getBlock(1,top,2).isAir()||!local.getBlock(1,ex,2).isAir()||seen[0]!=1)throw new AssertionError("local guard top/exclusive mismatch");
            System.out.printf("NATIVE_HEIGHT_PASS mode=%s dimension=%s nativeInclusive=%d..%d exposedMaximum=%d topMinus1=%d top=%d outOfRangeWrites=%d actualCheckTop=%s nativeLocalTopAccepted=true reach=256%n",args[0],de,lo,top,exposed,writes[top-lo-1],writes[top-lo],invalid.size(),fixed);
        }
    }
}
