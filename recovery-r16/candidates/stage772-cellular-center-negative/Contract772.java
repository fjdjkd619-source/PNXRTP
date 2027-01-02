package stage772;
import java.lang.reflect.Proxy;
import java.nio.ByteBuffer;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.Random;
import com.dfsek.terra.addons.noise.samplers.noise.CellularSampler;
import com.dfsek.terra.addons.noise.samplers.noise.CellularSampler.DistanceFunction;
import com.dfsek.terra.addons.noise.samplers.noise.CellularSampler.ReturnType;
import com.dfsek.terra.api.noise.NoiseSampler;

/** Three independent actual binaries/modes; compare complete digest of real calls and callbacks. */
public final class Contract772 {
 private final MessageDigest digest;
 private long cases,callbacks,mutationChecks,exceptions,noWinnerChecks;
 private final RuntimeException sentinel=new RuntimeException("callback identity");
 private boolean throwing=false,checkDefault=false;
 private long[] lastArgs;
 Contract772() throws Exception{digest=MessageDigest.getInstance("SHA-256");}
 void req(boolean x,String s){if(!x)throw new IllegalStateException(s);}
 void out(long x){digest.update(ByteBuffer.allocate(8).putLong(x).array());}
 void bits(double d){out(Double.doubleToRawLongBits(d));}
 void bind(CellularSampler c){
   c.setNoiseLookup((NoiseSampler)Proxy.newProxyInstance(NoiseSampler.class.getClassLoader(),new Class<?>[]{NoiseSampler.class},(p,m,a)->{
     req(m.getName().equals("noise")&&(a.length==3||a.length==4),"exact callback type");
     callbacks++;lastArgs=new long[a.length];lastArgs[0]=(Long)a[0];out(a.length);out(lastArgs[0]);
     for(int i=1;i<a.length;i++){lastArgs[i]=Double.doubleToRawLongBits((Double)a[i]);out(lastArgs[i]);}
     // Deliberately mutate all configurable fields at callback boundary; never hoist field reads across it.
     c.setFrequency(-0.125);c.setSalt(0x8123456789abcdefL);c.setJitterModifier(0.375);c.setReturnType(ReturnType.Distance2Div);c.setDistanceFunction(DistanceFunction.Manhattan);c.setSaltLookup(false);
     if(throwing)throw sentinel;
     return Double.longBitsToDouble(0x8000000000000000L);
   }));
 }
 void one(CellularSampler c, DistanceFunction dist,ReturnType ret,double freq,double jitter,boolean salted,long seed,double x,double y,double z,boolean raw,boolean three){
   c.setDistanceFunction(dist);c.setReturnType(ret);c.setFrequency(freq);c.setJitterModifier(jitter);c.setSalt(seed^0x4433ccaa2233L);c.setSaltLookup(salted);
   long before=callbacks;cases++;out(dist.ordinal());out(ret.ordinal());bits(freq);bits(jitter);out(salted?1:0);out(seed);bits(x);bits(y);bits(z);out(raw?1:0);out(three?1:0);lastArgs=null;
   double result=raw?(three?c.getNoiseRaw(seed,x,y,z):c.getNoiseRaw(seed,x,z)):(three?c.noise(seed,x,y,z):c.noise(seed,x,z));
   bits(result);out(callbacks-before);bits(c.getFrequency());
   boolean lookup=ret==ReturnType.NoiseLookup||ret==ReturnType.LocalNoiseLookup;
   req(callbacks-before==(lookup?1:0),"callback count "+ret);
   if(lookup){req(Double.doubleToRawLongBits(c.getFrequency())==Double.doubleToRawLongBits(-0.125),"callback mutation persisted");mutationChecks++;}
 }
 void corpus(){
   CellularSampler c=new CellularSampler();bind(c);
   double qnan=Double.longBitsToDouble(0x7ff8000012345678L),snan=Double.longBitsToDouble(0x7ff0000012345678L);
   double[] frequencies={0.125,1,-1,0.0,-0.0,Double.MIN_VALUE,Double.POSITIVE_INFINITY,Double.NEGATIVE_INFINITY,qnan};
   double[] jitters={0,1,-0.75,qnan};
   double[][] points={{0,-0.0,-0.0},{0.5,-0.5,1.5},{-0.5000000001,0.4999999999,-1.5},{-137.25,22.75,99.5},{12345.25,-23456.625,34567.125},{qnan,0.25,-0.0},{Double.POSITIVE_INFINITY,Double.NEGATIVE_INFINITY,0.5},{snan,-0.0,qnan}};
   long[] seeds={0,1,-1,Long.MIN_VALUE,Long.MAX_VALUE,999,20261228};
   for(DistanceFunction d:DistanceFunction.values())for(ReturnType r:ReturnType.values())
    for(int f=0;f<frequencies.length;f++)for(int j=0;j<jitters.length;j++)for(int p=0;p<points.length;p++){
      double[] v=points[p];long seed=seeds[(f+j+p)%seeds.length];boolean salt=(f+j+p)%2==0;
      one(c,d,r,frequencies[f],jitters[j],salt,seed,v[0],v[1],v[2],true,false);
      one(c,d,r,frequencies[f],jitters[j],salt,seed,v[0],v[1],v[2],true,true);
      // Public frequency-scaling entry on safe bounded finite products and nonfinite inputs;
      // exclude finite products close to int wrapping, which can make the original loops unbounded.
      if(f<=4){
        one(c,d,r,frequencies[f],jitters[j],salt,seed,v[0],v[1],v[2],false,false);
        one(c,d,r,frequencies[f],jitters[j],salt,seed,v[0],v[1],v[2],false,true);
      }
    }
   Random random=new Random(0x7721228L);
   for(int i=0;i<20000;i++){
     double x=random.nextDouble(-10000,10000),y=random.nextDouble(-200,200),z=random.nextDouble(-10000,10000);
     one(c,DistanceFunction.values()[i%4],ReturnType.values()[i%15],0.001+random.nextDouble(),random.nextDouble(-2,2),(i&1)==0,random.nextLong(),x,y,z,(i&2)==0,(i&4)==0);
   }
   // Explicit no-winner path (NaN jitter makes all candidate comparisons false) uses raw input center bits.
   double z=Double.longBitsToDouble(0x7ff8000012345678L);
   one(c,DistanceFunction.EuclideanSq,ReturnType.NoiseLookup,0.0,Double.NaN,false,999,-0.0,1.25,z,true,false);
   req(lastArgs.length==3&&lastArgs[1]==Double.doubleToRawLongBits(-0.0)&&lastArgs[2]==Double.doubleToRawLongBits(z),"original no-winner 2D defaults");noWinnerChecks++;
   one(c,DistanceFunction.EuclideanSq,ReturnType.NoiseLookup,Double.NaN,Double.NaN,false,999,-0.0,-1.25,z,true,true);
   req(lastArgs.length==4&&lastArgs[1]==Double.doubleToRawLongBits(-0.0)&&lastArgs[2]==Double.doubleToRawLongBits(-1.25)&&lastArgs[3]==Double.doubleToRawLongBits(z),"original no-winner 3D defaults");noWinnerChecks++;
   // Callback exception identity and state mutation preserved.
   throwing=true;
   for(boolean three:new boolean[]{false,true}){
      try{one(c,DistanceFunction.EuclideanSq,ReturnType.NoiseLookup,1,1,true,999,1.25,2.5,3.75,true,three);throw new AssertionError("callback exception lost");}
      catch(RuntimeException e){req(e==sentinel&&c.getFrequency()==-0.125,"callback failure identity/state");exceptions++;out(0x772E);}
   }
   throwing=false;
   for(boolean three:new boolean[]{false,true})for(boolean nullDistance:new boolean[]{false,true}){
      c.setDistanceFunction(nullDistance?null:DistanceFunction.EuclideanSq);c.setReturnType(nullDistance?ReturnType.Distance:null);c.setFrequency(1);c.setJitterModifier(1);
      try{if(three)c.getNoiseRaw(1,1.3,1.5,1.7);else c.getNoiseRaw(1,1.3,1.7);throw new AssertionError("native null exception lost");}
      catch(NullPointerException expected){exceptions++;out(nullDistance?0x772D:0x772F);}
   }
 }
 static void origin(Class<?> c,Path expected) throws Exception {
   if(!Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(expected.toRealPath()))throw new IllegalStateException("wrong class origin "+c.getName());
 }
 public static void main(String[] args)throws Exception{
   if(args.length!=3)throw new IllegalArgumentException("expected baseline/off/on exact addon exact adapter");
   Path addon=Path.of(args[1]),adapter=Path.of(args[2]);
   origin(CellularSampler.class,addon);origin(NoiseSampler.class,adapter);
   boolean active=false;
   if(!args[0].equals("baseline")){
      Class<?> c=Class.forName("com.dfsek.terra.addons.noise.samplers.noise.Stage772Permit");
      origin(c,addon);active=c.getField("ENABLED").getBoolean(null);
      if(active!=args[0].equals("on"))throw new IllegalStateException("guard mode mismatch");
   }
   Contract772 c=new Contract772();c.corpus();
   if(c.noWinnerChecks!=2||c.exceptions!=6||c.mutationChecks<100)throw new IllegalStateException("weak corpus");
   System.out.println("P121_STAGE772_CONTRACT_BITS cases="+c.cases+" callbacks="+c.callbacks+" mutationChecks="+c.mutationChecks+" exceptions="+c.exceptions+" noWinnerChecks="+c.noWinnerChecks+" digest="+HexFormat.of().formatHex(c.digest.digest()));
   System.out.println("P121_STAGE772_GUARD_CONTRACT enabled="+active+" nativeServer=false addonOrigin=true adapterOrigin=true");
   // Deliberately named test threads verify trace grammar only, never actual native witness.
   for(int w=0;w<2;w++){
     Thread t=new Thread(()->{
       CellularSampler s=new CellularSampler();s.setReturnType(ReturnType.CellValue);s.getNoiseRaw(999,1.25,2.5);s.setReturnType(ReturnType.Angle);s.getNoiseRaw(999,1.25,2.5);
     },"ComputeThreadPool-thread-"+w);t.start();t.join();
   }
 }
}
