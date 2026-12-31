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
 private static final boolean AUDIT=Boolean.getBoolean("pnxterra.fixture.memoGraphAudit");
 private static final Set<String> REASONS=new HashSet<>();
 private static void report(String reason){
  if(!AUDIT)return;
  synchronized(REASONS){if(REASONS.size()<128&&REASONS.add(reason))System.out.println("P121_MEMO_GRAPH_REJECT "+reason);}
 }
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
  catch(ReflectiveOperationException|RuntimeException unavailable){if(AUDIT)report("reflection "+root.getClass().getName()+" "+unavailable.getClass().getName()+" "+unavailable.getMessage());return false;}
 }
 private static boolean graph(Object x,IdentityHashMap<Object,Boolean> visiting,IdentityHashMap<Object,Boolean> done,int depth)throws ReflectiveOperationException{
  if(x==null)return true;
  if(depth>48||visiting.size()+done.size()>512||visiting.containsKey(x)){if(AUDIT)report("graph limit/cycle "+x.getClass().getName());return false;}
  if(done.containsKey(x))return done.get(x);
  visiting.put(x,Boolean.TRUE);boolean good=true;Class<?> c=x.getClass();
  if(x instanceof Expression){
   if(!c.getName().startsWith("com.dfsek.paralithic.ExpressionIMPL_")||c.getSuperclass()!=Object.class){if(AUDIT)report("unproven expression class "+c.getName());return false;}
   Field proof;try{proof=c.getDeclaredField(MARKER);}catch(NoSuchFieldException missing){if(AUDIT)report("generated expression lacks marker "+c.getName());throw missing;}int m=proof.getModifiers();
   if(!proof.isSynthetic()||!Modifier.isPublic(m)||!Modifier.isStatic(m)||!Modifier.isFinal(m)||proof.getType()!=String.class)return false;
   String names=(String)proof.get(null);
   if(names==null||names.length()>8192)return false;
   if(!names.isEmpty())for(String n:names.split(";",-1)){
    Field f=c.getDeclaredField(n);if(f.getType()!=DynamicFunction.class||!f.trySetAccessible()||!knownDynamic(f.get(x))){
     if(AUDIT)report("unverified generated dynamic field "+f.getType().getName());
     good=false;break;}
    if(!graph(f.get(x),visiting,done,depth+1)){good=false;break;}
   }
  }else if(x instanceof NoiseSampler||knownDynamic(x)){
   for(Class<?> type=c;good&&type!=Object.class;type=type.getSuperclass()){
    if(type==null||!PINNED.get(type)){if(AUDIT)report("unverified class "+(type==null?"null":type.getName()));good=false;break;}
    for(Field f:type.getDeclaredFields()){
     if(Modifier.isStatic(f.getModifiers())||f.getType().isPrimitive())continue;
     if(!f.trySetAccessible()){if(AUDIT)report("inaccessible field "+f.toString());good=false;break;}
     Object v=f.get(x);
     if(v==null||v instanceof String||v instanceof Enum<?>||primitiveArray(v.getClass()))continue;
     if(!(v instanceof NoiseSampler||v instanceof Expression||knownDynamic(v))){if(AUDIT)report("unknown field "+type.getName()+"."+f.getName()+" -> "+v.getClass().getName());good=false;break;}
     if(!graph(v,visiting,done,depth+1)){good=false;break;}
    }
   }
  }else good=false;
  visiting.remove(x);done.put(x,good);return good;
 }
 static long mix(long x){x=(x^(x>>>33))*0xff51afd7ed558ccdl;x=(x^(x>>>33))*0xc4ceb9fe1a85ec53l;return x^(x>>>33);}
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
   if(n<=8||(n&262143L)==0)System.out.printf("P121_SCOPED_NOISE_MEMO thread=%s calls=%d hits=%d admitted=%d rejected=%d shadows=%d%n",Thread.currentThread().getName(),s.calls,n,s.admissions,s.rejections,s.shadows);
   return v;
  }
  Boolean yes=s.admitted.get(sampler);
  if(yes==null){
   if(s.admitted.size()>=256)return sampler.noise(seed,x,z);
   yes=graph(sampler);s.admitted.put(sampler,yes);
   if(yes)s.admissions++;else {s.rejections++;if(AUDIT)report("rejected root "+sampler.getClass().getName());}
  }
  double result=sampler.noise(seed,x,z);
  if(yes&&!PnxNoiseMemoScope.mutating()&&PnxNoiseMemoScope.version()==version&&s.version==version){
   s.owners[at]=sampler;s.seeds[at]=seed;s.xs[at]=xb;s.zs[at]=zb;s.values[at]=Double.doubleToRawLongBits(result);
  }
  return result;
 }
}
