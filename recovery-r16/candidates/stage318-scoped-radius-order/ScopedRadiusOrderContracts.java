package org.powernukkitx.level;
import org.powernukkitx.level.generator.ChunkGenerationState;
public class ScopedRadiusOrderContracts {
 static final int FULL=ChunkGenerationState.COMPLETE.getNativeId(),ANCHOR=ChunkGenerationState.NEEDS_POPULATION.getNativeId(),PROJECTION=ChunkGenerationState.NEEDS_LIGHTING.getNativeId();
 static boolean covered(int x,int z,int view,int tick){
  if(x<=tick&&z<=tick)return true;
  float r=(2*view+1)*0.5f+1.7320508f;
  return x<=view&&z<=view&&(float)x*x+(float)z*z<r*r;
 }
 static int expected(int dx,int dz,int view,int tick){
  if(view<0||tick<0||view>12||tick>12)return FULL;
  int x=Math.abs(dx),z=Math.abs(dz);
  if(covered(x,z,view,tick))return FULL;
  return covered(Math.max(0,x-1),Math.max(0,z-1),view,tick)?PROJECTION:ANCHOR;
 }
 public static void main(String[]args){
  long n=0;int full=0,projection=0,anchor=0;
  for(int view=-1;view<=14;view++)for(int tick=-1;tick<=14;tick++)for(int dx=-24;dx<=24;dx++)for(int dz=-24;dz<=24;dz++){
   int a=PlayerChunkManager.scopedViewCeiling(dx,dz,view,tick),e=expected(dx,dz,view,tick);
   if(a!=e)throw new AssertionError("native role mismatch "+dx+","+dz+" view="+view+" tick="+tick+" got="+a+" expected="+e);
   n++;if(view==6&&tick==4){if(a==FULL)full++;else if(a==PROJECTION)projection++;else anchor++;}
  }
  if(full==0||projection==0||anchor==0)throw new AssertionError("missing roles");
  System.out.printf("P121_SCOPED_RADIUS_ORDER_CONTRACT_PASS checks=%d view6/tick4 full=%d projection=%d anchor=%d%n",n,full,projection,anchor);
 }
}
