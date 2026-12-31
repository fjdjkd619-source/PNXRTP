package com.dfsek.terra.addons.noise.samplers.noise;
import com.dfsek.paralithic.*;
import com.dfsek.paralithic.eval.PnxNestedCalls;
import com.dfsek.paralithic.eval.parser.*;
import com.dfsek.paralithic.functions.dynamic.*;
import com.dfsek.paralithic.node.Statefulness;
import com.dfsek.terra.addons.noise.paralithic.noise.*;
import com.dfsek.terra.api.noise.NoiseSampler;
import java.lang.reflect.Proxy;
import java.util.*;
public final class NestedNoiseScalarContracts {
 static Scope scope(){Scope s=new Scope();for(String n:new String[]{"x","y","z"})s.addInvocationVariable(n);return s;}
 static void same(double a,double b){if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("raw bits");}
 static NoiseSampler deterministic(){return (NoiseSampler)Proxy.newProxyInstance(NoiseSampler.class.getClassLoader(),new Class[]{NoiseSampler.class},(proxy,m,args)->{
  if(!m.getName().equals("noise"))throw new AssertionError(m);
  long seed=((Number)args[0]).longValue();double v=(double)(seed&65535);
  for(int i=1;i<args.length;i++)v=v*.125+((Number)args[i]).doubleValue();return v;
 });}
 public static void main(String[] argv)throws Exception{
  var sampler=deterministic();
  var two=new NoiseFunction2(sampler);var three=new NoiseFunction3(sampler);var salted2=new SaltedNoiseFunction2(sampler);var salted3=new SaltedNoiseFunction3(sampler);
  if(!PnxNestedCalls.Noise2.class.isInstance(two)||!PnxNestedCalls.Noise3.class.isInstance(three)||!PnxNestedCalls.Noise3.class.isInstance(salted2)||!PnxNestedCalls.Noise4.class.isInstance(salted3))throw new AssertionError("exact injected scalar methods missing");
  Parser p=new Parser();p.registerFunction("two",two);p.registerFunction("three",three);p.registerFunction("salt",salted3);
  Expression nested=p.parse("salt(two(x,z),y,three(x,y,z),x+z)",scope());
  double[][] saved=new double[1][];
  p.registerFunction("escape",new DynamicFunction(){
   public double eval(double... a){throw new AssertionError("no context");}
   public double eval(Context c,double... a){if(saved[0]==a)throw new AssertionError("unknown function array reused");saved[0]=a;return a[0]+a[1];}
   public int getArgNumber(){return 2;}
   public Statefulness statefulness(){return Statefulness.CONTEXTUAL;}
  });
  Expression unknown=p.parse("escape(x,z)+two(x,z)",scope());
  var subclass=new NoiseFunction2(sampler){@Override public double eval(Context c,double... a){return -987.0;}};
  same(PnxNestedCalls.eval2(subclass,new SeedContext(1),1,2),-987.0);
  Random rand=new Random(525);
  double[] special={0.0,-0.0,Double.MIN_VALUE,Double.MAX_VALUE,Double.POSITIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NaN};
  for(int i=0;i<80000;i++){
   var c=new SeedContext(rand.nextLong());double x=i<special.length?special[i]:rand.nextGaussian(),y=rand.nextGaussian(),z=rand.nextGaussian(),salt=rand.nextDouble()*1e9;
   same(PnxNestedCalls.eval2(two,c,x,z),two.eval(c,x,z));
   same(PnxNestedCalls.eval3(three,c,x,y,z),three.eval(c,x,y,z));
   same(PnxNestedCalls.eval3(salted2,c,x,z,salt),salted2.eval(c,x,z,salt));
   same(PnxNestedCalls.eval4(salted3,c,x,y,z,salt),salted3.eval(c,x,y,z,salt));
   same(nested.evaluate(c,x,y,z),salted3.eval(c,two.eval(c,x,z),y,three.eval(c,x,y,z),x+z));
   same(unknown.evaluate(c,x,y,z),x+z+two.eval(c,x,z));
  }
  System.out.println("P121_NESTED_NOISE_CONTRACTS PASS 480001 raw comparisons including unknown retaining array and overriding subclass");
 }
}
