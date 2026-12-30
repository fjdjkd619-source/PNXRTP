package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import java.io.*;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPInputStream;

/** Actual registered Terra structures with exact independent author voxel
 * comparison, on a synthetic admissible recording sink. Not natural terrain,
 * disk persistence, visual quality or real client acceptance. */
public final class NativeAuthorGeometryWitness {
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static long key(int x,int y,int z){return ((long)x&0x1fffffL)<<42|((long)y&0x1fffffL)<<21|((long)z&0x1fffffL);}
    static int[] rot(int x,int z,Rotation r){
        return switch(r){case NONE->new int[]{x,z};case CW_90->new int[]{z,-x};case CW_180->new int[]{-x,-z};case CCW_90->new int[]{-z,x};};
    }
    static String id(BlockState b){return ((org.powernukkitx.block.BlockState)b.getHandle()).getIdentifier();}
    public static void main(String[] args)throws Exception{
        Path proof=Path.of(args[0]),inputs=Path.of(args[1]),out=Path.of(args[2]);
        int count=Integer.parseInt(args[3]);
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();
        must(loaded.size()==1,"unique pack");var pack=loaded.iterator().next();must(platform.dependencyReach(pack)==256&&pack.getStages().size()==13,"full native pack");
        var registry=pack.getRegistry(Structure.class);var bh=platform.getWorldHandle();
        var air=bh.air();var stone=bh.createBlockState("minecraft:stone");var water=bh.createBlockState("minecraft:water");var bedrock=bh.createBlockState("minecraft:bedrock");
        Map<String,String> material=new HashMap<>();int passed=0;long readTotal=0,writeTotal=0,actorTotal=0;
        try(var writer=Files.newBufferedWriter(out,StandardOpenOption.CREATE_NEW)){
            writer.write("id\trotation\torigin\treads\twrites\tactors\tnegative\n");
            for(String line:Files.readAllLines(inputs.resolve("profiles.tsv"))){
                String[] t=line.split("\\t");String root=t[0];int origin=Integer.parseInt(t[1]),expectedSize=Integer.parseInt(t[2]),guardReads=Integer.parseInt(t[3]),expectedActors=Integer.parseInt(t[4]),wetCount=Integer.parseInt(t[5]);
                var shape=new Long2ObjectOpenHashMap<String>(expectedSize);
                Rotation r=Rotation.values()[passed%Rotation.values().length];
                try(var in=new BufferedReader(new InputStreamReader(new GZIPInputStream(Files.newInputStream(proof.resolve(root+".tsv.gz")))))){
                    for(String row;(row=in.readLine())!=null;){
                        String[] c=row.split("\\t");int x=Integer.parseInt(c[0]),y=Integer.parseInt(c[1])+origin,z=Integer.parseInt(c[2]);int[] pos=rot(x,z,r);
                        // Authored geometry oracle uses the Java plural for this
                        // one exact reviewed Bedrock material equivalence, also
                        // stated in the composer manifest.
                        String mat=material.computeIfAbsent(c[3],k->id(bh.createBlockState(k.equals("minecraft:red_nether_bricks")?"minecraft:red_nether_brick":k)));
                        must(shape.put(key(pos[0],y,pos[1]),mat)==null,"duplicate source voxel "+root);
                    }
                }
                must(shape.size()==expectedSize,"source count "+root);
                var wet=new LongOpenHashSet();
                for(String row:Files.readAllLines(inputs.resolve(root+".water.tsv"))){String[] c=row.split("\\t");int[] p=rot(Integer.parseInt(c[0]),Integer.parseInt(c[2]),r);wet.add(key(p[0],Integer.parseInt(c[1])+origin,p[1]));}
                must(wet.size()==wetCount,"wet count "+root);
                var profile=OrigenBoundsCatalog.requireVerified(root);
                var turn=switch(r){case NONE->Bounds3i.QuarterTurn.NONE;case CW_90->Bounds3i.QuarterTurn.COUNTERCLOCKWISE_90;case CW_180->Bounds3i.QuarterTurn.HALF;case CCW_90->Bounds3i.QuarterTurn.CLOCKWISE_90;};
                var guard=new PlacementRuntimeGuard(profile,0,origin,0,turn);
                int[] reads={0},writes={0},actors={0};
                var obj=registry.getByID(root).orElseThrow(()->new AssertionError("missing "+root));
                var world=(WritableWorld)Proxy.newProxyInstance(NativeAuthorGeometryWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,a)->{
                    if(m.isDefault())return InvocationHandler.invokeDefault(o,m,a);
                    if(m.getName().equals("getBlockState")){
                        int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeRead(x,y,z,true);reads[0]++;
                        return wet.contains(key(x,y,z))?water:y-origin<5?stone:air;
                    }
                    if(m.getName().equals("setBlockState")){
                        int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeWrite(x,y,z);guard.beforeImplicitWriteRead(x,y,z,true);
                        String expected=shape.remove(key(x,y,z));BlockState state=(BlockState)a[3];
                        must(expected!=null&&expected.equals(id(state))&&!(boolean)a[4],root+" wrong native cell "+x+","+y+","+z+" expected="+expected+" actual="+id(state));
                        if(state instanceof PNXBlockEntityState actor){
                            actors[0]++;guard.beforeBlockEntityIntent(x,y,z);
                            must(!actor.snbt().isBlank()&&(!expected.equals("minecraft:chest")||actor.snbt().contains("PNXTerraLoot:")),root+" bad actor literal");
                        }
                        if(expected.endsWith("_leaves")){
                            var nativeState=(org.powernukkitx.block.BlockState)state.getHandle();
                            must(Boolean.TRUE.equals(nativeState.getPropertyValue(org.powernukkitx.block.property.CommonBlockProperties.PERSISTENT_BIT)),root+" nonpersistent leaves");
                        }
                        writes[0]++;return null;
                    }
                    throw new AssertionError("unexpected "+m.getName()+" "+root);
                });
                must(obj.generate(Vector3Int.of(0,origin,0),world,new Random(20261228L),r),root+" native admissible guard refused");
                guard.complete();
                must(shape.isEmpty()&&writes[0]==expectedSize&&reads[0]==guardReads+expectedSize&&actors[0]==expectedActors,root+" exact counts reads="+reads[0]+" writes="+writes[0]+" actors="+actors[0]);
                int[] negativeReads={0};
                var neg=(WritableWorld)Proxy.newProxyInstance(NativeAuthorGeometryWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,a)->{
                    if(m.isDefault())return InvocationHandler.invokeDefault(o,m,a);
                    if(m.getName().equals("getBlockState")){negativeReads[0]++;return bedrock;}
                    throw new AssertionError(root+" unsuitable terrain wrote or called "+m.getName());
                });
                must(!obj.generate(Vector3Int.of(0,origin,0),neg,new Random(20261228L),r)&&negativeReads[0]==1,root+" negative did not refuse first read");
                writer.write(root+"\t"+r+"\t"+origin+"\t"+reads[0]+"\t"+writes[0]+"\t"+actors[0]+"\trefused-first-read\n");writer.flush();
                readTotal+=reads[0];writeTotal+=writes[0];actorTotal+=actors[0];passed++;
            }
        }
        must(passed==count,"wrong profile count");
        System.out.printf("NATIVE_AUTHORED_GEOMETRY_PASS roots=%d exactReads=%d exactWrites=%d exactActorIntents=%d rejectedSites=%d%n",passed,readTotal,writeTotal,actorTotal,passed);
    }
}
