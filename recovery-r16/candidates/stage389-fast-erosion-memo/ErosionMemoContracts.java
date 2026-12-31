package com.dfsek.terra.addons.noise.samplers.noise;
import java.util.Random;
import com.dfsek.terra.addons.noise.samplers.noise.fractal.BrownianMotionSampler;
import com.dfsek.terra.addons.noise.samplers.noise.simplex.OpenSimplex2Sampler;
public final class ErosionMemoContracts{
 static void eq(double a,double b){if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("raw mismatch");}
 public static void main(String[]args)throws Exception{
  System.setProperty("pnxterra.erosion.memo","true");System.setProperty("pnxterra.erosion.memo.shadow","true");
  var d=new OpenSimplex2Sampler();d.setFrequency(.002);d.setSalt(724L);
  var a=new PseudoErosionSampler(4,.5,2.0,.8,.5,.5,.15,d,true,.2,.6,1.0,true);
  var rand=new Random(999);
  for(int i=0;i<2000;i++){
   double x=(rand.nextDouble()-.5)*100000,z=(rand.nextDouble()-.5)*100000;long seed=rand.nextLong();
   double truth=a.heightMap(seed,x,z);
   for(int y=0;y<4;y++)eq(ErosionMemo.sample(a,seed,x,z),truth);
  }
  eq(ErosionMemo.sample(a,999,-0.0,1),a.heightMap(999,-0.0,1));
  eq(ErosionMemo.sample(a,999,0.0,1),a.heightMap(999,0.0,1));
  d.setSalt(725);eq(ErosionMemo.sample(a,999,0.0,1),a.heightMap(999,0.0,1));
  d.setFrequency(.003);eq(ErosionMemo.sample(a,999,0.0,1),a.heightMap(999,0.0,1));
  var fractal=new BrownianMotionSampler(d);fractal.setFrequency(.15);fractal.setSalt(732);
  ErosionMemo.field(fractal.getClass().getSuperclass(),"octaves").setInt(fractal,4);ErosionMemo.field(fractal.getClass().getSuperclass(),"weightedStrength").setDouble(fractal,.25);ErosionMemo.field(fractal.getClass().getSuperclass(),"lacunarity").setDouble(fractal,2.0);ErosionMemo.field(fractal.getClass().getSuperclass(),"gain").setDouble(fractal,.5);ErosionMemo.field(fractal.getClass().getSuperclass(),"fractalBounding").setDouble(fractal,.533);
  var nested=new PseudoErosionSampler(4,.5,2.0,.8,.5,.5,.15,fractal,true,.2,.6,1.0,true);
  for(int i=0;i<1000;i++){double x=(rand.nextDouble()-.5)*2000,z=(rand.nextDouble()-.5)*2000;long seed=rand.nextLong();double truth=nested.heightMap(seed,x,z);for(int j=0;j<4;j++)eq(ErosionMemo.sample(nested,seed,x,z),truth);}
  eq(ErosionMemo.sample(nested,11,14.5,88),nested.heightMap(11,14.5,88));
  ErosionMemo.field(fractal.getClass().getSuperclass(),"gain").setDouble(fractal,.8);eq(ErosionMemo.sample(nested,11,14.5,88),nested.heightMap(11,14.5,88));
  d.setSalt(999);eq(ErosionMemo.sample(nested,11,14.5,88),nested.heightMap(11,14.5,88));
  ErosionMemo.field(fractal.getClass().getSuperclass(),"octaves").setInt(fractal,2);eq(ErosionMemo.sample(nested,11,14.5,88),nested.heightMap(11,14.5,88));
  var l=ErosionMemo.LOCAL.get();if(l.shadow<9000)throw new AssertionError("no reuse");
  System.out.println("P121_EROSION_CONTRACT_PASS shadow="+l.shadow);
 }
}
