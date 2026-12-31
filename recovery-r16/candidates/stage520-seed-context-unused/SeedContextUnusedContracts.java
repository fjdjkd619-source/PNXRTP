package com.dfsek.terra.addons.noise.samplers.noise;
import com.dfsek.paralithic.*;
import com.dfsek.paralithic.eval.parser.*;
import com.dfsek.paralithic.functions.dynamic.*;
import com.dfsek.paralithic.node.Statefulness;
import com.dfsek.terra.addons.noise.paralithic.noise.SeedContext;
import java.util.*;
public final class SeedContextUnusedContracts {
 static Scope vars(String... names){Scope s=new Scope();for(String n:names)s.addInvocationVariable(n);return s;}
 static void same(double a,double b){if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("raw bits");}
 public static void main(String[] args)throws Exception{
  Parser p=new Parser();Expression pure=p.parse("x+y*z",vars("x","y","z"));
  if(!ExpressionScratch.seedContextUnused(pure))throw new AssertionError("pure expression proof missing");
  p.registerFunction("seedtest",new DynamicFunction(){
   public double eval(double... a){throw new AssertionError("no context");}
   public double eval(Context c,double... a){return ((SeedContext)c).getSeed()+a[0];}
   public int getArgNumber(){return 1;}
   public Statefulness statefulness(){return Statefulness.CONTEXTUAL;}
  });
  Expression uses=p.parse("seedtest(x)+y*z",vars("x","y","z"));
  if(ExpressionScratch.seedContextUnused(uses))throw new AssertionError("context consumer admitted");
  var r=new Random(520);
  for(int i=0;i<100000;i++){long seed=r.nextLong();double x=r.nextGaussian(),y=r.nextGaussian(),z=r.nextGaussian();
   same(pure.evaluate(new SeedContext(seed),x,y,z),ExpressionScratch.sample3(pure,seed,x,y,z));
   same(uses.evaluate(new SeedContext(seed),x,y,z),ExpressionScratch.sample3(uses,seed,x,y,z));
  }
  System.out.println("P121_SEED_UNUSED_CONTRACTS PASS 200000 changing seed comparisons; context consumer rejected");
 }
}
