package org.powernukkitx.terra;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.NativeBiomeRangeWriter;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
final class ExactBiomeBatch {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.biome.batch"),SHADOW=Boolean.getBoolean("pnxterra.biome.batch.shadow");
 static final AtomicLong CALLS=new AtomicLong(),MATCHES=new AtomicLong();
 static boolean apply(IChunk input,boolean immutable,BiomeProvider provider,long seed,int cx,int cz,int min,int max){
  if(!ENABLED||!immutable||!(input instanceof Chunk chunk)||chunk.isAvailable()||chunk.getGenerationState()!=org.powernukkitx.level.generator.ChunkGenerationState.GENERATING||
     !chunk.getBlockEntities().isEmpty()||!chunk.getEntities().isEmpty()||chunk.hasPersistentGenerationPublicationHold())return false;
  long began=System.nanoTime();int h=max-min+1;if(h<=0||h>512)throw new IllegalArgumentException("biome height");
  int[] ids=new int[h*256];Arrays.fill(ids,Integer.MIN_VALUE);
  for(int x=0;x<16;x++)for(int z=0;z<16;z++){
   final int offset=(x*16+z)*h;
   provider.getColumn(cx*16+x,cz*16+z,seed,min,max+1).forRanges(1,(from,to,biome)->{
    if(from<min||to>max+1||from>to)throw new IllegalStateException("native biome range out of bounds");
    int id=(Integer)biome.getPlatformBiome().getHandle();if(id==Integer.MIN_VALUE)throw new IllegalStateException("invalid reserved biome ID");
    Arrays.fill(ids,offset+from-min,offset+to-min,id);
   });
  }
  long calculated=System.nanoTime();NativeBiomeRangeWriter.apply(chunk,min,max,ids);
  long wrote=System.nanoTime();long n=CALLS.incrementAndGet();
  if(n==1||(n&31L)==0)System.out.printf(Locale.ROOT,"P121_BIOME_RANGE_BATCH n=%d calculateMs=%.3f writeMs=%.3f%n",n,(calculated-began)/1e6,(wrote-calculated)/1e6);
  if(SHADOW&&Math.floorMod(31*cx+cz,8)==0){
   Chunk reference=Chunk.builder().levelProvider(chunk.getProvider()).emptyChunk(cx,cz);
   for(int x=0;x<16;x++)for(int z=0;z<16;z++){
    final int lx=x,lz=z;
    provider.getColumn(cx*16+x,cz*16+z,seed,min,max+1).forRanges(1,(from,to,biome)->{
     int id=(Integer)biome.getPlatformBiome().getHandle();for(int y=from;y<to;y++)reference.setBiomeId(lx,y,lz,id);
    });
   }
   int count=0;
   for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=min;y<=max;y++){
    if(chunk.getBiomeId(x,y,z)!=reference.getBiomeId(x,y,z))throw new IllegalStateException("Exact biome batch native ID mismatch");count++;
   }
   if(!chunk.getBiomeState().snowAccumulation().equals(reference.getBiomeState().snowAccumulation()))throw new IllegalStateException("Exact biome batch native snow mismatch");
   if(!Arrays.deepEquals(NativeBiomeRangeWriter.paletteBytes(chunk),NativeBiomeRangeWriter.paletteBytes(reference)))throw new IllegalStateException("Exact biome batch native serialized palette mismatch");
   long m=MATCHES.incrementAndGet();System.out.printf("P121_BIOME_RANGE_SHADOW n=%d cells=%d nativePalette=exact snow=exact%n",m,count);
  }
  return true;
 }
}
