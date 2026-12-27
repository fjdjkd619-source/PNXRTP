package org.powernukkitx.terra;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.block.state.BlockState;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
/** Check all final overwritten cells and supported two-block-clear walkways on the actual compiled
 * four orientations. Fictional building, not visual/terrain/player acceptance. */
public final class OriginalBathhouseWitness{
    static final int[][] WAY={{0,-18},{0,0},{-4,2},{-5,5},{6,1},{-5,13},{5,13}};
    static ExactGeometryProbe.Pos rot(int x,int y,int z,Rotation r){
        return switch(r){case NONE->new ExactGeometryProbe.Pos(x,y+96,z);case CW_90->new ExactGeometryProbe.Pos(z,y+96,-x);
            case CW_180->new ExactGeometryProbe.Pos(-x,y+96,-z);case CCW_90->new ExactGeometryProbe.Pos(-z,y+96,x);};
    }
    static Set<ExactGeometryProbe.Pos> route(ExactGeometryProbe.Recorder rec,Rotation rotation){
        var seen=new HashSet<ExactGeometryProbe.Pos>();var q=new ArrayDeque<ExactGeometryProbe.Pos>();q.add(rot(0,0,-18,rotation));
        while(!q.isEmpty()){
            var v=q.remove();if(seen.contains(v)||Math.abs(v.x())>24||Math.abs(v.z())>24)continue;
            var ground=rec.writes.get(v);if(ground==null||ground.isAir()||ground.getBlockType().isWater()||!ground.getBlockType().isSolid())continue;
            boolean usable=true;for(int y=1;y<=2;y++){var above=rec.writes.get(new ExactGeometryProbe.Pos(v.x(),v.y()+y,v.z()));if(above==null||!above.isAir())usable=false;}if(!usable)continue;
            seen.add(v);for(int[] d:new int[][]{{1,0},{-1,0},{0,1},{0,-1}})q.add(new ExactGeometryProbe.Pos(v.x()+d[0],v.y(),v.z()+d[1]));
        }
        for(var goal:WAY)if(!seen.contains(rot(goal[0],0,goal[1],rotation)))throw new AssertionError("unreachable authored waypoint "+Arrays.toString(goal));
        return seen;
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=3||!OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:"+args[2]))throw new IllegalArgumentException("real rebuilt catalog must match pack");
        long seed=Long.parseLong(args[0]);var expected=Files.readAllLines(Path.of(args[1]));Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var p=platform.getConfigRegistry().entries().iterator().next();if(platform.dependencyReach(p)!=256)throw new AssertionError("modified pack reused certificate");
        var g=p.getGeneratorProvider().newInstance(p);var h=platform.getWorldHandle();var script=p.getRegistry(Structure.class).getByID("fantasy_spring_bathhouse").orElseThrow();
        var peer=p.getRegistry(Structure.class).getByID("fantasy_mosaic_bath").orElseThrow();var materials=new HashMap<String,BlockState>();
        for(Rotation r:Rotation.values()){
            var rec=new ExactGeometryProbe.Recorder(p,g,h.air(),h.createBlockState("minecraft:stone"),seed);var stone=h.createBlockState("minecraft:stone");
            var turn=switch(r){case NONE->Bounds3i.QuarterTurn.NONE;case CW_90->Bounds3i.QuarterTurn.COUNTERCLOCKWISE_90;case CW_180->Bounds3i.QuarterTurn.HALF;case CCW_90->Bounds3i.QuarterTurn.CLOCKWISE_90;};
            var guard=new PlacementRuntimeGuard(OrigenBoundsCatalog.requireProfile("fantasy_spring_bathhouse"),0,96,0,turn);
            var world=(WritableWorld)Proxy.newProxyInstance(OriginalBathhouseWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,args0)->{
                if(!m.isDefault() && m.getName().equals("getBlockState")){
                    var k=rec.pos(args0);guard.beforeRead(k.x(),k.y(),k.z(),true);rec.reads++;return rec.writes.getOrDefault(k,stone);
                }
                if(!m.isDefault() && m.getName().equals("setBlockState")){
                    var k=rec.pos(args0);guard.beforeWrite(k.x(),k.y(),k.z());guard.beforeImplicitWriteRead(k.x(),k.y(),k.z(),true);
                }
                return rec.invoke(o,m,args0);
            });
            if(!script.generate(Vector3Int.of(0,96,0),world,new Random(seed),r)||!rec.failure.isEmpty()||rec.writes.size()!=expected.size())throw new AssertionError("failed/incomplete compiled original "+rec.writes.size()+"/"+expected.size()+" "+rec.failure);
            if(guard.failureReason()!=null)throw new AssertionError(guard.failureReason());guard.complete();
            if(guard.snapshot().state()!=PlacementRuntimeGuard.State.COMPLETED)throw new AssertionError("guard not complete");
            for(String s:expected){String[] a=s.split("\t");var key=rot(Integer.parseInt(a[0]),Integer.parseInt(a[1]),Integer.parseInt(a[2]),r);var actual=rec.writes.get(key);var want=materials.computeIfAbsent(a[3],m->h.createBlockState("minecraft:"+m));
                if(actual==null||!actual.getHandle().equals(want.getHandle()))throw new AssertionError("position/material difference at "+key+" "+a[3]);}
            var occupied=rec.writes.entrySet().stream().filter(e->!e.getValue().isAir()).map(Map.Entry::getKey).toList();String shape=ExactGeometryProbe.geometry(occupied);var walk=route(rec,r);
            var prior=new ExactGeometryProbe.Recorder(p,g,h.air(),h.createBlockState("minecraft:stone"),seed);var world2=(WritableWorld)Proxy.newProxyInstance(OriginalBathhouseWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},prior);
            if(!peer.generate(Vector3Int.of(0,96,0),world2,new Random(seed),r)||!prior.failure.isEmpty())throw new AssertionError("mosaic peer failed");
            String other=ExactGeometryProbe.geometry(prior.writes.entrySet().stream().filter(e->!e.getValue().isAir()).map(Map.Entry::getKey).toList());if(other.equals(shape))throw new AssertionError("same material-blind silhouette as historical bath");
            System.out.printf("BATHHOUSE_PASS seed=%d rotation=%s writes=%d nonair=%d materials=%d walkable=%d waypoints=%d d4=%s unchangedMosaicD4=%s reach=256 explicitHostileClearance=true matchedPlacementGuard=COMPLETE%n",seed,r,rec.attempts,occupied.size(),materials.size(),walk.size(),WAY.length,shape,other);
        }
    }
}
