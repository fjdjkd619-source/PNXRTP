package org.powernukkitx.level;
import java.lang.reflect.*;
import org.powernukkitx.level.generator.ChunkGenerationState;
public final class InitialPublicationWindowContracts {
 static void must(boolean v){if(!v)throw new AssertionError();}
 static Method visible;static int count(int r)throws Exception{int n=0;for(int x=-r;x<=r;x++)for(int z=-r;z<=r;z++)if((boolean)visible.invoke(null,x,z,r))n++;return n;}
 public static void main(String[] args)throws Exception{
  visible=PlayerChunkManager.class.getDeclaredMethod("isInChunkViewRadius",int.class,int.class,int.class);visible.setAccessible(true);
  int tested=0;for(int display=1;display<=12;display++){int max=count(display);for(int required=1;required<=max+3;required++){
   int r=PlayerChunkManager.initialPublicationDistance(display,required);must(r>=0&&r<=display);if(required<=max){must(count(r)>=required);if(r>0)must(count(r-1)<required);}else must(r==display);tested++;
  }}
  int r=PlayerChunkManager.initialPublicationDistance(6,56);must(r==4&&count(6)>=56&&count(r)>=56);
  int complete=ChunkGenerationState.COMPLETE.getNativeId(),projection=ChunkGenerationState.NEEDS_LIGHTING.getNativeId(),anchor=ChunkGenerationState.NEEDS_POPULATION.getNativeId();
  for(int x=-4;x<=4;x++)for(int z=-4;z<=4;z++)must(PlayerChunkManager.scopedViewCeiling(x,z,r,4)==complete);
  must(PlayerChunkManager.scopedViewCeiling(5,0,r,4)==projection);must(PlayerChunkManager.scopedViewCeiling(6,0,r,4)==anchor);must(PlayerChunkManager.scopedViewCeiling(6,0,6,4)==complete);
  System.out.printf("INITIAL_PUBLICATION_WINDOW_CONTRACT_PASS tested=%d configuredFull=%d initial=%d threshold=56 allowed=%d preservesTick4=true promotionFull=true%n",tested,count(6),r,count(r));
 }
}
