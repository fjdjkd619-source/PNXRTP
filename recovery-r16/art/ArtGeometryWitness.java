package org.powernukkitx.terra;

import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import java.io.*;
import java.lang.reflect.Proxy;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPInputStream;

/** Actual Terra compiler, actual native blocks, geometry guard and full physical coordinate comparison.
 * Isolated flat recording sink, not a server/world deployment or Bedrock visual acceptance. */
public final class ArtGeometryWitness {
    record Expected(int x,int y,int z,String material) {}
    private static String identifier(com.dfsek.terra.api.block.state.BlockState b) {
        return ((org.powernukkitx.block.BlockState)b.getHandle()).getIdentifier();
    }
    private static void check(boolean value,String message){if(!value)throw new AssertionError(message);}
    static int[] rotate(int x,int z,Rotation r) {
        return switch(r){case NONE -> new int[]{x,z};case CW_90 -> new int[]{z,-x};case CW_180 -> new int[]{-x,-z};case CCW_90 -> new int[]{-z,x};};
    }
    public static void main(String[] args) throws Exception {
        Path input=Path.of(args[0]), output=Path.of(args[1]);
        long[] seeds={20261227L,20261228L};
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();check(loaded.size()==1,"expected one pack");
        var pack=loaded.iterator().next();check(platform.dependencyReach(pack)==256,"changed pack must retain safe dependency reach");
        var generator=pack.getGeneratorProvider().newInstance(pack);var bh=platform.getWorldHandle();var air=bh.air();var stone=bh.createBlockState("minecraft:stone");
        Map<String,String> registry=new HashMap<>();int passed=0;
        try(var w=Files.newBufferedWriter(output,StandardOpenOption.CREATE_NEW)){
            w.write("id\tseed\trotation\tresult\treads\twrites\toccupied_nonair\tmatched_native_cells\tguard\n");
            for(String row:Files.readAllLines(input.resolve("profiles.tsv"))){
                String[] c=row.split("\t");String id=c[0];int[] b=new int[6];for(int i=0;i<6;i++)b[i]=Integer.parseInt(c[i+1]);int count=Integer.parseInt(c[7]);
                Bounds3i bounds=new Bounds3i(b[0],b[1],b[2],b[3],b[4],b[5]);
                ScriptBoundsProfile profile=new ScriptBoundsProfile("overworld",id,bounds,bounds,count,count,0,List.of(id),"exact disjoint authored voxel input");
                List<Expected> expected=new ArrayList<>(count);
                try(var r=new BufferedReader(new InputStreamReader(new GZIPInputStream(Files.newInputStream(input.resolve(id+".tsv.gz"))),StandardCharsets.UTF_8))){
                    for(String line;(line=r.readLine())!=null;){String[] s=line.split("\t");String mat=s[3];String reg=registry.computeIfAbsent(mat,key->identifier(bh.createBlockState(key)));check(!mat.equals("minecraft:air")||reg.equals("minecraft:air"),"air mapping");check(mat.equals("minecraft:air")||!reg.equals("minecraft:air"),"nonair mapped to air "+mat);expected.add(new Expected(Integer.parseInt(s[0]),Integer.parseInt(s[1]),Integer.parseInt(s[2]),reg));}
                }
                check(expected.size()==count,"expected input cardinality "+id);var obj=pack.getRegistry(Structure.class).getByID(id).orElseThrow(()->new AssertionError("missing "+id));
                for(long seed:seeds)for(Rotation rot:Rotation.values()){
                    var rec=new ExactGeometryProbe.Recorder(pack,generator,air,stone,seed);
                    var turn=switch(rot){case NONE->Bounds3i.QuarterTurn.NONE;case CW_90->Bounds3i.QuarterTurn.COUNTERCLOCKWISE_90;case CW_180->Bounds3i.QuarterTurn.HALF;case CCW_90->Bounds3i.QuarterTurn.CLOCKWISE_90;};
                    var guard=new PlacementRuntimeGuard(profile,0,96,0,turn);
                    var world=(WritableWorld)Proxy.newProxyInstance(ArtGeometryWitness.class.getClassLoader(),new Class[]{WritableWorld.class},(o,m,args0)->{
                        if(!m.isDefault() && m.getName().equals("getBlockState")){var k=rec.pos(args0);guard.beforeRead(k.x(),k.y(),k.z(),true);}
                        else if(!m.isDefault() && m.getName().equals("setBlockState")){var k=rec.pos(args0);guard.beforeWrite(k.x(),k.y(),k.z());guard.beforeImplicitWriteRead(k.x(),k.y(),k.z(),true);}
                        return rec.invoke(o,m,args0);
                    });
                    boolean ok=obj.generate(Vector3Int.of(0,96,0),world,new Random(seed),rot);
                    check(ok && rec.failure.isEmpty() && guard.failureReason()==null,"compiled script failed "+id+" "+rot+" "+rec.failure+" "+guard.failureReason());guard.complete();
                    check(rec.writes.size()==count && rec.attempts==count && rec.reads==count,"unexpected write/read cardinality "+id+" "+rot+" "+rec.writes.size()+"/"+count);
                    int matched=0,nonair=0,persistentLeaves=0;
                    Path leafProof=input.resolve(id+"-persistent-leaf-count.txt");
                    boolean verifyLeaves=Files.isRegularFile(leafProof);
                    for(var e:expected){int[] p=rotate(e.x,e.z,rot);var state=rec.writes.get(new ExactGeometryProbe.Pos(p[0],e.y+96,p[1]));check(state!=null && identifier(state).equals(e.material),"native mismatch "+id+" "+rot+" expected="+e+" got="+(state==null?"missing":identifier(state)));matched++;if(!state.isAir())nonair++;
                        if(verifyLeaves && Set.of("minecraft:oak_leaves","minecraft:azalea_leaves","minecraft:azalea_leaves_flowered").contains(e.material)){
                            var nativeState=(org.powernukkitx.block.BlockState)state.getHandle();
                            check(nativeState.getPropertyValue(org.powernukkitx.block.property.CommonBlockProperties.PERSISTENT_BIT),
                                  "authored leaf can decay: "+e);persistentLeaves++;
                        }
                    }
                    if(verifyLeaves){int countLeaves=Integer.parseInt(Files.readString(leafProof).trim());
                        check(countLeaves>0 && persistentLeaves==countLeaves,"persistent leaf count mismatch");
                        System.out.printf("ART_NATIVE_PERSISTENT_LEAVES %s %d %s %d%n",id,seed,rot,persistentLeaves);
                    }
                    w.write(String.join("\t",id,""+seed,rot.toString(),"PASS",""+rec.reads,""+rec.attempts,""+nonair,""+matched,guard.snapshot().state().name())+"\n");w.flush();
                    System.out.printf("ART_NATIVE_PASS %s %d %s %d cells%n",id,seed,rot,matched);passed++;
                }
            }
        }
        System.out.printf("ART_NATIVE_COMPLETE trials=%d native_materials=%d%n",passed,registry.size());
    }
}
