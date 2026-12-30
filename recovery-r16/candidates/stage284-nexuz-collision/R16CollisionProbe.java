package org.powernukkitx.terra.probe;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.*;
import org.powernukkitx.level.generator.object.structures.utils.NativeStructureReservations;
import org.powernukkitx.level.generator.populator.normal.*;
import java.util.*;
public final class R16CollisionProbe extends PluginBase{
 static final int X=198,Y=-60,Z=24,CX=12,CZ=1;
 static void inspect(IChunk c){
  var hit=NativeStructureReservations.forChunk(c.getLevel(),c.getLevel().getGenerator(),CX,CZ);
  System.out.printf("R16_COLLISION_TARGET state=%s block=%s reserved=%s pieces=%d physical=%s%n",c.getGenerationState(),c.getBlockState(X&15,Y,Z&15,0).getIdentifier(),hit.firstHit(X,Y,Z),hit.pieceCount(),c.getLevel().getPhysicalChunkIfLoaded(CX,CZ)==c);
  for(var e:c.getBlockEntities().values())System.out.printf("R16_COLLISION_ACTOR %d,%d,%d class=%s id=%s matching=%s%n",e.getFloorX(),e.getFloorY(),e.getFloorZ(),e.getClass().getName(),e.getNbt().getString("id"),e.getFloorX()==X&&e.getFloorY()==Y&&e.getFloorZ()==Z);
  var v=c.getAabbVolumes();var boxes=new HashMap<Integer,org.powernukkitx.level.structure.AabbVolumes.BoundingBox>();var types=new HashMap<Integer,String>();v.getBoundingBoxes().forEach(b->boxes.put(b.id(),b));v.getStructureTypes().forEach(t->types.put(t.id(),t.type()));
  for(var a:v.getDynamicSpawnAreas()){var b=boxes.get(a.boundingBoxId());if(b!=null)System.out.printf("R16_COLLISION_AABB type=%s full=%s bounds=%s hit=%s%n",types.get(a.structureId()),a.fullBoundingBox(),b,b.contains(X,Y,Z));}
 }
 @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
   try{var l=getServer().getDefaultLevel();if(l.getSeed()!=20261228L)throw new IllegalStateException("wrong seed");var r=NativeStructureReservations.forChunk(l,l.getGenerator(),CX,CZ);System.out.println("R16_COLLISION_DETACHED reserved="+r.firstHit(X,Y,Z)+" pieces="+r.pieceCount());
    var f=Level.class.getDeclaredField("chunkGenerationManager");f.setAccessible(true);var m=(ChunkGenerationManager)f.get(l);
    m.requestToState(CX,CZ,ChunkGenerationState.NEEDS_POPULATION,true).whenComplete((c,err)->{
      if(err!=null){getLogger().error("R16_COLLISION_ANCHOR_FAILED",err);return;}
      try{inspect(c);System.out.println("R16_COLLISION_ANCHOR_INSPECTED");if(Boolean.getBoolean("r16.collision.complete")){
         m.requestToState(CX,CZ,ChunkGenerationState.COMPLETE,true).whenComplete((complete,fail)->{if(fail!=null)getLogger().error("R16_COLLISION_COMPLETE_FAILED",fail);else{inspect(complete);System.out.println("R16_COLLISION_COMPLETE_INSPECTED");}});
      }}catch(Throwable e){getLogger().error("R16_COLLISION_INSPECT_FAILED",e);}
    });
   }catch(Throwable e){getLogger().error("R16_COLLISION_PROBE_FAILED",e);}
 },1);}
}
