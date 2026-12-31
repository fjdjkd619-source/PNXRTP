package com.dfsek.terra.addons.noise.samplers.noise;
import java.lang.invoke.*;import java.util.*;
import com.dfsek.terra.api.noise.NoiseSampler;
import com.dfsek.terra.addons.noise.samplers.noise.simplex.OpenSimplex2Sampler;
import com.dfsek.terra.addons.noise.samplers.noise.fractal.BrownianMotionSampler;
/** Exact 2-D seeded expression wrapper. Original native NoiseSampler.noise on
 * miss/unknown. Only exact inspected sampler chains, all mutable values checked
 * by raw bit identity. No assumptions about other expression or noise classes. */
public final class Expr2Memo {
 static final boolean ON=Boolean.getBoolean("pnxterra.expr2.memo"),SHADOW=Boolean.getBoolean("pnxterra.expr2.memo.shadow");
 static final int CAP=16384;
 static VarHandle h(Class<?> c,String n)throws ReflectiveOperationException{return MethodHandles.privateLookupIn(c,MethodHandles.lookup()).unreflectVarHandle(c.getDeclaredField(n));}
 static final VarHandle INPUT,BOUND,OCT,WEIGHT,LAC,GAIN,PSEUDO;
 static{try{var f=BrownianMotionSampler.class.getSuperclass();INPUT=h(f,"input");BOUND=h(f,"fractalBounding");OCT=h(f,"octaves");WEIGHT=h(f,"weightedStrength");LAC=h(f,"lacunarity");GAIN=h(f,"gain");PSEUDO=h(PseudoErosionSampler.class,"sampler");}catch(ReflectiveOperationException e){throw new ExceptionInInitializerError(e);}}
 static final class Binding {
  final NoiseFunction outer,root;final boolean brownian;final int type,identity=System.identityHashCode(this);
  Object leaf;final long[] last=new long[11];boolean valid;long revision;
  Binding(NoiseFunction outer,NoiseFunction root,boolean brownian,int type){this.outer=outer;this.root=root;this.brownian=brownian;this.type=type;}
  boolean refresh(){
   if(type==2&&PSEUDO.get(outer)!=root){valid=false;return false;}
   Object candidate=brownian?INPUT.get(root):root;
   if(candidate==null||candidate.getClass()!=OpenSimplex2Sampler.class){valid=false;return false;}
   NoiseFunction inner=(NoiseFunction)candidate;
   long a=Double.doubleToRawLongBits(outer.frequency),b=outer.salt,c=Double.doubleToRawLongBits(root.frequency),d=root.salt,e=Double.doubleToRawLongBits(inner.frequency),f=inner.salt;
   long g=brownian?Double.doubleToRawLongBits((double)BOUND.get(root)):0,h=brownian?(int)OCT.get(root):0,i=brownian?Double.doubleToRawLongBits((double)WEIGHT.get(root)):0,j=brownian?Double.doubleToRawLongBits((double)LAC.get(root)):0,k=brownian?Double.doubleToRawLongBits((double)GAIN.get(root)):0;
   if(!valid||leaf!=inner||last[0]!=a||last[1]!=b||last[2]!=c||last[3]!=d||last[4]!=e||last[5]!=f||last[6]!=g||last[7]!=h||last[8]!=i||last[9]!=j||last[10]!=k){
    last[0]=a;last[1]=b;last[2]=c;last[3]=d;last[4]=e;last[5]=f;last[6]=g;last[7]=h;last[8]=i;last[9]=j;last[10]=k;
    leaf=inner;valid=true;revision++;
   }
   return true;
  }
 }
 static final class Local {
  final Object[] owner=new Object[CAP];final long[] seed=new long[CAP],x=new long[CAP],z=new long[CAP],revision=new long[CAP],value=new long[CAP];
  final IdentityHashMap<NoiseSampler,Binding> bindings=new IdentityHashMap<>();final Set<Class<?>> reported=new HashSet<>();
  NoiseSampler lastOwner;Binding lastBinding;long hits,misses,shadow,unknown,simplex,brownian,pseudo;
 }
 static final ThreadLocal<Local> LOCAL=ThreadLocal.withInitial(Local::new);
 static Binding bind(Local l,NoiseSampler gen){
  if(l.lastOwner==gen)return l.lastBinding;
  if(l.bindings.containsKey(gen)){l.lastOwner=gen;return l.lastBinding=l.bindings.get(gen);}
  Binding b=null;
  if(gen.getClass()==OpenSimplex2Sampler.class)b=new Binding((NoiseFunction)gen,(NoiseFunction)gen,false,0);
  else if(gen.getClass()==BrownianMotionSampler.class)b=new Binding((NoiseFunction)gen,(NoiseFunction)gen,true,1);
  else if(gen.getClass()==PseudoErosionSampler.class){Object root=PSEUDO.get(gen);if(root!=null&&(root.getClass()==OpenSimplex2Sampler.class||root.getClass()==BrownianMotionSampler.class))b=new Binding((NoiseFunction)gen,(NoiseFunction)root,root.getClass()==BrownianMotionSampler.class,2);}
  if(b!=null&&!b.refresh())b=null;
  if(l.bindings.size()>=128)l.bindings.clear();l.bindings.put(gen,b);l.lastOwner=gen;l.lastBinding=b;
  if(l.reported.size()<32&&l.reported.add(gen.getClass()))System.out.printf("P121_EXPR2_CLASS class=%s exact=%s%n",gen.getClass().getName(),b!=null);
  return b;
 }
 static int index(Binding b,long seed,long x,long z,long revision){long h=seed^b.identity;h=(h^x)*0xbf58476d1ce4e5b9L;h=(h^z)*0x94d049bb133111ebL;h=(h^revision)*0x9e3779b97f4a7c15L;h^=h>>>31;return (int)h&(CAP-1);}
 public static boolean eligible(NoiseSampler gen){
  if(!ON||gen==null)return false;
  Class<?> c=gen.getClass();if(c==OpenSimplex2Sampler.class)return true;
  Object root=c==PseudoErosionSampler.class?PSEUDO.get(gen):gen;
  if(root==null)return false;if(c==PseudoErosionSampler.class&&root.getClass()==OpenSimplex2Sampler.class)return true;
  return (c==BrownianMotionSampler.class||c==PseudoErosionSampler.class)&&root.getClass()==BrownianMotionSampler.class&&INPUT.get(root)!=null&&INPUT.get(root).getClass()==OpenSimplex2Sampler.class;
 }
 public static double sample(NoiseSampler gen,long seed,double x,double z){
  if(!ON||!Double.isFinite(x)||!Double.isFinite(z))return gen.noise(seed,x,z);
  var l=LOCAL.get();var b=bind(l,gen);
  if(b==null||!b.refresh()){l.unknown++;return gen.noise(seed,x,z);}
  long xb=Double.doubleToRawLongBits(x),zb=Double.doubleToRawLongBits(z),rev=b.revision;int slot=index(b,seed,xb,zb,rev);
  if(l.owner[slot]==b&&l.seed[slot]==seed&&l.x[slot]==xb&&l.z[slot]==zb&&l.revision[slot]==rev){
   long bits=l.value[slot];double d=Double.longBitsToDouble(bits);
   if(SHADOW){if(Double.doubleToRawLongBits(gen.noise(seed,x,z))!=bits)throw new IllegalStateException("P121 Expr2 raw-bit native mismatch");l.shadow++;}
   if(b.type==0)l.simplex++;else if(b.type==1)l.brownian++;else l.pseudo++;
   long n=++l.hits;if(n==1||(n&16383L)==0)System.out.printf("P121_EXPR2_HIT hits=%d misses=%d unknown=%d shadow=%d simplex=%d brownian=%d pseudo=%d%n",n,l.misses,l.unknown,l.shadow,l.simplex,l.brownian,l.pseudo);
   return d;
  }
  double d=gen.noise(seed,x,z);l.misses++;
  if(Double.isFinite(d)&&b.refresh()&&rev==b.revision){l.owner[slot]=b;l.seed[slot]=seed;l.x[slot]=xb;l.z[slot]=zb;l.revision[slot]=rev;l.value[slot]=Double.doubleToRawLongBits(d);}
  return d;
 }
}
