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
 private static final AtomicLong PROVED=new AtomicLong(),REFUSED=new AtomicLong(),MATCHED=new AtomicLong();
 private static final ThreadLocal<Frames> LOCAL=ThreadLocal.withInitial(Frames::new);
 static final int MAX_DEPTH=16;
 private static final class Frames {int depth;long calls;final double[][] three=new double[MAX_DEPTH][],one=new double[MAX_DEPTH][];}
 private static final java.util.concurrent.atomic.AtomicBoolean ORIGIN=new java.util.concurrent.atomic.AtomicBoolean();
 private static void origin(Class<?> c){
  try{
   var src=c.getProtectionDomain().getCodeSource();
   String path="/"+c.getName().replace('.','/')+".class";
   String hash="no-resource";try(var in=c.getResourceAsStream(path)){if(in!=null)hash=java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(in.readAllBytes()));}
   System.out.printf("P121_EXPR_ORIGIN class=%s loader=%s source=%s resourceSha=%s%n",c.getName(),c.getClassLoader(),src==null?"null":src.getLocation(),hash);
  }catch(Exception failure){System.out.printf("P121_EXPR_ORIGIN_ERROR class=%s reason=%s%n",c.getName(),failure.getClass().getName());}
 }
 public static boolean eligible(Expression expression){
  if(ENABLED&&expression!=null&&ORIGIN.compareAndSet(false,true)){
   origin(ExpressionScratch.class);origin(expression.getClass());
   for(String n:new String[]{"com.dfsek.paralithic.eval.ExpressionBuilder","com.dfsek.paralithic.eval.parser.Parser","com.dfsek.paralithic.eval.PnxArgumentMarker","com.dfsek.terra.addons.noise.samplers.noise.ExpressionFunction","com.dfsek.terra.addons.noise.normalizer.ExpressionNormalizer"}){
    for(ClassLoader loader:new ClassLoader[]{ExpressionScratch.class.getClassLoader(),expression.getClass().getClassLoader()})try{origin(Class.forName(n,false,loader));}catch(Throwable failure){System.out.printf("P121_EXPR_ORIGIN_LOOKUP class=%s reason=%s%n",n,failure.getClass().getName());}
   }
  }
  if(!ENABLED||expression==null)return false;
  boolean yes=false;
  try{
   Class<?> c=expression.getClass();
   var f=c.getDeclaredField("pnxterraOuterArgsVerified_429");
   int m=f.getModifiers();
   yes=c.getName().startsWith("com.dfsek.paralithic.ExpressionIMPL_")&&f.getType()==boolean.class&&f.isSynthetic()&&java.lang.reflect.Modifier.isPublic(m)&&java.lang.reflect.Modifier.isStatic(m)&&java.lang.reflect.Modifier.isFinal(m)&&f.getBoolean(null);
  }catch(ReflectiveOperationException|RuntimeException failure){yes=false;}
  long n=(yes?PROVED:REFUSED).incrementAndGet();
  if(n<=8||(n&63)==0)System.out.printf("P121_EXPR_SCRATCH_CLASS admitted=%d refused=%d%n",PROVED.get(),REFUSED.get());
  return yes;
 }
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
