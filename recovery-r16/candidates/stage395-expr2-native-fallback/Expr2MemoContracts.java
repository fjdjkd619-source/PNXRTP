package com.dfsek.terra.addons.noise.samplers.noise;
import java.util.Random;
import com.dfsek.terra.api.noise.NoiseSampler;
import com.dfsek.terra.addons.noise.samplers.noise.fractal.BrownianMotionSampler;
import com.dfsek.terra.addons.noise.samplers.noise.simplex.OpenSimplex2Sampler;
public final class Expr2MemoContracts {
 static void eq(double a,double b){if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("raw mismatch");}
 static void cases(NoiseSampler sampler,Random r){for(int i=0;i<1000;i++){long seed=r.nextLong();double x=r.nextDouble()*500-250,z=r.nextDouble()*500-250;double exact=sampler.noise(seed,x,z);for(int k=0;k<4;k++)eq(Expr2Memo.sample(sampler,seed,x,z),exact);}}
 public static void main(String[]args){
  System.setProperty("pnxterra.expr2.memo","true");System.setProperty("pnxterra.expr2.memo.shadow","true");
  var r=new Random(999);var leaf=new OpenSimplex2Sampler();leaf.setFrequency(.005);leaf.setSalt(777);cases(leaf,r);
  var fractal=new BrownianMotionSampler(leaf);fractal.setOctaves(4);fractal.setWeightedStrength(.3);fractal.setFrequency(.11);fractal.setSalt(123);cases(fractal,r);
  var pseudo=new PseudoErosionSampler(4,.5,2,.8,.5,.5,.15,fractal,true,.2,.6,1,true);cases(pseudo,r);
  for(var sampler:new NoiseSampler[]{leaf,fractal,pseudo}){eq(Expr2Memo.sample(sampler,11,-0.0,44),sampler.noise(11,-0.0,44));eq(Expr2Memo.sample(sampler,11,0.0,44),sampler.noise(11,0.0,44));}
  fractal.setGain(.81);eq(Expr2Memo.sample(pseudo,11,0.0,44),pseudo.noise(11,0.0,44));
  leaf.setSalt(778);eq(Expr2Memo.sample(fractal,11,0.0,44),fractal.noise(11,0.0,44));
  fractal.setOctaves(2);eq(Expr2Memo.sample(fractal,11,0.0,44),fractal.noise(11,0.0,44));
  if(!Expr2Memo.eligible(leaf)||!Expr2Memo.eligible(fractal)||!Expr2Memo.eligible(pseudo)||Expr2Memo.eligible(null))throw new AssertionError("exact eligible guard mismatch");
  var l=Expr2Memo.LOCAL.get();if(l.shadow<9000||l.simplex==0||l.brownian==0||l.pseudo==0)throw new AssertionError("actual exact sampler reuse absent");
  System.out.printf("P121_EXPR2_CONTRACT_PASS exactShadow=%d simplex=%d brownian=%d pseudo=%d%n",l.shadow,l.simplex,l.brownian,l.pseudo);
 }
}
