package com.dfsek.terra.addons.noise.samplers.noise;
import com.dfsek.paralithic.Expression;
import com.dfsek.paralithic.eval.PnxScalar3;
import com.dfsek.terra.addons.noise.paralithic.noise.SeedContext;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import org.objectweb.asm.ClassReader;
/** Only exact actual runtime class bytes with no outer argument escape may
 * enter reentrant scratch; proven context-unread classes use one immutable sentinel. */
public final class ExpressionScratch {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.expressionScratch");
 static final boolean SCALAR=Boolean.getBoolean("pnxterra.fixture.expressionScalar");
 private static final boolean DIRECT_AUDIT=Boolean.getBoolean("pnxterra.fixture.directExpressionRepeatAudit");
 private static final ClassValue<Boolean> Y_UNUSED=new ClassValue<>(){
  @Override protected Boolean computeValue(Class<?> c){
   try{var f=c.getDeclaredField("pnxMemoYUnused_557");int m=f.getModifiers();
    return c.getName().startsWith("com.dfsek.paralithic.ExpressionIMPL_")&&f.getType()==boolean.class&&f.isSynthetic()&&java.lang.reflect.Modifier.isPublic(m)&&java.lang.reflect.Modifier.isStatic(m)&&java.lang.reflect.Modifier.isFinal(m)&&f.getBoolean(null);}
   catch(ReflectiveOperationException|RuntimeException unavailable){return false;}
  }
 };
 private static final class DirectObservation{
  static final int N=8192;
  final Object[] owners=new Object[N];
  final long[] seeds=new long[N],xs=new long[N],ys=new long[N],zs=new long[N],actualYs=new long[N],values=new long[N];
  long epoch=-1,version=-1,seen,free,full,freeHits,fullHits,changedY,mismatch,freeMismatch,scopes;
 }
 private static final ThreadLocal<DirectObservation> DIRECT=new ThreadLocal<>();
 private static long mix(long x){x=(x^(x>>>33))*0xff51afd7ed558ccdl;x=(x^(x>>>33))*0xc4ceb9fe1a85ec53l;return x^(x>>>33);}
 private static void observeDirect(Expression e,long seed,double x,double y,double z,double result,long before){
  var scope=com.dfsek.paralithic.eval.PnxNoiseMemoScope.current();
  if(scope==null||before!=com.dfsek.paralithic.eval.PnxNoiseMemoScope.version()||com.dfsek.paralithic.eval.PnxNoiseMemoScope.mutating())return;
  long xb=Double.doubleToRawLongBits(x),yb=Double.doubleToRawLongBits(y),zb=Double.doubleToRawLongBits(z);
  boolean free=Y_UNUSED.get(e.getClass());long keyY=free?0:yb;
  long h=mix(System.identityHashCode(e)^mix(seed)^Long.rotateLeft(mix(xb),13)^Long.rotateLeft(mix(keyY),29)^Long.rotateLeft(mix(zb),43));
  if((h&31L)!=0)return;
  var a=DIRECT.get();if(a==null){a=new DirectObservation();DIRECT.set(a);}
  if(a.epoch!=scope.epoch||a.version!=before){Arrays.fill(a.owners,null);a.epoch=scope.epoch;a.version=before;a.scopes++;}
  int at=(int)(h>>>5)&(DirectObservation.N-1);long v=Double.doubleToRawLongBits(result);
  if(free)a.free++;else a.full++;
  if(a.owners[at]==e&&a.seeds[at]==seed&&a.xs[at]==xb&&a.ys[at]==keyY&&a.zs[at]==zb){
   if(free){a.freeHits++;if(a.actualYs[at]!=yb)a.changedY++;}else a.fullHits++;
   if(a.values[at]!=v){a.mismatch++;if(free)a.freeMismatch++;}
  }
  a.owners[at]=e;a.seeds[at]=seed;a.xs[at]=xb;a.ys[at]=keyY;a.zs[at]=zb;a.actualYs[at]=yb;a.values[at]=v;
  long seen=++a.seen;if(seen<=8||(seen&65535L)==0)
   System.out.printf("P121_DIRECT_EXPR_REPEAT thread=%s sample=%d scopes=%d yFree=%d yFreeHits=%d changedY=%d full=%d fullHits=%d mismatch=%d yFreeMismatch=%d%n",Thread.currentThread().getName(),seen,a.scopes,a.free,a.freeHits,a.changedY,a.full,a.fullHits,a.mismatch,a.freeMismatch);
 }
 private static final java.util.concurrent.atomic.AtomicBoolean SCALAR_USED=new java.util.concurrent.atomic.AtomicBoolean();
 static final boolean SEED_FREE=Boolean.getBoolean("pnxterra.fixture.seedContextUnused");
 private static final SeedContext UNUSED_CONTEXT=new SeedContext(0L);
 private static final AtomicLong SEED_HITS=new AtomicLong(), SEED_SHADOW=new AtomicLong();
 private static final ClassValue<Boolean> UNUSED=new ClassValue<>(){
  @Override protected Boolean computeValue(Class<?> c){
   try{
    var f=c.getDeclaredField("pnxterraSeedContextUnused_520");int m=f.getModifiers();
    return c.getName().startsWith("com.dfsek.paralithic.ExpressionIMPL_")&&f.getType()==boolean.class&&f.isSynthetic()&&java.lang.reflect.Modifier.isPublic(m)&&java.lang.reflect.Modifier.isStatic(m)&&java.lang.reflect.Modifier.isFinal(m)&&f.getBoolean(null);
   }catch(ReflectiveOperationException|RuntimeException failure){return false;}
  }
 };
 static boolean seedContextUnused(Expression e){return SEED_FREE&&UNUSED.get(e.getClass());}
 private static SeedContext seedContext(Expression e,long seed){
  if(!seedContextUnused(e))return new SeedContext(seed);
  long n=SEED_HITS.incrementAndGet();if(n<=8||(n&1048575L)==0)System.out.printf("P121_SEED_UNUSED_HIT n=%d%n",n);
  return UNUSED_CONTEXT;
 }
 private static void seedShadow(Expression e,SeedContext c,long seed,double x,double y,double z,double value){
  if(c!=UNUSED_CONTEXT||!Boolean.getBoolean("pnxterra.fixture.seedContextUnusedShadow")||SEED_SHADOW.get()>=32768)return;
  double ref=e.evaluate(new SeedContext(seed),new double[]{x,y,z});
  if(Double.doubleToRawLongBits(value)!=Double.doubleToRawLongBits(ref))throw new AssertionError("seed-free exact raw bits differ");
  long n=SEED_SHADOW.incrementAndGet();if(n<=8||(n&4095L)==0)System.out.printf("P121_SEED_UNUSED_SHADOW n=%d%n",n);
 }
 private static final AtomicLong SCALAR_MATCHED=new AtomicLong();
 static final boolean SHADOW=Boolean.getBoolean("pnxterra.fixture.expressionScratchShadow");
 private static final AtomicLong PROVED=new AtomicLong(),REFUSED=new AtomicLong(),MATCHED=new AtomicLong();
 private static final ThreadLocal<Frames> LOCAL=ThreadLocal.withInitial(Frames::new);
 static final int MAX_DEPTH=16;
 private static final class Frames {int depth;long calls;final double[][] three=new double[MAX_DEPTH][],one=new double[MAX_DEPTH][];}
 public static boolean eligible(Expression expression){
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
  if(!DIRECT_AUDIT)return sample3Original(e,seed,x,y,z);
  long before=com.dfsek.paralithic.eval.PnxNoiseMemoScope.version();
  boolean stable=!com.dfsek.paralithic.eval.PnxNoiseMemoScope.mutating();
  double result=sample3Original(e,seed,x,y,z);
  if(stable)observeDirect(e,seed,x,y,z,result,before);
  return result;
 }
 private static double sample3Original(Expression e,long seed,double x,double y,double z){
  if(SCALAR&&e instanceof PnxScalar3 specialized){
   if(!SCALAR_USED.get()&&SCALAR_USED.compareAndSet(false,true))System.out.println("P121_EXPR_SCALAR_ACTUAL_USED");
   SeedContext c=seedContext(e,seed);
   double value=specialized.pnxEvaluateThree(c,x,y,z);
   seedShadow(e,c,seed,x,y,z,value);
   if(SHADOW&&SCALAR_MATCHED.get()<32768){
    double reference=e.evaluate(new SeedContext(seed),new double[]{x,y,z});
    if(Double.doubleToRawLongBits(value)!=Double.doubleToRawLongBits(reference))throw new AssertionError("scalar expression raw bits differ");
    long n=SCALAR_MATCHED.incrementAndGet();if(n<=8||(n&4095)==0)System.out.printf("P121_EXPR_SCALAR_SHADOW n=%d%n",n);
   }
   return value;
  }
  Frames f=LOCAL.get();int d=f.depth;
  if(d>=MAX_DEPTH)return e.evaluate(new SeedContext(seed),new double[]{x,y,z});
  f.depth=d+1;f.calls++;double value;SeedContext c;
  try{
   c=seedContext(e,seed);
   double[] a=f.three[d];if(a==null)a=f.three[d]=new double[3];
   a[0]=x;a[1]=y;a[2]=z;value=e.evaluate(c,a);
  }finally{f.depth=d;}
  seedShadow(e,c,seed,x,y,z,value);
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
