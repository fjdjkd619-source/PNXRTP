package com.dfsek.terra.addons.noise.samplers.noise;
import java.lang.reflect.Field;
import java.util.IdentityHashMap;
import com.dfsek.terra.addons.noise.samplers.noise.simplex.OpenSimplex2Sampler;

/** Exact y-independent PseudoErosion heightMap. Native 3D getNoiseRaw already
 * delegates to 2D (seed,x,z), ignoring y. Cache original native raw results
 * only for pinned pure OpenSimplex2 derivative, with its mutable frequency
 * and salt included. Full seed, owner identity, signed raw double bits.
 * Unknown derivative, nonfinite output, or disabled fixture uses native. */
public final class ErosionMemo {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.erosion.memo"),SHADOW=Boolean.getBoolean("pnxterra.erosion.memo.shadow");
 static final int CAP=8192;
 static final Field DERIVATIVE;
 static{
  try{DERIVATIVE=PseudoErosionSampler.class.getDeclaredField("sampler");if(!DERIVATIVE.trySetAccessible())throw new IllegalAccessException("sampler");}
  catch(ReflectiveOperationException e){throw new ExceptionInInitializerError(e);}
 }
 static final class Local{
  final Object[] owner=new Object[CAP];
  final long[] seed=new long[CAP],x=new long[CAP],z=new long[CAP],frequency=new long[CAP],salt=new long[CAP],value=new long[CAP];
  final IdentityHashMap<PseudoErosionSampler,NoiseFunction> derivatives=new IdentityHashMap<>();
  long hits,misses,shadow;
 }
 static final ThreadLocal<Local> LOCAL=ThreadLocal.withInitial(Local::new);
 static NoiseFunction derivative(Local local,PseudoErosionSampler owner){
  if(local.derivatives.containsKey(owner))return local.derivatives.get(owner);
  try{
   Object obj=DERIVATIVE.get(owner);NoiseFunction d=obj!=null&&obj.getClass()==OpenSimplex2Sampler.class?(NoiseFunction)obj:null;
   if(local.derivatives.size()>=128)local.derivatives.clear();
   local.derivatives.put(owner,d);
   System.out.printf("P121_EROSION_DERIVATIVE class=%s admitted=%s%n",obj==null?"null":obj.getClass().getName(),d!=null);
   return d;
  }catch(IllegalAccessException e){throw new IllegalStateException("pinned erosion sampler identity refused",e);}
 }
 static int hash(PseudoErosionSampler o,long seed,long x,long z,long frequency,long salt){
  long h=seed^System.identityHashCode(o);h=(h^x)*0xbf58476d1ce4e5b9L;h=(h^z)*0x94d049bb133111ebL;
  h=(h^frequency)*0x9e3779b97f4a7c15L;h^=salt;h^=h>>>31;return (int)h&(CAP-1);
 }
 public static double sample(PseudoErosionSampler owner,long seed,double x,double z){
  if(!ENABLED||owner.getClass()!=PseudoErosionSampler.class||!Double.isFinite(x)||!Double.isFinite(z))return owner.heightMap(seed,x,z);
  var local=LOCAL.get();var derivative=derivative(local,owner);if(derivative==null)return owner.heightMap(seed,x,z);
  long xb=Double.doubleToRawLongBits(x),zb=Double.doubleToRawLongBits(z),f=Double.doubleToRawLongBits(derivative.frequency),s=derivative.salt;
  int i=hash(owner,seed,xb,zb,f,s);
  if(local.owner[i]==owner&&local.seed[i]==seed&&local.x[i]==xb&&local.z[i]==zb&&local.frequency[i]==f&&local.salt[i]==s){
   long hits=++local.hits;
   double answer=Double.longBitsToDouble(local.value[i]);
   if(SHADOW){double actual=owner.heightMap(seed,x,z);if(Double.doubleToRawLongBits(actual)!=local.value[i])throw new IllegalStateException("Exact erosion raw-bit mismatch");local.shadow++;}
   if(hits==1||(hits&8191L)==0)System.out.printf("P121_EROSION_MEMO_HIT hits=%d misses=%d shadowMatches=%d%n",hits,local.misses,local.shadow);
   return answer;
  }
  double result=owner.heightMap(seed,x,z);local.misses++;
  if(Double.isFinite(result)&&f==Double.doubleToRawLongBits(derivative.frequency)&&s==derivative.salt){
   local.owner[i]=owner;local.seed[i]=seed;local.x[i]=xb;local.z[i]=zb;local.frequency[i]=f;local.salt[i]=s;local.value[i]=Double.doubleToRawLongBits(result);
  }
  return result;
 }
}
