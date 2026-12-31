package org.powernukkitx.terra;
import com.dfsek.terra.addons.noise.samplers.noise.CellularSampler;
import java.util.SplittableRandom;
public class CellValueContracts {
 public static void main(String[]args){
   var r=new SplittableRandom(20261231);long checks=0;
   for(var d:CellularSampler.DistanceFunction.values())for(double freq:new double[]{0.005,0.125,1.0})for(double jitter:new double[]{0,1,2}){
     var sampler=new CellularSampler();sampler.setDistanceFunction(d);sampler.setReturnType(CellularSampler.ReturnType.CellValue);sampler.setFrequency(freq);sampler.setSalt(0xa0123456789abcdeL);sampler.setJitterModifier(jitter);
     var fast=SharedColumnMemo.CellValueSampler.tryBuild(sampler,true);if(fast==null)throw new AssertionError("exact sampler guard");
     long[] seeds={0,1,-1,Long.MIN_VALUE,Long.MAX_VALUE,r.nextLong()};
     for(long seed:seeds){
       for(int i=0;i<500;i++){
         double x=r.nextDouble(-4096,4096),y=r.nextDouble(-128,320),z=r.nextDouble(-4096,4096);
         if(i%100==0){x=(r.nextInt(-100,100)+0.5)/freq;y=-x;z=Math.nextUp(x);}
         for(int k=0;k<4;k++){
           double f=fast.noise(seed,x+k*0.01,y,z),n=sampler.noise(seed,x+k*0.01,y,z);
           if(Double.doubleToRawLongBits(f)!=Double.doubleToRawLongBits(n))throw new AssertionError("bit mismatch "+d);
           checks++;
         }
       }
     }
   }
   var non=new CellularSampler();non.setReturnType(CellularSampler.ReturnType.Distance);if(SharedColumnMemo.CellValueSampler.tryBuild(non,true)!=null)throw new AssertionError("non-cellvalue incorrectly specialized");
   System.out.println("P121_CELLVALUE_CONTRACT_PASS checks="+checks);
 }
}
