package com.dfsek.terra.addons.noise.paralithic.noise;
import com.dfsek.paralithic.Expression;
import com.dfsek.paralithic.eval.PnxNoiseMemoScope;
import com.dfsek.paralithic.functions.dynamic.DynamicFunction;
import com.dfsek.terra.api.noise.NoiseSampler;
import java.lang.reflect.*;
import java.security.MessageDigest;
import java.util.*;
/** Bounded exact 2D memo only in verified P121 immutable generation scope.
 * Unknown graph, unknown bytecode, unsupported field and no-scope calls always
 * execute the original native sampler. No approximate coordinates or result. */
public final class NoiseMemoCache {
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.exactNoiseMemo");
 private static final boolean SHADOW=Boolean.getBoolean("pnxterra.fixture.exactNoiseMemoShadow");
 private static final String NATIVE="com.dfsek.terra.addons.noise.paralithic.noise.";
 private static final String USER="com.dfsek.terra.addons.noise.paralithic.defined.UserDefinedFunction";
 private static final String MARKER="pnxMemoPureFields_541";
 private static final boolean DIRECT_MEMO=Boolean.getBoolean("pnxterra.fixture.directExpressionMemo");
 private static final ClassValue<Boolean> Y_UNUSED=new ClassValue<>(){
  @Override protected Boolean computeValue(Class<?> c){
   try{var f=c.getDeclaredField("pnxMemoYUnused_557");int m=f.getModifiers();
    return c.getName().startsWith("com.dfsek.paralithic.ExpressionIMPL_")&&f.getType()==boolean.class&&f.isSynthetic()&&Modifier.isPublic(m)&&Modifier.isStatic(m)&&Modifier.isFinal(m)&&f.getBoolean(null);}
   catch(ReflectiveOperationException|RuntimeException unavailable){return false;}
  }
 };
 private static final boolean NATIVE_MATH=Boolean.getBoolean("pnxterra.fixture.exactNoiseMemoNativeMath");
 private static final boolean EXTRA=Boolean.getBoolean("pnxterra.fixture.exactNoiseMemoExtraGraph");
 private static final String SPLINE="com.dfsek.terra.addons.noise.math.CubicSpline";
 private static final Set<String> EXTENDED=Set.of(SPLINE,"com.dfsek.terra.addons.noise.normalizer.CubicSplineNoiseSampler",
   "com.dfsek.terra.addons.noise.samplers.noise.DistanceSampler","com.dfsek.terra.addons.noise.samplers.noise.fractal.RidgedFractalSampler");
 private static final java.util.concurrent.atomic.AtomicLong EXTRA_ADMISSIONS=new java.util.concurrent.atomic.AtomicLong();
 private static boolean spline(Object x){return EXTRA&&x!=null&&x.getClass().getName().equals(SPLINE)&&PINNED.get(x.getClass());}
 private static final Set<String> MATH_PINS=Set.of("133c446275cc97a173b58db3c1ee0bc1096e9cda37a6c1b5c1a2a18d4ce070d6","dec7149993dc639792518451ba10446885f99b9aa93524504f032a662227696e");
 private static final java.util.concurrent.atomic.AtomicLong MATH_GRAPH_ADMISSIONS=new java.util.concurrent.atomic.AtomicLong();
 private static final ClassValue<Boolean> GENERATED_MATH_PIN=new ClassValue<>(){
  @Override protected Boolean computeValue(Class<?> generated){
   try{
    var c=Class.forName("com.dfsek.paralithic.functions.natives.NativeMath",false,generated.getClassLoader());
    try(var in=c.getResourceAsStream("NativeMath.class")){
     return in!=null&&MATH_PINS.contains(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(in.readAllBytes())));
    }
   }catch(Exception unavailable){return false;}
  }
 };
 private static final ClassValue<Boolean> PINNED=new ClassValue<>(){
  @Override protected Boolean computeValue(Class<?> c){
   String want=NoiseMemoPins.EXACT.get(c.getName());if(want==null)return false;
   try(var in=c.getResourceAsStream(c.getName().substring(c.getName().lastIndexOf('.')+1)+".class")){
    return in!=null&&HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(in.readAllBytes())).equals(want);
   }catch(Exception unavailable){return false;}
  }
 };
 private static boolean knownDynamic(Object x){
  return x instanceof DynamicFunction&&(x.getClass().getName().equals(USER)||
   Set.of(NATIVE+"NoiseFunction2",NATIVE+"NoiseFunction3",NATIVE+"SaltedNoiseFunction2",NATIVE+"SaltedNoiseFunction3").contains(x.getClass().getName()));
 }
 private static boolean primitiveArray(Class<?> c){while(c.isArray())c=c.getComponentType();return c.isPrimitive();}

 private static final boolean FIELD_PLAN=Boolean.getBoolean("pnxterra.fixture.memoFieldPlan");
 private static final java.util.concurrent.atomic.AtomicLong PLAN_CHECKS=new java.util.concurrent.atomic.AtomicLong();
 private static final java.util.concurrent.atomic.AtomicLong PLAN_SHADOWS=new java.util.concurrent.atomic.AtomicLong();
 private record FieldPlan(boolean expr,boolean math,boolean extra,Field[] fields){}
 private static boolean knownDynamicClass(Class<?> c){
  if(!DynamicFunction.class.isAssignableFrom(c))return false;
  String n=c.getName();
  return n.equals(USER)||n.equals(NATIVE+"NoiseFunction2")||n.equals(NATIVE+"NoiseFunction3")||
    n.equals(NATIVE+"SaltedNoiseFunction2")||n.equals(NATIVE+"SaltedNoiseFunction3");
 }
 /** ClassValue retains metadata only. Never retain a receiver, mutable field value,
  * positive object graph decision, seed, or sample beyond the original scope. */
 private static final ClassValue<Optional<FieldPlan>> FIELD_PLANS=new ClassValue<>(){
  @Override protected Optional<FieldPlan> computeValue(Class<?> c){
   try{
    boolean expr=Expression.class.isAssignableFrom(c),math=false,extra=false;
    var fields=new ArrayList<Field>();
    if(expr){
     if(!c.getName().startsWith("com.dfsek.paralithic.ExpressionIMPL_")||c.getSuperclass()!=Object.class)return Optional.empty();
     Field proof=c.getDeclaredField(MARKER);int m=proof.getModifiers();
     if(!proof.isSynthetic()||!Modifier.isPublic(m)||!Modifier.isStatic(m)||!Modifier.isFinal(m)||proof.getType()!=String.class)return Optional.empty();
     String names=(String)proof.get(null);
     if(names==null||names.length()>8192)return Optional.empty();
     if(names.startsWith("@MATH@")){
      if(!NATIVE_MATH||!GENERATED_MATH_PIN.get(c))return Optional.empty();
      math=true;names=names.substring(6);
     }
     if(!names.isEmpty())for(String n:names.split(";",-1)){
      Field f=c.getDeclaredField(n);if(f.getType()!=DynamicFunction.class||!f.trySetAccessible())return Optional.empty();
      fields.add(f);
     }
    }else{
     if(!(NoiseSampler.class.isAssignableFrom(c)||knownDynamicClass(c)||(EXTRA&&c.getName().equals(SPLINE)&&PINNED.get(c))))return Optional.empty();
     for(Class<?> type=c;type!=Object.class;type=type.getSuperclass()){
      if(type==null||!PINNED.get(type))return Optional.empty();
      if(EXTENDED.contains(type.getName())){if(!EXTRA)return Optional.empty();extra=true;}
      for(Field f:type.getDeclaredFields()){
       if(Modifier.isStatic(f.getModifiers())||f.getType().isPrimitive())continue;
       if(!f.trySetAccessible())return Optional.empty();fields.add(f);
      }
     }
    }
    return Optional.of(new FieldPlan(expr,math,extra,fields.toArray(Field[]::new)));
   }catch(ReflectiveOperationException|RuntimeException unavailable){return Optional.empty();}
  }
 };
 private static boolean graphPlanned(Object x,IdentityHashMap<Object,Boolean> visiting,IdentityHashMap<Object,Boolean> done,int depth,boolean[] math)throws ReflectiveOperationException{
  if(x==null)return true;
  if(depth>48||visiting.size()+done.size()>512||visiting.containsKey(x))return false;
  if(done.containsKey(x))return done.get(x);
  visiting.put(x,Boolean.TRUE);boolean good=true;Class<?> c=x.getClass();
  var opt=FIELD_PLANS.get(c);
  if(opt.isEmpty())return false;
  FieldPlan p=opt.get();
  if(p.math)math[0]=true;if(p.extra)math[1]=true;
  for(Field f:p.fields){
   Object v=f.get(x);
   if(p.expr){
    if(v==null||!knownDynamicClass(v.getClass())||!graphPlanned(v,visiting,done,depth+1,math)){good=false;break;}
   }else{
    if(v==null||v instanceof String||v instanceof Enum<?>||primitiveArray(v.getClass()))continue;
    if(!(v instanceof NoiseSampler||v instanceof Expression||knownDynamicClass(v.getClass())||spline(v))||!graphPlanned(v,visiting,done,depth+1,math)){good=false;break;}
   }
  }
  visiting.remove(x);done.put(x,good);return good;
 }
 private static boolean graph(Object root){
  try{
   boolean[] math={false,false};
   boolean good=FIELD_PLAN?graphPlanned(root,new IdentityHashMap<>(),new IdentityHashMap<>(),0,math):graph(root,new IdentityHashMap<>(),new IdentityHashMap<>(),0,math);
   if(FIELD_PLAN){
    long n=PLAN_CHECKS.incrementAndGet();
    if(n<=128||(n&255L)==0){
     boolean[] originalMath={false,false};boolean original=graph(root,new IdentityHashMap<>(),new IdentityHashMap<>(),0,originalMath);
     if(good!=original||(good&&!Arrays.equals(math,originalMath)))throw new AssertionError("exact memo graph plan mismatch "+root.getClass().getName());
     long shadow=PLAN_SHADOWS.incrementAndGet();
     if(shadow<=8||(shadow&127L)==0)System.out.printf("P121_MEMO_FIELD_PLAN_SHADOW n=%d checks=%d%n",shadow,n);
    }
   }
   if(good&&math[0]){long n=MATH_GRAPH_ADMISSIONS.incrementAndGet();if(n<=8||(n&127L)==0)
    System.out.printf("P121_MEMO_NATIVE_MATH_GRAPH n=%d root=%s%n",n,root.getClass().getName());}
   if(good&&math[1]){long n=EXTRA_ADMISSIONS.incrementAndGet();if(n<=8||(n&127L)==0)
       System.out.printf("P121_MEMO_EXTRA_GRAPH n=%d root=%s%n",n,root.getClass().getName());}
   return good;
  }catch(ReflectiveOperationException|RuntimeException unavailable){return false;}
 }
 private static boolean graph(Object x,IdentityHashMap<Object,Boolean> visiting,IdentityHashMap<Object,Boolean> done,int depth,boolean[] math)throws ReflectiveOperationException{
  if(x==null)return true;
  if(depth>48||visiting.size()+done.size()>512||visiting.containsKey(x))return false;
  if(done.containsKey(x))return done.get(x);
  visiting.put(x,Boolean.TRUE);boolean good=true;Class<?> c=x.getClass();
  if(x instanceof Expression){
   if(!c.getName().startsWith("com.dfsek.paralithic.ExpressionIMPL_")||c.getSuperclass()!=Object.class)return false;
   
   Field proof=c.getDeclaredField(MARKER);int m=proof.getModifiers();
   if(!proof.isSynthetic()||!Modifier.isPublic(m)||!Modifier.isStatic(m)||!Modifier.isFinal(m)||proof.getType()!=String.class)return false;
   String names=(String)proof.get(null);
   if(names==null||names.length()>8192)return false;
   if(names.startsWith("@MATH@")){
    if(!NATIVE_MATH||!GENERATED_MATH_PIN.get(c))return false;
    math[0]=true;names=names.substring(6);
   }
   if(!names.isEmpty())for(String n:names.split(";",-1)){
    Field f=c.getDeclaredField(n);if(f.getType()!=DynamicFunction.class||!f.trySetAccessible()||!knownDynamic(f.get(x))
     ||!graph(f.get(x),visiting,done,depth+1,math)){good=false;break;}
   }
  }else if(x instanceof NoiseSampler||knownDynamic(x)||spline(x)){
   for(Class<?> type=c;good&&type!=Object.class;type=type.getSuperclass()){
    if(type==null||!PINNED.get(type)){good=false;break;}
    if(EXTENDED.contains(type.getName())){if(!EXTRA){good=false;break;}math[1]=true;}
    for(Field f:type.getDeclaredFields()){
     if(Modifier.isStatic(f.getModifiers())||f.getType().isPrimitive())continue;
     if(!f.trySetAccessible()){good=false;break;}
     Object v=f.get(x);
     if(v==null||v instanceof String||v instanceof Enum<?>||primitiveArray(v.getClass()))continue;
     if(!(v instanceof NoiseSampler||v instanceof Expression||knownDynamic(v)||spline(v))||!graph(v,visiting,done,depth+1,math)){good=false;break;}
    }
   }
  }else good=false;
  visiting.remove(x);done.put(x,good);return good;
 }
 static long mix(long x){x=(x^(x>>>33))*0xff51afd7ed558ccdl;x=(x^(x>>>33))*0xc4ceb9fe1a85ec53l;return x^(x>>>33);}
 /** Extra exact direct evaluator result cache. The outer generated argument
  * proof forbids any y read or array escape; the entire dynamic graph must
  * pass the existing exact immutable scope proof. Raw seed/coordinates retain
  * their bit identities, no approximation or cross-scope retention. */
 public static double sampleDirectExpression(Expression e,long seed,double x,double y,double z){
  var s=PnxNoiseMemoScope.current();
  if(!DIRECT_MEMO||s==null||s.bypass>0||PnxNoiseMemoScope.mutating()||!Y_UNUSED.get(e.getClass()))
   return com.dfsek.terra.addons.noise.samplers.noise.ExpressionScratch.sample3Original(e,seed,x,y,z);
  long version=PnxNoiseMemoScope.version();if(s.version!=version)s.reset(version);
  long xb=Double.doubleToRawLongBits(x),yb=Double.doubleToRawLongBits(y),zb=Double.doubleToRawLongBits(z);
  int at=(int)mix(System.identityHashCode(e)^mix(seed)^Long.rotateLeft(mix(xb),17)^Long.rotateLeft(mix(zb),37))&(PnxNoiseMemoScope.DIRECT_SLOTS-1);
  s.directCalls++;
  if(s.directOwners[at]==e&&s.directSeeds[at]==seed&&s.directXs[at]==xb&&s.directZs[at]==zb){
   if(PnxNoiseMemoScope.mutating()||PnxNoiseMemoScope.version()!=version)
    return com.dfsek.terra.addons.noise.samplers.noise.ExpressionScratch.sample3Original(e,seed,x,y,z);
   double value=Double.longBitsToDouble(s.directValues[at]);long n=++s.directHits;
   if(s.directYs[at]!=yb)s.directChangedY++;
   if(SHADOW&&(s.directShadows<32768||(n&65535L)==0)){
    double reference;s.bypass++;try{reference=e.evaluate(new SeedContext(seed),new double[]{x,y,z});}finally{s.bypass--;}
    if(PnxNoiseMemoScope.version()!=version||PnxNoiseMemoScope.mutating())return reference;
    if(Double.doubleToRawLongBits(reference)!=s.directValues[at])throw new AssertionError("exact direct expression raw mismatch "+e.getClass().getName());
    long shadow=++s.directShadows;
    if(shadow<=8||(shadow&4095L)==0)System.out.printf("P121_DIRECT_EXPR_MEMO_SHADOW thread=%s n=%d%n",Thread.currentThread().getName(),shadow);
   }
   if(n<=8||(n&262143L)==0)System.out.printf("P121_DIRECT_EXPR_MEMO thread=%s calls=%d hits=%d changedY=%d admitted=%d rejected=%d shadows=%d%n",Thread.currentThread().getName(),s.directCalls,n,s.directChangedY,s.directAdmits,s.directRejects,s.directShadows);
   return value;
  }
  Boolean yes=s.directAdmitted.get(e);
  if(yes==null){
   if(s.directAdmitted.size()>=128)return com.dfsek.terra.addons.noise.samplers.noise.ExpressionScratch.sample3Original(e,seed,x,y,z);
   yes=graph(e);s.directAdmitted.put(e,yes);if(yes)s.directAdmits++;else s.directRejects++;
  }
  double result=com.dfsek.terra.addons.noise.samplers.noise.ExpressionScratch.sample3Original(e,seed,x,y,z);
  if(yes&&!PnxNoiseMemoScope.mutating()&&PnxNoiseMemoScope.version()==version&&s.version==version){
   s.directOwners[at]=e;s.directSeeds[at]=seed;s.directXs[at]=xb;s.directZs[at]=zb;s.directYs[at]=yb;s.directValues[at]=Double.doubleToRawLongBits(result);
  }
  return result;
 }
 public static double sample(NoiseSampler sampler,long seed,double x,double z){
  if(!ENABLED)return sampler.noise(seed,x,z);
  PnxNoiseMemoScope.State s=PnxNoiseMemoScope.current();
  if(s==null||s.bypass>0||PnxNoiseMemoScope.mutating())return sampler.noise(seed,x,z);
  long version=PnxNoiseMemoScope.version();if(s.version!=version)s.reset(version);
  long xb=Double.doubleToRawLongBits(x),zb=Double.doubleToRawLongBits(z);
  int at=(int)mix(System.identityHashCode(sampler)^mix(seed)^Long.rotateLeft(mix(xb),17)^Long.rotateLeft(mix(zb),37))&(PnxNoiseMemoScope.SLOTS-1);
  s.calls++;
  if(s.owners[at]==sampler&&s.seeds[at]==seed&&s.xs[at]==xb&&s.zs[at]==zb){
   if(PnxNoiseMemoScope.mutating()||PnxNoiseMemoScope.version()!=version)return sampler.noise(seed,x,z);
   double v=Double.longBitsToDouble(s.values[at]);long n=++s.hits;
   if(SHADOW&&(s.shadows<32768||(n&65535L)==0)){
    double reference;s.bypass++;try{reference=sampler.noise(seed,x,z);}finally{s.bypass--;}
    if(PnxNoiseMemoScope.version()!=version||PnxNoiseMemoScope.mutating())return reference;
    if(Double.doubleToRawLongBits(reference)!=s.values[at])throw new AssertionError("scoped exact native sampler raw mismatch "+sampler.getClass().getName());
    s.shadows++;
    if(s.shadows<=8||(s.shadows&4095L)==0)System.out.printf("P121_SCOPED_NOISE_MEMO_SHADOW thread=%s n=%d%n",Thread.currentThread().getName(),s.shadows);
   }
   if(n<=8||(n&262143L)==0)System.out.printf("P121_SCOPED_NOISE_MEMO thread=%s calls=%d hits=%d admitted=%d rejected=%d shadows=%d slots=%d%n",Thread.currentThread().getName(),s.calls,n,s.admissions,s.rejections,s.shadows,PnxNoiseMemoScope.SLOTS);
   return v;
  }
  Boolean yes=s.admitted.get(sampler);
  if(yes==null){
   if(s.admitted.size()>=256)return sampler.noise(seed,x,z);
   yes=graph(sampler);s.admitted.put(sampler,yes);
   if(yes)s.admissions++;else s.rejections++;
  }
  double result=sampler.noise(seed,x,z);
  if(yes&&!PnxNoiseMemoScope.mutating()&&PnxNoiseMemoScope.version()==version&&s.version==version){
   s.owners[at]=sampler;s.seeds[at]=seed;s.xs[at]=xb;s.zs[at]=zb;s.values[at]=Double.doubleToRawLongBits(result);
  }
  return result;
 }
}
