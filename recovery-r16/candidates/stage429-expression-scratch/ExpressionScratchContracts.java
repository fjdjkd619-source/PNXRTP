package com.dfsek.terra.addons.noise.samplers.noise;
import com.dfsek.paralithic.*;
import com.dfsek.paralithic.eval.parser.*;
import com.dfsek.paralithic.functions.dynamic.*;
import com.dfsek.paralithic.node.Statefulness;
import com.dfsek.terra.addons.noise.paralithic.noise.SeedContext;
import java.util.*;
import java.util.concurrent.*;
public final class ExpressionScratchContracts {
 static void same(double a,double b){if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("expression raw bits "+a+" "+b);}
 static Scope vars(String... names){Scope s=new Scope();for(String n:names)s.addInvocationVariable(n);return s;}
 public static void main(String[] args)throws Exception{
  if(!ExpressionScratch.ENABLED)throw new AssertionError("unit flag");
  Parser parser=new Parser();Expression e=parser.parse("x+y*z",vars("x","y","z"));if(!ExpressionScratch.eligible(e))throw new AssertionError("native generated expression not admitted");
  Expression normal=parser.parse("input*input-2",vars("input"));if(!ExpressionScratch.eligible(normal))throw new AssertionError("normalizer not admitted");
  parser.registerFunction("nested",new DynamicFunction(){
   public double eval(double... a){return ExpressionScratch.sample3(e,999,a[0],a[1],3);}
   public double eval(Context c,double... a){return eval(a);}
   public int getArgNumber(){return 2;}
   public Statefulness statefulness(){return Statefulness.CONTEXTUAL;}
  });
  Expression outer=parser.parse("x+nested(y,z)+z",vars("x","y","z"));if(!ExpressionScratch.eligible(outer))throw new AssertionError("nested outer not admitted");
  try(var exec=Executors.newFixedThreadPool(4)){
   List<Future<?>> jobs=new ArrayList<>();for(int i=0;i<4;i++){int j=i;jobs.add(exec.submit(()->{var rnd=new Random(429+j);
    double[] special={0.0,-0.0,Double.POSITIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NaN,Double.MIN_VALUE,Double.MAX_VALUE};
    for(int n=0;n<50000;n++){double x=n<special.length?special[n]:rnd.nextDouble()*2000-1000,y=rnd.nextGaussian(),z=rnd.nextDouble();long seed=rnd.nextLong();
     same(e.evaluate(new SeedContext(seed),x,y,z),ExpressionScratch.sample3(e,seed,x,y,z));
     same(e.evaluate(new SeedContext(seed),x,0.0,z),ExpressionScratch.sample2(e,seed,x,z));
     same(normal.evaluate(x),ExpressionScratch.normalize(normal,x));
     same(outer.evaluate(new SeedContext(seed),x,y,z),ExpressionScratch.sample3(outer,seed,x,y,z));
    }
   }));}for(var f:jobs)f.get();
  }
  try{ExpressionScratch.sample3((c,a)->{throw new IllegalStateException("unit");},0,1,2,3);throw new AssertionError("missing exception");}catch(IllegalStateException expected){}
  same(e.evaluate(new SeedContext(1),1,2,3),ExpressionScratch.sample3(e,1,1,2,3));
  System.out.println("P121_EXPR_SCRATCH_CONTRACTS exact=800001 nested=true concurrent=4 exception=true");
 }
}
