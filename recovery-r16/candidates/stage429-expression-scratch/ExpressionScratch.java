package com.dfsek.terra.addons.noise.samplers.noise;
import com.dfsek.paralithic.Expression;
import com.dfsek.terra.addons.noise.paralithic.noise.SeedContext;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import org.objectweb.asm.ClassReader;
/** Only exact actual runtime class bytes with no outer argument escape may
 * enter reentrant scratch; immutable seed context still allocated normally. */
public final class ExpressionScratch {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.expressionScratch");
 static final boolean SHADOW=Boolean.getBoolean("pnxterra.fixture.expressionScratchShadow");
 private static final Map<Class<?>,Boolean> admitted=Collections.synchronizedMap(new WeakHashMap<>());
 private static final AtomicLong PROVED=new AtomicLong(),REFUSED=new AtomicLong(),MATCHED=new AtomicLong();
 private static final ThreadLocal<Frames> LOCAL=ThreadLocal.withInitial(Frames::new);
 static final int MAX_DEPTH=16;
 private static final class Frames {int depth;long calls;final double[][] three=new double[MAX_DEPTH][],one=new double[MAX_DEPTH][];}
 public static void register(Class<?> c,byte[] actualBytes){
  if(!ENABLED)return;
  boolean allowed=false;
  try{
   String name=new ClassReader(actualBytes).getClassName();
   allowed=name.startsWith("com/dfsek/paralithic/ExpressionIMPL_")&&name.replace('/','.').equals(c.getName())&&ExpressionArgumentProof.inspect(actualBytes).safe();
  }catch(RuntimeException malformed){allowed=false;}
  long n;
  synchronized(admitted){
   if(allowed&&admitted.size()<2048){admitted.put(c,Boolean.TRUE);n=PROVED.incrementAndGet();}
   else{allowed=false;n=REFUSED.incrementAndGet();}
  }
  if(n<=8||(n&63)==0)System.out.printf("P121_EXPR_SCRATCH_CLASS admitted=%d refused=%d%n",PROVED.get(),REFUSED.get());
 }
 public static boolean eligible(Expression expression){return ENABLED&&expression!=null&&Boolean.TRUE.equals(admitted.get(expression.getClass()));}
 private static void shadow(Frames f, double result, java.util.function.DoubleSupplier old){
  if(!SHADOW||MATCHED.get()>=32768||f.calls>131072)return;
  double ref=old.getAsDouble();
  if(Double.doubleToRawLongBits(result)!=Double.doubleToRawLongBits(ref))throw new AssertionError("exact expression outer scratch raw bits differ");
  long n=MATCHED.incrementAndGet();if(n<=8||(n&4095)==0)System.out.printf("P121_EXPR_SCRATCH_SHADOW n=%d%n",n);
 }
 public static double sample2(Expression e,long seed,double x,double z){return sample3(e,seed,x,0.0,z);}
 public static double sample3(Expression e,long seed,double x,double y,double z){
  Frames f=LOCAL.get();int d=f.depth;
  if(d>=MAX_DEPTH)return e.evaluate(new SeedContext(seed),new double[]{x,y,z});
  f.depth=d+1;f.calls++;double value;
  try{
   double[] a=f.three[d];if(a==null)a=f.three[d]=new double[3];
   a[0]=x;a[1]=y;a[2]=z;value=e.evaluate(new SeedContext(seed),a);
  }finally{f.depth=d;}
  if(SHADOW)shadow(f,value,()->e.evaluate(new SeedContext(seed),new double[]{x,y,z}));
  return value;
 }
 public static double normalize(Expression e,double x){
  Frames f=LOCAL.get();int d=f.depth;
  if(d>=MAX_DEPTH)return e.evaluate(new double[]{x});
  f.depth=d+1;f.calls++;double value;
  try{double[] a=f.one[d];if(a==null)a=f.one[d]=new double[1];a[0]=x;value=e.evaluate(a);}
  finally{f.depth=d;}
  if(SHADOW)shadow(f,value,()->e.evaluate(new double[]{x}));
  return value;
 }
}
