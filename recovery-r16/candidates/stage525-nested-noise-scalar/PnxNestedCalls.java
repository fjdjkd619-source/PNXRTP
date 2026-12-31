package com.dfsek.paralithic.eval;
import com.dfsek.paralithic.functions.dynamic.Context;
import com.dfsek.paralithic.functions.dynamic.DynamicFunction;
import java.util.concurrent.atomic.AtomicLong;

/** Exact scalar call entry points, introduced only on the four SHA-pinned
 * native sampler classes. Unknown functions, subclasses and wrong arities
 * call their original varargs implementation with a new array. */
public final class PnxNestedCalls {
 public interface Noise2 { double pnxNoise2(Context c,double a,double b); }
 public interface Noise3 { double pnxNoise3(Context c,double a,double b,double d); }
 public interface Noise4 { double pnxNoise4(Context c,double a,double b,double d,double e); }
 private static final String BASE="com.dfsek.terra.addons.noise.paralithic.noise.";
 private static final boolean SHADOW=Boolean.getBoolean("pnxterra.fixture.nestedNoiseShadow");
 private static final AtomicLong MATCHED=new AtomicLong();
 private static volatile boolean witnessed,shadowDone;
 private static final ClassValue<Integer> EXACT=new ClassValue<>(){
  @Override protected Integer computeValue(Class<?> c){
   return switch(c.getName()){
    case BASE+"NoiseFunction2" -> Noise2.class.isAssignableFrom(c)?2:0;
    case BASE+"NoiseFunction3",BASE+"SaltedNoiseFunction2" -> Noise3.class.isAssignableFrom(c)?3:0;
    case BASE+"SaltedNoiseFunction3" -> Noise4.class.isAssignableFrom(c)?4:0;
    default -> 0;
   };
  }
 };
 private static boolean admitted(DynamicFunction f,int arity){return f!=null&&EXACT.get(f.getClass())==arity;}
 private static void hit(){if(!witnessed){witnessed=true;System.out.println("P121_NESTED_NOISE_SCALAR n=1");}}
 private static void check(double value,double old){
  if(Double.doubleToRawLongBits(value)!=Double.doubleToRawLongBits(old))throw new AssertionError("nested scalar noise raw bits differ");
  long n=MATCHED.incrementAndGet();if(n<=8||(n&4095L)==0)System.out.printf("P121_NESTED_NOISE_SHADOW n=%d%n",n);if(n>=32768)shadowDone=true;
 }
 public static double eval2(DynamicFunction f,Context c,double a,double b){
  if(!admitted(f,2))return f.eval(c,new double[]{a,b});
  double v=((Noise2)f).pnxNoise2(c,a,b);hit();
  if(SHADOW&&!shadowDone)check(v,f.eval(c,new double[]{a,b}));return v;
 }
 public static double eval3(DynamicFunction f,Context c,double a,double b,double d){
  if(!admitted(f,3))return f.eval(c,new double[]{a,b,d});
  double v=((Noise3)f).pnxNoise3(c,a,b,d);hit();
  if(SHADOW&&!shadowDone)check(v,f.eval(c,new double[]{a,b,d}));return v;
 }
 public static double eval4(DynamicFunction f,Context c,double a,double b,double d,double e){
  if(!admitted(f,4))return f.eval(c,new double[]{a,b,d,e});
  double v=((Noise4)f).pnxNoise4(c,a,b,d,e);hit();
  if(SHADOW&&!shadowDone)check(v,f.eval(c,new double[]{a,b,d,e}));return v;
 }
}
