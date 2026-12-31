import com.dfsek.terra.addons.noise.samplers.noise.*;
import java.lang.invoke.*;
import java.lang.management.ManagementFactory;
import java.util.*;
public class NativeCellValueBench {
 static final long SALT=0xa0123456789abcdeL;
 static MethodHandle original;
 static double baseline(CellularSampler sampler,long seed,double x,double y,double z,double frequency)throws Throwable{
  return (double)original.invokeExact(sampler,seed+SALT,x*frequency,y*frequency,z*frequency);
 }
 static CellularSampler sampler(CellularSampler.DistanceFunction kind,double frequency,double jitter){
  var s=new CellularSampler();s.setReturnType(CellularSampler.ReturnType.CellValue);s.setDistanceFunction(kind);s.setFrequency(frequency);s.setJitterModifier(jitter);s.setSalt(SALT);return s;
 }
 static volatile double sink;
 static long time(CellularSampler s,double frequency,double[] xyz,boolean fast)throws Throwable{
  var bean=ManagementFactory.getThreadMXBean();long start=bean.getCurrentThreadCpuTime();double total=0;int n=xyz.length/3;
  for(int i=0;i<n;i++){int at=i*3;long seed=999+(i/8192)%3;total+=fast?s.noise(seed,xyz[at],xyz[at+1],xyz[at+2]):baseline(s,seed,xyz[at],xyz[at+1],xyz[at+2],frequency);}
  sink=total;return bean.getCurrentThreadCpuTime()-start;
 }
 public static void main(String[]args)throws Throwable{
  original=MethodHandles.privateLookupIn(CellularSampler.class,MethodHandles.lookup()).findSpecial(CellularSampler.class,"pnx$originalRaw3d",MethodType.methodType(double.class,long.class,double.class,double.class,double.class),CellularSampler.class);
  var rng=new SplittableRandom(999);long checks=0;
  if(P121CellValueMath.SHADOW){
   for(var kind:CellularSampler.DistanceFunction.values())for(double f:new double[]{.005,.125,1})for(double j:new double[]{0,1,2}){
    var s=sampler(kind,f,j);for(long seed:new long[]{0,1,-1,Long.MAX_VALUE,Long.MIN_VALUE})for(int i=0;i<2000;i++){
     double x=rng.nextDouble(-20000,20000),y=rng.nextDouble(-256,320),z=rng.nextDouble(-20000,20000);
     if(i%100==0){x=(rng.nextInt(-100,100)+.5)/f;y=Math.nextUp(-x);z=Math.nextDown(x);}
     double a=s.noise(seed,x,y,z),b=baseline(s,seed,x,y,z,f);
     if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("shadow mismatch");
     checks++;
     if(i%4==0)for(int k=0;k<8;k++){double xx=x+(k*.001),fast=s.noise(seed,xx,y,z),nativeValue=baseline(s,seed,xx,y,z,f);if(Double.doubleToRawLongBits(fast)!=Double.doubleToRawLongBits(nativeValue))throw new AssertionError("coherent shadow mismatch");checks++;}
    }
    s.setReturnType(CellularSampler.ReturnType.Distance);double a=s.noise(7,4,12,-61),b=baseline(s,7,4,12,-61,f);if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("non CellValue fallback");
   }
   System.out.println("P121_NATIVE_CELLVALUE_SHADOW_PASS checks="+checks+" "+P121CellValueMath.stats());return;
  }
  var s=sampler(CellularSampler.DistanceFunction.values()[1],.005,1);int n=600000;
  for(boolean clustered:new boolean[]{true,false}){
   double[] xyz=new double[n*3];
   for(int i=0;i<n;i++){
    if(clustered){int group=i/512,offset=i%512;xyz[3*i]=group*16+(offset&15);xyz[3*i+1]=-32+(offset>>4);xyz[3*i+2]=group*8+(offset%16);}
    else{xyz[3*i]=rng.nextDouble(-200000,200000);xyz[3*i+1]=rng.nextDouble(-320,320);xyz[3*i+2]=rng.nextDouble(-200000,200000);}
   }
   for(int warm=0;warm<2;warm++){time(s,.005,xyz,false);time(s,.005,xyz,true);}
   for(int pair=0;pair<4;pair++){
    long base,fast;double a,b;
    if(pair%2==0){base=time(s,.005,xyz,false);a=sink;fast=time(s,.005,xyz,true);b=sink;}
    else{fast=time(s,.005,xyz,true);b=sink;base=time(s,.005,xyz,false);a=sink;}
    if(Double.doubleToRawLongBits(a)!=Double.doubleToRawLongBits(b))throw new AssertionError("aggregate mismatch");
    System.out.printf(Locale.ROOT,"P121_NATIVE_CELLVALUE_PAIR clustered=%s pair=%d baseNsPer=%.3f fastNsPer=%.3f ratio=%.3f%n",clustered,pair,base/(double)n,fast/(double)n,base/(double)fast);
   }
  }
  System.out.println("P121_NATIVE_CELLVALUE_TIMED_PASS "+P121CellValueMath.stats());
 }
}
