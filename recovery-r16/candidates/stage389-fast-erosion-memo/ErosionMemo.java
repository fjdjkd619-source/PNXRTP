package com.dfsek.terra.addons.noise.samplers.noise;
import java.lang.reflect.Field;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.VarHandle;
import java.util.IdentityHashMap;
import com.dfsek.terra.addons.noise.samplers.noise.simplex.OpenSimplex2Sampler;
import com.dfsek.terra.addons.noise.samplers.noise.fractal.BrownianMotionSampler;

/** PseudoErosion native 3D delegates exactly to 2D. Actual frozen R16 uses a
 * Brownian derivative; admit only exact Brownian->OpenSimplex2 chain or
 * direct exact OpenSimplex2. Every mutable input used by native derivative
 * is checked by raw bit identity (not a hash-only key). Unknown chain falls
 * back to untouched original heightMap. */
public final class ErosionMemo {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.erosion.memo"),SHADOW=Boolean.getBoolean("pnxterra.erosion.memo.shadow");
 static final int CAP=8192;
 static Field field(Class<?> c,String n)throws ReflectiveOperationException{Field f=c.getDeclaredField(n);if(!f.trySetAccessible())throw new IllegalAccessException(n);return f;}
 static VarHandle handle(Class<?> c,String n)throws ReflectiveOperationException{return MethodHandles.privateLookupIn(c,MethodHandles.lookup()).unreflectVarHandle(field(c,n));}
 static final VarHandle DERIVATIVE,INPUT,BOUNDING,OCTAVES,WEIGHT,LACUNARITY,GAIN;
 static{
  try{
   DERIVATIVE=handle(PseudoErosionSampler.class,"sampler");
   Class<?> fractal=BrownianMotionSampler.class.getSuperclass();
   if(!fractal.getName().equals("com.dfsek.terra.addons.noise.samplers.noise.fractal.FractalNoiseFunction"))throw new IllegalStateException("unexpected fractal identity");
   INPUT=handle(fractal,"input");BOUNDING=handle(fractal,"fractalBounding");OCTAVES=handle(fractal,"octaves");WEIGHT=handle(fractal,"weightedStrength");LACUNARITY=handle(fractal,"lacunarity");GAIN=handle(fractal,"gain");
  }catch(ReflectiveOperationException e){throw new ExceptionInInitializerError(e);}
 }
 static final class Binding{
  final NoiseFunction root;final boolean brownian;final int identity=System.identityHashCode(this);Object leaf;
  final long[] last=new long[9];boolean valid;long revision;
  Binding(NoiseFunction root,boolean brownian){this.root=root;this.brownian=brownian;}
  boolean refresh(){
    Object current=brownian?INPUT.get(root):root;
    if(current==null||current.getClass()!=OpenSimplex2Sampler.class){valid=false;return false;}
    NoiseFunction inner=(NoiseFunction)current;
    long a=Double.doubleToRawLongBits(root.frequency),b=root.salt,c=Double.doubleToRawLongBits(inner.frequency),d=inner.salt;
    long e=brownian?Double.doubleToRawLongBits((double)BOUNDING.get(root)):0;
    long f=brownian?(int)OCTAVES.get(root):0;
    long g=brownian?Double.doubleToRawLongBits((double)WEIGHT.get(root)):0;
    long h=brownian?Double.doubleToRawLongBits((double)LACUNARITY.get(root)):0;
    long i=brownian?Double.doubleToRawLongBits((double)GAIN.get(root)):0;
    if(!valid||leaf!=inner||last[0]!=a||last[1]!=b||last[2]!=c||last[3]!=d||last[4]!=e||last[5]!=f||last[6]!=g||last[7]!=h||last[8]!=i){
     last[0]=a;last[1]=b;last[2]=c;last[3]=d;last[4]=e;last[5]=f;last[6]=g;last[7]=h;last[8]=i;
     leaf=inner;valid=true;revision++;
    }
    return true;
   
  }
 }
 static final class Local{
  final Object[] owner=new Object[CAP];
  final long[] seed=new long[CAP],x=new long[CAP],z=new long[CAP],revision=new long[CAP],value=new long[CAP];
  final IdentityHashMap<PseudoErosionSampler,Binding> derivatives=new IdentityHashMap<>();
  PseudoErosionSampler lastOwner;Binding lastBinding;
  long hits,misses,shadow;
 }
 static final ThreadLocal<Local> LOCAL=ThreadLocal.withInitial(Local::new);
 static Binding derivative(Local local,PseudoErosionSampler owner){
  if(local.lastOwner==owner)return local.lastBinding;
  if(local.derivatives.containsKey(owner)){local.lastOwner=owner;return local.lastBinding=local.derivatives.get(owner);}
  {
   Object obj=DERIVATIVE.get(owner),leaf=null;Binding bind=null;
   if(obj!=null&&obj.getClass()==OpenSimplex2Sampler.class){leaf=obj;bind=new Binding((NoiseFunction)obj,false);}
   else if(obj!=null&&obj.getClass()==BrownianMotionSampler.class){leaf=INPUT.get(obj);if(leaf!=null&&leaf.getClass()==OpenSimplex2Sampler.class)bind=new Binding((NoiseFunction)obj,true);}
   if(bind!=null&&!bind.refresh())bind=null;
   if(local.derivatives.size()>=128)local.derivatives.clear();
   local.derivatives.put(owner,bind);local.lastOwner=owner;local.lastBinding=bind;
   System.out.printf("P121_EROSION_DERIVATIVE class=%s leaf=%s admitted=%s%n",obj==null?"null":obj.getClass().getName(),leaf==null?"null":leaf.getClass().getName(),bind!=null);
   return bind;
  }
 }
 static int hash(Binding o,long seed,long x,long z,long revision){
  long h=seed^o.identity;h=(h^x)*0xbf58476d1ce4e5b9L;h=(h^z)*0x94d049bb133111ebL;
  h=(h^revision)*0x9e3779b97f4a7c15L;h^=h>>>31;return (int)h&(CAP-1);
 }
 public static double sample(PseudoErosionSampler owner,long seed,double x,double z){
  if(!ENABLED||owner.getClass()!=PseudoErosionSampler.class||!Double.isFinite(x)||!Double.isFinite(z))return owner.heightMap(seed,x,z);
  var local=LOCAL.get();var b=derivative(local,owner);if(b==null||!b.refresh())return owner.heightMap(seed,x,z);
  long xb=Double.doubleToRawLongBits(x),zb=Double.doubleToRawLongBits(z),revision=b.revision;
  int i=hash(b,seed,xb,zb,revision);
  if(local.owner[i]==b&&local.seed[i]==seed&&local.x[i]==xb&&local.z[i]==zb&&local.revision[i]==revision){
   long hits=++local.hits;double answer=Double.longBitsToDouble(local.value[i]);
   if(SHADOW){double actual=owner.heightMap(seed,x,z);if(Double.doubleToRawLongBits(actual)!=local.value[i])throw new IllegalStateException("Exact erosion raw-bit mismatch");local.shadow++;}
   if(hits==1||(hits&8191L)==0)System.out.printf("P121_EROSION_MEMO_HIT hits=%d misses=%d shadowMatches=%d%n",hits,local.misses,local.shadow);
   return answer;
  }
  double result=owner.heightMap(seed,x,z);local.misses++;
  if(Double.isFinite(result)&&b.refresh()&&revision==b.revision){
   local.owner[i]=b;local.seed[i]=seed;local.x[i]=xb;local.z[i]=zb;local.revision[i]=revision;local.value[i]=Double.doubleToRawLongBits(result);
  }
  return result;
 }
}
