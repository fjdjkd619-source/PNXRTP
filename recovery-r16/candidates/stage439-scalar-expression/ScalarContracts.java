package com.dfsek.terra.addons.noise.samplers.noise;
import com.dfsek.paralithic.*;
import com.dfsek.paralithic.eval.*;
import com.dfsek.paralithic.eval.parser.*;
import com.dfsek.terra.addons.noise.paralithic.noise.SeedContext;
import java.util.*;
public final class ScalarContracts {
 static Scope vars(String... names){Scope s=new Scope();for(String n:names)s.addInvocationVariable(n);return s;}
 static void same(double a,double b){if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("scalar bits differ");}
 public static void main(String[] args)throws Exception{
  if(!ExpressionScratch.SCALAR)throw new AssertionError("scalar fixture off");
  Parser p=new Parser();Expression e=p.parse("x+y*z",vars("x","y","z"));
  if(!(e instanceof PnxScalar3 scalar))throw new AssertionError("parent scalar admission absent");
  Expression bad=p.parse("w+x",vars("x","y","z","w"));
  if(bad instanceof PnxScalar3)throw new AssertionError("out of arity read admitted");
  same(bad.evaluate(new SeedContext(9),1,2,3,4),5);
  Random r=new Random(439);double[] special={0.0,-0.0,Double.POSITIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NaN,Double.MIN_VALUE,Double.MAX_VALUE};
  for(int i=0;i<100000;i++){
   double x=i<special.length?special[i]:r.nextGaussian(),y=r.nextGaussian(),z=r.nextDouble();long seed=r.nextLong();
   same(e.evaluate(new SeedContext(seed),x,y,z),scalar.pnxEvaluateThree(new SeedContext(seed),x,y,z));
   same(e.evaluate(new SeedContext(seed),x,y,z),ExpressionScratch.sample3(e,seed,x,y,z));
  }
  ExpressionScratchContracts.main(args);System.out.println("P121_EXPR_SCALAR_CONTRACTS exact=200001 plus nested/concurrent existing800001, invalid arity rejected");
 }
}
