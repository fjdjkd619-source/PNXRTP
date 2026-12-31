package com.dfsek.terra.addons.noise.paralithic.noise;
import com.dfsek.paralithic.functions.dynamic.Context;
import java.util.*;
/** Observational fixture only. Always evaluates the original sampler before
 * inspecting exact argument identity; never returns a cached value. Sample
 * contiguous windows so adjacent repeated 2D coordinates are not missed. */
public final class NoiseMemoAudit {
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.noiseMemoAudit");
 private static final int PERIOD=1<<18,WINDOW=8192,SLOTS=8192;
 private static final long MAX_CALLS=1L<<27;
 private static final ThreadLocal<State> STATE=ThreadLocal.withInitial(State::new);
 static final class Counts {long sample,hit,mismatch;}
 static final class State {
  long calls,samples,samples2,samples3,hits,hits2,hits3,mismatches,windows;
  final Object[] owners=new Object[SLOTS];final long[] seeds=new long[SLOTS],xs=new long[SLOTS],ys=new long[SLOTS],zs=new long[SLOTS],values=new long[SLOTS];final byte[] dimensions=new byte[SLOTS];
  final IdentityHashMap<Class<?>,Counts> classes=new IdentityHashMap<>();
 }
 static long mix(long x){x=(x^(x>>>33))*0xff51afd7ed558ccdl;x=(x^(x>>>33))*0xc4ceb9fe1a85ec53l;return x^(x>>>33);}
 public static void observe(double result,Object sampler,Context context,double[] args,int kind){
  if(!ENABLED)return;
  State s=STATE.get();long call=++s.calls;if(call>MAX_CALLS)return;
  int at=(int)((call-1)&(PERIOD-1));if(at>=WINDOW)return;
  if(at==0){Arrays.fill(s.owners,null);s.windows++;}
  boolean three=kind==3||kind==5;int dim=three?3:2;
  long seed=((SeedContext)context).getSeed();
  if(kind==4)seed+=(long)args[2];else if(kind==5)seed+=(long)args[3];
  long x=Double.doubleToRawLongBits(args[0]),y=three?Double.doubleToRawLongBits(args[1]):0L,
      z=Double.doubleToRawLongBits(args[three?2:1]),v=Double.doubleToRawLongBits(result);
  int slot=(int)mix(System.identityHashCode(sampler)^mix(seed)^Long.rotateLeft(mix(x),11)^Long.rotateLeft(mix(y),23)^Long.rotateLeft(mix(z),37)^dim)&(SLOTS-1);
  boolean hit=s.owners[slot]==sampler&&s.dimensions[slot]==dim&&s.seeds[slot]==seed&&s.xs[slot]==x&&s.ys[slot]==y&&s.zs[slot]==z;
  boolean mismatch=hit&&s.values[slot]!=v;
  s.samples++;if(three)s.samples3++;else s.samples2++;
  if(hit){s.hits++;if(three)s.hits3++;else s.hits2++;}
  if(mismatch)s.mismatches++;
  Counts count=s.classes.get(sampler.getClass());
  if(count==null&&s.classes.size()<64){count=new Counts();s.classes.put(sampler.getClass(),count);}
  if(count!=null){count.sample++;if(hit)count.hit++;if(mismatch)count.mismatch++;}
  s.owners[slot]=sampler;s.dimensions[slot]=(byte)dim;s.seeds[slot]=seed;s.xs[slot]=x;s.ys[slot]=y;s.zs[slot]=z;s.values[slot]=v;
  if(at==WINDOW-1&&(s.windows<=4||(s.windows&15L)==0)){
   var top=new ArrayList<>(s.classes.entrySet());top.sort(Comparator.<Map.Entry<Class<?>,Counts>>comparingLong(e->e.getValue().sample).reversed());
   StringBuilder summary=new StringBuilder();for(int i=0;i<Math.min(8,top.size());i++){var e=top.get(i);var c=e.getValue();summary.append(e.getKey().getName()).append(':').append(c.sample).append('/').append(c.hit).append('/').append(c.mismatch).append(';');}
   System.out.printf("P121_NOISE_MEMO_AUDIT thread=%s calls=%d windows=%d samples=%d hits=%d two=%d/%d three=%d/%d mismatch=%d classes=%s%n",
    Thread.currentThread().getName(),call,s.windows,s.samples,s.hits,s.hits2,s.samples2,s.hits3,s.samples3,s.mismatches,summary);
  }
 }
}
