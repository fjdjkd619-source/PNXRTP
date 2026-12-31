package com.dfsek.terra.addons.noise.paralithic.noise;
import com.dfsek.paralithic.eval.PnxNoiseMemoScope;
import com.dfsek.terra.addons.noise.samplers.noise.simplex.OpenSimplex2Sampler;
import com.dfsek.terra.api.noise.NoiseSampler;
public final class ScopedNoiseMemoContracts {
 static void same(double a,double b){if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("exact cache");}
 static void yes(boolean b){if(!b)throw new AssertionError("scope/cache proof");}
 public static void main(String[] args){
  var simplex=new OpenSimplex2Sampler();var wrap=new NoiseFunction2(simplex);var salted=new SaltedNoiseFunction2(simplex);
  var c=new SeedContext(1234);double x=19.125,z=-37.25;
  try(var scope=PnxNoiseMemoScope.enter(true)){
    double a=wrap.eval(c,x,z);same(a,wrap.eval(c,x,z));same(a,simplex.noise(1234,x,z));
    yes(PnxNoiseMemoScope.current().hits>0);
    same(salted.eval(c,x,z,123.75),simplex.noise(1357,x,z));
    long version=PnxNoiseMemoScope.version();simplex.setFrequency(.123);yes(PnxNoiseMemoScope.version()>version&&!PnxNoiseMemoScope.mutating());
    same(wrap.eval(c,x,z),simplex.noise(1234,x,z));
    NoiseSampler stateful=new NoiseSampler(){int n;public double noise(long seed,double a,double b){return ++n;}public double noise(long seed,double a,double b,double d){return ++n;}};
    same(NoiseMemoCache.sample(stateful,1,2,3),1);same(NoiseMemoCache.sample(stateful,1,2,3),2);
    yes(PnxNoiseMemoScope.current().rejections>0);
  }
  yes(PnxNoiseMemoScope.current()==null);
  try(var scope=PnxNoiseMemoScope.enter(true)){same(wrap.eval(c,x,z),simplex.noise(1234,x,z));}
  System.out.println("P121_SCOPED_NOISE_MEMO_CONTRACTS PASS exact native and salted primitive input, setter invalidation, stateful unpinned fallback, close");
 }
}
