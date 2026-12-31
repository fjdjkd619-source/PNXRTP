package com.dfsek.terra.addons.noise.samplers.noise;
import com.dfsek.paralithic.Expression;
import com.dfsek.paralithic.eval.PnxScalar3;
import com.dfsek.terra.addons.noise.paralithic.noise.SeedContext;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import org.objectweb.asm.ClassReader;
/** Only exact actual runtime class bytes with no outer argument escape may
 * enter reentrant scratch; immutable seed context still allocated normally. */
public final class ExpressionScratch {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.expressionScratch");
 static final boolean SCALAR=Boolean.getBoolean("pnxterra.fixture.expressionScalar");
 private static final java.util.concurrent.atomic.AtomicBoolean SCALAR_USED=new java.util.concurrent.atomic.AtomicBoolean();
 private static final AtomicLong SCALAR_MATCHED=new AtomicLong();
 static final boolean SHADOW=Boolean.getBoolean("pnxterra.fixture.expressionScratchShadow");
 private static final AtomicLong PROVED=new AtomicLong(),REFUSED=new AtomicLong(),MATCHED=new AtomicLong();
 private static final ThreadLocal<Frames> LOCAL=ThreadLocal.withInitial(Frames::new);
 static final int MAX_DEPTH=16;
 private static final class Frames {int depth;long calls;final double[][] three=new double[MAX_DEPTH][],one=new double[MAX_DEPTH][];}
 private static final boolean AUDIT=Boolean.getBoolean("pnxterra.fixture.generatedContextAudit");
 private static final Set<String> FIELD_CLASSES=java.util.concurrent.ConcurrentHashMap.newKeySet();
 private static final AtomicLong FIELD_EXAMPLES=new AtomicLong();
 private static void auditFields(Expression e){
  if(!AUDIT)return;
  var fields=new ArrayList<String>();for(var f:e.getClass().getDeclaredFields()){
   if(java.lang.reflect.Modifier.isStatic(f.getModifiers())||f.getType().isPrimitive())continue;
   try{if(!f.trySetAccessible())continue;Object value=f.get(e);if(value==null)continue;
    String k=f.getType().getName()+"="+value.getClass().getName();
    if(FIELD_CLASSES.size()<128&&FIELD_CLASSES.add(k))System.out.println("P121_CONTEXT_FIELD_TYPE "+k);
    fields.add(f.getName()+":"+k);
   }catch(ReflectiveOperationException|RuntimeException failure){System.out.println("P121_CONTEXT_FIELD_REFUSED "+f.getType().getName());}
  }
  if(!fields.isEmpty()&&FIELD_EXAMPLES.incrementAndGet()<=24)System.out.println("P121_CONTEXT_FIELD_EXAMPLE "+e.getClass().getName()+" "+String.join(";",fields));
 }
 public static boolean eligible(Expression expression){
  if(!ENABLED||expression==null)return false;
  auditFields(expression);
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
  if(SCALAR&&e instanceof PnxScalar3 specialized){
   if(!SCALAR_USED.get()&&SCALAR_USED.compareAndSet(false,true))System.out.println("P121_EXPR_SCALAR_ACTUAL_USED");
   double value=specialized.pnxEvaluateThree(new SeedContext(seed),x,y,z);
   if(SHADOW&&SCALAR_MATCHED.get()<32768){
    double reference=e.evaluate(new SeedContext(seed),new double[]{x,y,z});
    if(Double.doubleToRawLongBits(value)!=Double.doubleToRawLongBits(reference))throw new AssertionError("scalar expression raw bits differ");
    long n=SCALAR_MATCHED.incrementAndGet();if(n<=8||(n&4095)==0)System.out.printf("P121_EXPR_SCALAR_SHADOW n=%d%n",n);
   }
   return value;
  }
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
