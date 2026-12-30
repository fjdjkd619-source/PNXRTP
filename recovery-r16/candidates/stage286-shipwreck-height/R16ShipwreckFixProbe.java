package org.powernukkitx.terra.probe;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.*;
import org.powernukkitx.level.generator.object.structures.utils.NativeStructureReservations;
import org.powernukkitx.level.generator.populator.normal.ShipwreckPopulator;
import org.powernukkitx.block.BlockLightProperties;
import java.util.*;
public final class R16ShipwreckFixProbe extends PluginBase{
 static final int X=198,Y=-60,Z=24,CX=12,CZ=1;
 static void must(boolean v,String m){if(!v)throw new IllegalStateException(m);}
 static void verifyHeight(IChunk c){
  var detached=((NativeTerrainAccess)c.getLevel().getGenerator()).nativeTerrainForPlacement(c.getX(),c.getZ());
  int min=Integer.MAX_VALUE,max=Integer.MIN_VALUE,checked=0;
  for(int x=0;x<16;x++)for(int z=0;z<16;z++){int actual=c.getHeightMap(x,z),expected=detached.height(x,z);must(actual==expected,"height mismatch "+x+","+z+" native="+actual+" detached="+expected);min=Math.min(min,actual);max=Math.max(max,actual);checked++;}
  System.out.printf("R16_SHIP_HEIGHT_EXACT chunk=%d,%d columns=%d min=%d max=%d sample=%d%n",c.getX(),c.getZ(),checked,min,max,c.getHeightMap(5,5));
 }
 static String actorFingerprint(IChunk c){
  var actor=new TreeMap<String,String>();
  for(var e:c.getBlockEntities().values())if(e instanceof org.powernukkitx.blockentity.BlockEntityChest ch){
   e.saveNBT();
   var contents=ch.getInventory().getContents();
   var key=e.getFloorX()+","+e.getFloorY()+","+e.getFloorZ();
   actor.put(key,new TreeMap<>(contents).toString());System.out.printf("R16_SHIP_ACTOR %s items=%d%n",key,contents.size());
  }
  return actor.toString();
 }
 static void inspect(IChunk c){
  var hit=NativeStructureReservations.forChunk(c.getLevel(),c.getLevel().getGenerator(),CX,CZ);
  var old=c.getBlockState(X&15,Y,Z&15,0).getIdentifier();
  System.out.printf("R16_SHIP_FIXED_TARGET state=%s oldCell=%s oldReserved=%s pieces=%d physical=%s%n",c.getGenerationState(),old,hit.firstHit(X,Y,Z),hit.pieceCount(),c.getLevel().getPhysicalChunkIfLoaded(CX,CZ)==c);
  must(!old.equals("minecraft:chest"),"old bottom chest still present");
  for(var e:c.getBlockEntities().values())if(e instanceof org.powernukkitx.blockentity.BlockEntityChest){
     must(!(e.getFloorX()==X&&e.getFloorY()==Y&&e.getFloorZ()==Z),"old actor still present");
     must("minecraft:shipwreck".equals(hit.firstHit(e.getFloorX(),e.getFloorY(),e.getFloorZ())),"new ship chest unreserved");
  }
 }
 @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
   try{var l=getServer().getDefaultLevel();must(l.getSeed()==20261228L,"seed");var f=Level.class.getDeclaredField("chunkGenerationManager");f.setAccessible(true);var m=(ChunkGenerationManager)f.get(l);
    m.requestToState(12,0,ChunkGenerationState.NEEDS_STRUCTURE_PP,true).whenComplete((originTerrain,err)->{
      if(err!=null){getLogger().error("R16_SHIP_FIX_FAILED",err);return;}
      try{
        verifyHeight(originTerrain);var boxes=ShipwreckPopulator.protectedPieceBounds(l,l.getGenerator(),CX,CZ);
        System.out.println("R16_SHIP_NEW_DETACHED_BOXES "+boxes.stream().map(b->java.util.Arrays.toString(b.createTag())).toList());
        must(!boxes.isEmpty(),"proper shipwreck disappeared");
        getServer().getScheduler().scheduleDelayedTask(this,()->m.requestToState(CX,CZ,ChunkGenerationState.NEEDS_POPULATION,true).whenComplete((target,error)->{
          if(error!=null){getLogger().error("R16_SHIP_FIX_FAILED",error);return;}
          try{inspect(target);String pre=actorFingerprint(target);must(!pre.equals("{}"),"shipwreck target actors absent");
            getServer().getScheduler().scheduleDelayedTask(this,()->m.requestToState(12,0,ChunkGenerationState.NEEDS_POPULATION,true).whenComplete((origin,fail)->{
              if(fail!=null){getLogger().error("R16_SHIP_FIX_FAILED",fail);return;}
              try{inspect(target);must(pre.equals(actorFingerprint(target)),"neighbor origin changed target actor");
                getServer().getScheduler().scheduleDelayedTask(this,()->m.requestToState(CX,CZ,ChunkGenerationState.COMPLETE,true).whenComplete((complete,finalErr)->{
                  if(finalErr!=null){getLogger().error("R16_SHIP_FIX_FAILED",finalErr);return;}
                  try{inspect(complete);must(pre.equals(actorFingerprint(complete)),"final projection changed native loot");System.out.println("R16_SHIP_FIX_COMPLETE_PASS");}
                  catch(Throwable e){getLogger().error("R16_SHIP_FIX_FAILED",e);}
                }),1);
              }catch(Throwable e){getLogger().error("R16_SHIP_FIX_FAILED",e);}
            }),1);
          }catch(Throwable e){getLogger().error("R16_SHIP_FIX_FAILED",e);}
        }),1);
      }catch(Throwable e){getLogger().error("R16_SHIP_FIX_FAILED",e);}
    });
   }catch(Throwable e){getLogger().error("R16_SHIP_FIX_FAILED",e);}
 },1);}
}
