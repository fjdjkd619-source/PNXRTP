package org.powernukkitx.terra;
import com.dfsek.terra.addons.noise.samplers.noise.CellularSampler;
import java.util.*;
public final class VerticalCertificateContracts {
 static long bits(double x){return Double.doubleToRawLongBits(x);}
 static SharedColumnMemo.CellValueSampler fast(CellularSampler s,boolean on,boolean shadow){
  System.setProperty("pnxterra.cellvalue.vertical.certificate",Boolean.toString(on));
  var f=SharedColumnMemo.CellValueSampler.tryBuild(s,shadow);if(f==null)throw new AssertionError("exact native sampler guard");return f;
 }
 static long exercise(SharedColumnMemo.CellValueSampler f,long seed,int columns,boolean coherent){
  var r=new SplittableRandom(45987);long hash=0;
  for(int i=0;i<columns;i++){
   double x=r.nextDouble(-4096,4096),z=r.nextDouble(-4096,4096);
   for(int y=-64;y<=320;y++)hash=Long.rotateLeft(hash,7)^bits(f.noise(seed,coherent?x:r.nextDouble(-4096,4096),y,coherent?z:r.nextDouble(-4096,4096)));
  }return hash;
 }
 record Timing(long ns,long hash){}
 static Timing timed(SharedColumnMemo.CellValueSampler f,boolean coherent,int columns){
  long start=System.nanoTime(),h=exercise(f,999,columns,coherent);return new Timing(System.nanoTime()-start,h);
 }
 public static void main(String[]args){
  boolean old=Boolean.getBoolean("pnxterra.cellvalue.vertical.certificate");long checks=0,hits=0,builds=0;
  var r=new SplittableRandom(20261231);
  for(var d:CellularSampler.DistanceFunction.values())for(double freq:new double[]{0.001,0.005,0.025,0.125,1.0})for(double jitter:new double[]{0,1,2}){
   var s=new CellularSampler();s.setDistanceFunction(d);s.setReturnType(CellularSampler.ReturnType.CellValue);s.setFrequency(freq);s.setSalt(0xa0123456789abcdeL);s.setJitterModifier(jitter);
   var f=fast(s,true,true);
   for(long seed:new long[]{999,-1,Long.MIN_VALUE,Long.MAX_VALUE})for(int col=0;col<12;col++){
    double x=r.nextDouble(-4096,4096),z=r.nextDouble(-4096,4096);
    if(col==0){x=1_000_000_000d/freq;z=-x;}
    if(col==1){x=(r.nextInt(-50,50)+0.5)/freq;z=Math.nextDown(x);}
    for(int y=-64;y<=320;y++){
     double v=col%2==0?y:256-y;
     if(bits(f.noise(seed,x,v,z))!=bits(s.noise(seed,x,v,z)))throw new AssertionError("vertical exact bit mismatch "+d+" "+freq+" "+jitter);
     checks++;
    }
   }
   hits+=f.certifiedHitsForThread();builds+=f.certifiedBuildsForThread();
  }
  if(hits<10000||builds==0)throw new AssertionError("vertical certificate not exercised");
  System.out.printf(Locale.ROOT,"P121_VERTICAL_CERTIFICATE_CONTRACT_PASS checks=%d certifiedHits=%d builds=%d%n",checks,hits,builds);
  var s=new CellularSampler();s.setDistanceFunction(CellularSampler.DistanceFunction.values()[0]);s.setReturnType(CellularSampler.ReturnType.CellValue);s.setFrequency(.025);s.setJitterModifier(1);
  var off=fast(s,false,false);var on=fast(s,true,false);
  for(boolean coherent:new boolean[]{true,false}){
   int count=coherent?1800:300;
   for(int i=0;i<2;i++){if(exercise(off,999,count/5,coherent)!=exercise(on,999,count/5,coherent))throw new AssertionError("warm checksum");}
   long[] a=new long[3],b=new long[3];long digest=0;
   for(int i=0;i<3;i++){Timing x,y;if(i%2==0){x=timed(off,coherent,count);y=timed(on,coherent,count);}else{y=timed(on,coherent,count);x=timed(off,coherent,count);}
    if(x.hash()!=y.hash())throw new AssertionError("timed checksum mismatch");a[i]=x.ns();b[i]=y.ns();digest=x.hash();}
   Arrays.sort(a);Arrays.sort(b);System.out.printf(Locale.ROOT,"P121_VERTICAL_CERTIFICATE_BENCH coherent=%s baselineMs=%.3f candidateMs=%.3f ratio=%.3f checksum=%016x hits=%d%n",coherent,a[1]/1e6,b[1]/1e6,(double)a[1]/b[1],digest,on.certifiedHitsForThread());
  }
  System.setProperty("pnxterra.cellvalue.vertical.certificate",Boolean.toString(old));
 }
}
