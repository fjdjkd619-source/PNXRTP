package com.dfsek.terra.addons.noise.paralithic.noise;
import com.dfsek.paralithic.eval.PnxNoiseMemoScope;
import com.dfsek.terra.addons.noise.samplers.noise.simplex.OpenSimplex2Sampler;
import com.dfsek.terra.addons.noise.samplers.noise.fractal.RidgedFractalSampler;
import com.dfsek.terra.addons.noise.samplers.noise.DistanceSampler;
import com.dfsek.terra.addons.noise.math.CubicSpline;
import com.dfsek.terra.addons.noise.normalizer.CubicSplineNoiseSampler;
import com.dfsek.terra.api.noise.NoiseSampler;
import java.util.*;
public final class ExtraNoiseGraphContracts {
 static void same(double a,double b){if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("raw result mismatch");}
 public static void main(String[] args){
  var simplex=new OpenSimplex2Sampler();
  var ridged=new RidgedFractalSampler(simplex);
  var distance=new DistanceSampler(DistanceSampler.DistanceFunction.Euclidean,2,-3,5,true,20);
  var points=new ArrayList<>(List.of(new CubicSpline.Point(-1,-2,1),new CubicSpline.Point(0,0,.3),new CubicSpline.Point(1,4,2)));
  var spline=new CubicSplineNoiseSampler(simplex,new CubicSpline(points));
  boolean on=Boolean.getBoolean("pnxterra.fixture.exactNoiseMemoExtraGraph");
  try(var scope=PnxNoiseMemoScope.enter(true)){
   for(NoiseSampler sampler:List.of(ridged,distance,spline)){
    long before=PnxNoiseMemoScope.current().hits;
    for(int i=0;i<128;i++){
     double x=i*.123-9,z=i*.321+4;long seed=29-i;
     double exact=sampler.noise(seed,x,z);
     same(NoiseMemoCache.sample(sampler,seed,x,z),exact);
     same(NoiseMemoCache.sample(sampler,seed,x,z),exact);
    }
    long gained=PnxNoiseMemoScope.current().hits-before;
    if(on&&gained!=128||!on&&gained!=0)throw new AssertionError(sampler.getClass().getName()+" hits="+gained+" on="+on);
   }
   long v=PnxNoiseMemoScope.version();simplex.setFrequency(.125);
   if(PnxNoiseMemoScope.version()<=v)throw new AssertionError("mutation not fenced");
   same(NoiseMemoCache.sample(ridged,1,3,7),ridged.noise(1,3,7));same(NoiseMemoCache.sample(spline,1,3,7),spline.noise(1,3,7));
  }
  System.out.println("P121_MEMO_EXTRA_GRAPH_CONTRACTS PASS on="+on);
 }
}
