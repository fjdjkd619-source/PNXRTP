package org.powernukkitx.terra;

import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import java.security.MessageDigest;
import java.nio.charset.StandardCharsets;

/** Actual native final states of the nine reviewed scripts in all four rotations.
 * Base world is a flat recorder, not a feature placement or network test. */
public final class NativeDirectionalStructureProbe {
    static final List<String> IDS=List.of("abandoned_mine","beached_cutter","bell_tower","broken_drydock",
            "fishing_blind","quarry_crane","whale_skeleton","wrecked_galley","wreckers_cove");
    static final Pattern AXIS=Pattern.compile("axis=([xz])(?=[,\\]])");
    static final Pattern FACING=Pattern.compile("facing=(north|west|south|east)(?=[,\\]])");
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static int[] rotate(int x,int z,Rotation r){
        return switch(r){case NONE->new int[]{x,z};case CW_90->new int[]{z,-x};case CW_180->new int[]{-x,-z};case CCW_90->new int[]{-z,x};};
    }
    static int turns(Rotation r){return switch(r){case NONE->0;case CW_90->1;case CW_180->2;case CCW_90->3;};}
    static String rotateState(String s,int n){
        if((n&1)!=0){var a=AXIS.matcher(s);if(a.find())s=a.replaceAll("axis="+(a.group(1).equals("x")?"z":"x"));}
        var f=FACING.matcher(s);if(f.find()){var faces=List.of("north","west","south","east");s=f.replaceAll("facing="+faces.get((faces.indexOf(f.group(1))+n)%4));}
        return s;
    }
    public static void main(String[] args)throws Exception{
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();must(loaded.size()==1,"pack count");
        var pack=loaded.iterator().next();must(platform.dependencyReach(pack)==256,"safe reach");
        var gen=pack.getGeneratorProvider().newInstance(pack);var bh=platform.getWorldHandle();
        var air=bh.air();var stone=bh.createBlockState("minecraft:stone");
        int totalMismatch=0,totalChecks=0;boolean guarded=args.length==2&&args[1].equals("--guard");
        try(var out=Files.newBufferedWriter(Path.of(args[0]),StandardOpenOption.CREATE_NEW)){
            out.write("id\tseed\trotation\tbase_cells\tfinal_cells\tdirectional_cells\tmismatch\tfirst_mismatch\tbase_full_digest\tattempts\treads\tguard\n");
            for(var id:IDS)for(long seed:new long[]{20261227,20261228}){
                Structure struct=pack.getRegistry(Structure.class).getByID("fantasy_"+id).orElseThrow();
                Map<ExactGeometryProbe.Pos,com.dfsek.terra.api.block.state.BlockState> base=null;
                for(var r:List.of(Rotation.NONE,Rotation.CW_90,Rotation.CW_180,Rotation.CCW_90)){
                    var rec=new ExactGeometryProbe.Recorder(pack,gen,air,stone,seed);
                    var turn=switch(r){case NONE->Bounds3i.QuarterTurn.NONE;case CW_90->Bounds3i.QuarterTurn.COUNTERCLOCKWISE_90;case CW_180->Bounds3i.QuarterTurn.HALF;case CCW_90->Bounds3i.QuarterTurn.CLOCKWISE_90;};
                    var guard=guarded?new PlacementRuntimeGuard(OrigenBoundsCatalog.requireVerified("fantasy_"+id),0,96,0,turn):null;
                    var world=(WritableWorld)Proxy.newProxyInstance(NativeDirectionalStructureProbe.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,a)->{
                        if(guard!=null&&!m.isDefault()&&m.getName().equals("getBlockState")){var k=rec.pos(a);guard.beforeRead(k.x(),k.y(),k.z(),true);}
                        else if(guard!=null&&!m.isDefault()&&m.getName().equals("setBlockState")){var k=rec.pos(a);guard.beforeWrite(k.x(),k.y(),k.z());guard.beforeImplicitWriteRead(k.x(),k.y(),k.z(),true);}
                        return rec.invoke(o,m,a);
                    });
                    must(struct.generate(Vector3Int.of(0,96,0),world,new Random(seed),r)&&rec.failure.isEmpty(),"generate "+id+" "+r);
                    if(guard!=null){must(guard.failureReason()==null,"guard failure "+id+" "+r);guard.complete();}
                    if(base==null)base=rec.writes;
                    int directional=0,mismatch=0;String first="-";
                    var hash=MessageDigest.getInstance("SHA-256");
                    must(base.size()==rec.writes.size(),"geometry cardinality "+id+" "+r);
                    for(var e:base.entrySet().stream().sorted(Map.Entry.comparingByKey(Comparator.comparingInt(ExactGeometryProbe.Pos::x).thenComparingInt(ExactGeometryProbe.Pos::y).thenComparingInt(ExactGeometryProbe.Pos::z))).toList()){
                        var p=e.getKey();int[] xy=rotate(p.x(),p.z(),r);
                        var actual=rec.writes.get(new ExactGeometryProbe.Pos(xy[0],p.y(),xy[1]));
                        must(actual!=null,"missing rotated coordinate "+id+" "+p);
                        String orig=e.getValue().getAsString(true), got=actual.getAsString(true);
                        must(e.getValue().getAsString(false).equals(actual.getAsString(false)),"rotated material mismatch "+id+" "+p);
                        hash.update((p+" "+orig+"\n").getBytes(StandardCharsets.UTF_8));
                        // Only literal horizontal axis and explicitly facing stairs are audited.
                        // Other directional/default materials are not declared certified.
                        boolean check=(List.of("minecraft:spruce_log[","minecraft:oak_log[","minecraft:bone_block[").stream().anyMatch(orig::startsWith)&&AXIS.matcher(orig).find())
                            ||(orig.startsWith("minecraft:stone_brick_stairs[")&&FACING.matcher(orig).find());
                        if(!check)continue;
                        directional++;String expected=rotateState(orig,turns(r));
                        if(!got.equals(expected)){mismatch++;if(first.equals("-"))first=p+" "+expected+" != "+got;}
                    }
                    must(directional>0,"no checked directional cells "+id);
                    totalMismatch+=mismatch;totalChecks+=directional;
                    out.write(String.join("\t",id,""+seed,r.toString(),""+base.size(),""+rec.writes.size(),""+directional,""+mismatch,first,HexFormat.of().formatHex(hash.digest()),""+rec.attempts,""+rec.reads,guard==null?"not_requested":guard.snapshot().state().name())+"\n");out.flush();
                }
            }
        }
        System.out.printf("NATIVE_DIRECTIONAL_STRUCTURE checks=%d mismatches=%d%n",totalChecks,totalMismatch);
    }
}
