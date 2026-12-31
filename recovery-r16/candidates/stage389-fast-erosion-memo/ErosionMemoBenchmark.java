package com.dfsek.terra.addons.noise.samplers.noise;
import java.util.*;
import com.dfsek.terra.addons.noise.samplers.noise.fractal.BrownianMotionSampler;
import com.dfsek.terra.addons.noise.samplers.noise.simplex.OpenSimplex2Sampler;
public final class ErosionMemoBenchmark {
 static final int N=4096,REPEAT=24;
 record Result(long hash,double ms){}
 static Result run(PseudoErosionSampler a,double[] x,double[] z,int mode){
  long begin=System.nanoTime(),hash=0;
  for(int i=0;i<N;i++)for(int y=0;y<REPEAT;y++){
   double d=mode==0?a.heightMap(999,x[i],z[i]):mode==1?LegacyErosionMemo.sample(a,999,x[i],z[i]):ErosionMemo.sample(a,999,x[i],z[i]);
   hash=hash*0x9e3779b97f4a7c15L+Double.doubleToRawLongBits(d);
  }return new Result(hash,(System.nanoTime()-begin)/1e6);
 }
 public static void main(String[]args)throws Exception{
  System.setProperty("pnxterra.erosion.memo","true");System.setProperty("pnxterra.erosion.memo.shadow","false");
  var d=new OpenSimplex2Sampler();d.setFrequency(.002);d.setSalt(724L);
  var f=new BrownianMotionSampler(d);f.setFrequency(.15);f.setSalt(732);
  var c=f.getClass().getSuperclass();
  ErosionMemo.field(c,"octaves").setInt(f,4);ErosionMemo.field(c,"weightedStrength").setDouble(f,.25);ErosionMemo.field(c,"lacunarity").setDouble(f,2);ErosionMemo.field(c,"gain").setDouble(f,.5);ErosionMemo.field(c,"fractalBounding").setDouble(f,.533);
  var a=new PseudoErosionSampler(4,.5,2.0,.8,.5,.5,.15,f,true,.2,.6,1.0,true);
  var r=new Random(999);var x=new double[N];var z=new double[N];for(int i=0;i<N;i++){x[i]=r.nextDouble()*128-64;z[i]=r.nextDouble()*128-64;}
  for(int i=0;i<2;i++){run(a,x,z,0);run(a,x,z,1);run(a,x,z,2);}
  for(int round=0;round<3;round++){
   var nativeResult=run(a,x,z,0);Result old,next;
   if((round&1)==0){old=run(a,x,z,1);next=run(a,x,z,2);}else{next=run(a,x,z,2);old=run(a,x,z,1);}
   if(nativeResult.hash()!=old.hash()||old.hash()!=next.hash())throw new AssertionError("native raw result benchmark aggregate mismatch");
   System.out.printf(Locale.ROOT,"P121_EROSION_MICROBENCH round=%d samples=%d nativeMs=%.3f reflectionMemoMs=%.3f varHandleMemoMs=%.3f%n",round,N*REPEAT,nativeResult.ms(),old.ms(),next.ms());
  }
 }
}
