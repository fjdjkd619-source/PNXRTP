package org.powernukkitx.level;
import java.lang.reflect.Proxy;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.LevelProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;

public final class OrdinaryPhysicsFenceContracts {
 public static void main(String[] args) {
  LevelProvider provider=(LevelProvider)Proxy.newProxyInstance(LevelProvider.class.getClassLoader(),new Class<?>[]{LevelProvider.class},(p,m,a)->switch(m.getName()){
   case "getDimensionData" -> new DimensionData(0,-64,319,24);
   case "getCurrentTick" -> 0L;
   default -> throw new AssertionError(m.getName());
  });
  Chunk c=Chunk.builder().levelProvider(provider).emptyChunk(-4,7);
  var states=ChunkGenerationState.values();int cases=0;
  for(int i=0;i<states.length-1;i++){
   if(c.getGenerationState()!=states[i]||!Level.defersOrdinaryChunkPhysics(c,true)||Level.defersOrdinaryChunkPhysics(c,false))throw new AssertionError("incorrect stage gate "+states[i]);
   cases+=2;
   if(states[i]==ChunkGenerationState.NEEDS_COMPLETION)break;
   if(!c.compareAndSetGenerationState(states[i],states[i+1]))throw new AssertionError("stage transition");
  }
  if(!c.beginGenerationPublication()||!Level.defersOrdinaryChunkPhysics(c,true)||!Level.defersOrdinaryChunkPhysics(c,false))throw new AssertionError("storage complete still held");
  cases+=2;
  if(!c.confirmGenerationPublication()||Level.defersOrdinaryChunkPhysics(c,true)||Level.defersOrdinaryChunkPhysics(c,false))throw new AssertionError("released publication must tick");
  cases+=2;
  System.out.println("ORDINARY_PHYSICS_FENCE_CONTRACT_PASS cases="+cases+" real Chunk state transitions; owned native paths unchanged");
 }
}
