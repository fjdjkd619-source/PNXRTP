package com.dfsek.terra.addons.noise.samplers.noise;
import com.dfsek.paralithic.*;
import com.dfsek.paralithic.eval.*;
import com.dfsek.paralithic.eval.parser.*;
import com.dfsek.terra.addons.noise.paralithic.noise.SeedContext;
public final class DirectExpressionMemoContracts{
 static Scope vars(){Scope s=new Scope();s.addInvocationVariable("x");s.addInvocationVariable("y");s.addInvocationVariable("z");return s;}
 static void same(double a,double b){if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("raw direct expression mismatch");}
 public static void main(String[] args)throws Exception{
  boolean on=Boolean.getBoolean("pnxterra.fixture.directExpressionMemo");
  Parser p=new Parser();Expression free=p.parse("x*x+z",vars()),sensitive=p.parse("x+y*z",vars()),signed=p.parse("1/x+z",vars());
  try(var scope=PnxNoiseMemoScope.enter(true)){
   for(int i=0;i<128;i++){
    long seed=i;double x=i*.125-8,z=i*.25+1;
    same(ExpressionScratch.sample3(free,seed,x,1,z),free.evaluate(new SeedContext(seed),x,1,z));
    same(ExpressionScratch.sample3(free,seed,x,-7,z),free.evaluate(new SeedContext(seed),x,-7,z));
   }
   long hits=PnxNoiseMemoScope.current().directHits;
   if(hits!=(on?128:0))throw new AssertionError("actual admitted y-independent hits="+hits+" mode="+on);
   same(ExpressionScratch.sample3(sensitive,5,2,1,3),5);
   same(ExpressionScratch.sample3(sensitive,5,2,4,3),14);
   if(PnxNoiseMemoScope.current().directHits!=hits)throw new AssertionError("y-sensitive admitted");
   same(ExpressionScratch.sample3(signed,1,+0.0,1,1),Double.POSITIVE_INFINITY);
   same(ExpressionScratch.sample3(signed,1,-0.0,1,1),Double.NEGATIVE_INFINITY);
  }
  if(PnxNoiseMemoScope.current()!=null)throw new AssertionError("scope leaked");
  System.out.println("P121_DIRECT_EXPR_MEMO_CONTRACTS PASS on="+on);
 }
}
