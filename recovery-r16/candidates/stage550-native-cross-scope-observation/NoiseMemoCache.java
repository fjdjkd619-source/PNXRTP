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
 private static final boolean CROSS_AUDIT=Boolean.getBoolean("pnxterra.fixture.memoCrossScopeAudit");
 private static final class CrossObservation{
  static final int N=8192;
  final Object[] owners=new Object[N];
  final long[] seeds=new long[N],xs=new long[N],zs=new long[N],values=new long[N],epochs=new long[N];
  long version=-1,seen,inner,cross,mismatch,crossMismatch,scopes,previousEpoch;
 }
 private static final ThreadLocal<CrossObservation> CROSS=new ThreadLocal<>();
 private static void observeCross(NoiseSampler owner,long seed,double x,double z,double value){
  var scope=PnxNoiseMemoScope.current();
  if(scope==null||PnxNoiseMemoScope.mutating())return;
  long xb=Double.doubleToRawLongBits(x),zb=Double.doubleToRawLongBits(z);
  long h=mix(System.identityHashCode(owner)^mix(seed)^Long.rotateLeft(mix(xb),17)^Long.rotateLeft(mix(zb),37));
  // Deterministically choose 1/64 of exact keys rather than time samples, so all repeats of selected keys qualify.
  if((h&63L)!=0)return;
  var a=CROSS.get();if(a==null){a=new CrossObservation();CROSS.set(a);}
  long version=PnxNoiseMemoScope.version();
  if(a.version!=version){Arrays.fill(a.owners,null);a.version=version;}
  if(a.previousEpoch!=scope.epoch){a.previousEpoch=scope.epoch;a.scopes++;}
  int i=(int)(h>>>6)&(CrossObservation.N-1);
  long v=Double.doubleToRawLongBits(value);
  if(a.owners[i]==owner&&a.seeds[i]==seed&&a.xs[i]==xb&&a.zs[i]==zb){
   boolean different=a.epochs[i]!=scope.epoch;
   if(different)a.cross++;else a.inner++;
   if(a.values[i]!=v){a.mismatch++;if(different)a.crossMismatch++;}
  }
  a.owners[i]=owner;a.seeds[i]=seed;a.xs[i]=xb;a.zs[i]=zb;a.values[i]=v;a.epochs[i]=scope.epoch;
  long seen=++a.seen;
  if(seen<=8||(seen&65535L)==0)System.out.printf("P121_CROSS_SCOPE_OBS thread=%s samples=%d scopes=%d inner=%d cross=%d mismatch=%d crossMismatch=%d%n",Thread.currentThread().getName(),seen,a.scopes,a.inner,a.cross,a.mismatch,a.crossMismatch);
 }
 private static final String NATIVE="com.dfsek.terra.addons.noise.paralithic.noise.";
 private static final String USER="com.dfsek.terra.addons.noise.paralithic.defined.UserDefinedFunction";
 private static final String MARKER="pnxMemoPureFields_541";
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
 private static boolean graph(Object root){
  try{return graph(root,new IdentityHashMap<>(),new IdentityHashMap<>(),0);}
  catch(ReflectiveOperationException|RuntimeException unavailable){return false;}
 }
 private static boolean graph(Object x,IdentityHashMap<Object,Boolean> visiting,IdentityHashMap<Object,Boolean> done,int depth)throws ReflectiveOperationException{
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
   if(!names.isEmpty())for(String n:names.split(";",-1)){
    Field f=c.getDeclaredField(n);if(f.getType()!=DynamicFunction.class||!f.trySetAccessible()||!knownDynamic(f.get(x))
     ||!graph(f.get(x),visiting,done,depth+1)){good=false;break;}
   }
  }else if(x instanceof NoiseSampler||knownDynamic(x)){
   for(Class<?> type=c;good&&type!=Object.class;type=type.getSuperclass()){
    if(type==null||!PINNED.get(type)){good=false;break;}
    for(Field f:type.getDeclaredFields()){
     if(Modifier.isStatic(f.getModifiers())||f.getType().isPrimitive())continue;
     if(!f.trySetAccessible()){good=false;break;}
     Object v=f.get(x);
     if(v==null||v instanceof String||v instanceof Enum<?>||primitiveArray(v.getClass()))continue;
     if(!(v instanceof NoiseSampler||v instanceof Expression||knownDynamic(v))||!graph(v,visiting,done,depth+1)){good=false;break;}
    }
   }
  }else good=false;
  visiting.remove(x);done.put(x,good);return good;
 }
 static long mix(long x){x=(x^(x>>>33))*0xff51afd7ed558ccdl;x=(x^(x>>>33))*0xc4ceb9fe1a85ec53l;return x^(x>>>33);}
 public static double sample(NoiseSampler sampler,long seed,double x,double z){
  if(!ENABLED){if(!CROSS_AUDIT)return sampler.noise(seed,x,z);long before=PnxNoiseMemoScope.version();boolean stable=!PnxNoiseMemoScope.mutating();double result=sampler.noise(seed,x,z);if(stable&&before==PnxNoiseMemoScope.version()&&!PnxNoiseMemoScope.mutating())observeCross(sampler,seed,x,z,result);return result;}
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
   if(n<=8||(n&262143L)==0)System.out.printf("P121_SCOPED_NOISE_MEMO thread=%s calls=%d hits=%d admitted=%d rejected=%d shadows=%d%n",Thread.currentThread().getName(),s.calls,n,s.admissions,s.rejections,s.shadows);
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
