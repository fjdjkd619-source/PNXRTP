package com.dfsek.terra.addons.biome.extrusion;
import java.lang.reflect.Field;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import com.dfsek.terra.addons.biome.extrusion.extrusions.ReplaceExtrusion;
import com.dfsek.terra.api.util.ConstantRange;
import com.dfsek.terra.api.util.Range;

/** Bounded, local-fixture-only observer. NEVER returns a biome or changes the original loop. */
public final class RangeEnvelope744 {
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.stage744.rangeDiagnostic")&&fixture();
 private static final int STRIDE=4096, START_MAX=8, MOVE_MAX=512;
 private static final long POLL_NS=250_000_000L, MOVE_NS=500_000_000L;
 private static final ThreadLocal<State> STATES=ThreadLocal.withInitial(State::new);
 private static final class State { long calls, nextPollNs, nextMoveNs; int startupSamples, movingSamples; boolean moving; }
 public record Sample(long ordinal, int index, String thread, String stage, long startMs, int y, int count,
                      int active, int min, int max, String bounds, Object before) {}
 private static boolean fixture() {
  try {
   Path r=Path.of(".").toRealPath();
   if(r.getParent()==null||!r.getParent().getFileName().toString().equals("build705")||
      !(r.getFileName().toString().equals("paired-on")||r.getFileName().toString().equals("paired-off")))return false;
   Path m=r.resolve(".stage744-envelope");
   Path c=r.resolve(".pnxterra-stage695-cloud-test");
   return Files.isRegularFile(m,LinkOption.NOFOLLOW_LINKS)&&Files.isRegularFile(c,LinkOption.NOFOLLOW_LINKS)&&
          Files.readString(m).equals("P121-STAGE744-RANGE-DIAGNOSTIC-v1\n"+r+"\n")&&
          Files.readString(c).equals("PNXRTP-STAGE695-CLOUD-TEST-v1\n"+r+"\n");
  } catch(Exception e){return false;}
 }
 private static boolean exact(Class<?> c,String pin) {
  try(var i=c.getResourceAsStream("/"+c.getName().replace('.','/')+".class")){
   return i!=null&&HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(i.readAllBytes())).equals(pin);
  }catch(Exception e){return false;}
 }
 private static Field pinRange(){
  if(!ENABLED)return null;
  try {
   if(!exact(ReplaceExtrusion.class,"3c639f18b11053d3ea7ad4486a829e7f773495e2ff6955aea11c94f3d2c2dd07")||
      !exact(ConstantRange.class,"833df7a75fba253b8287ac07d2658bf9395bc5b7bca1f754162e53eecffdb256")||
      !exact(Range.class,"b56cec7f22a2f8880162fec7e695eae281d780796647482d3d936d56ecb36415"))return null;
   Field f=ReplaceExtrusion.class.getDeclaredField("range");
   if(f.getType()!=Range.class||!java.lang.reflect.Modifier.isPrivate(f.getModifiers())||
      !java.lang.reflect.Modifier.isFinal(f.getModifiers())||!f.trySetAccessible())return null;
   return f;
  }catch(Exception e){return null;}
 }
 private static final Field RANGE=pinRange();
 /** Snap only actual current configuration; bounds are never reused for subsequent calls.
  * Original loop always executes, including every range/predicate/noise check in its order. */
 public static Sample begin(List<?> list,Object before,int y){
  if(!ENABLED)return null;
  String thread=Thread.currentThread().getName();
  if(!thread.equals("ComputeThreadPool-thread-0")&&!thread.equals("ComputeThreadPool-thread-1"))return null;
  State s=STATES.get();
  if(s.moving&&s.movingSamples>=MOVE_MAX)return null;
  long ord=++s.calls;
  if((ord-1)%STRIDE!=0)return null;
  // No filesystem or clock access outside coarse call cadence. Poll at most 4/s
  // per actual worker until existing native driver arms real movement.
  long now=System.nanoTime();
  if(!s.moving&&(s.nextPollNs==0||now-s.nextPollNs>=0)){
   s.nextPollNs=now+POLL_NS;
   try {
    Path m=Path.of(".begin-native-motion");
    if(Files.isRegularFile(m,LinkOption.NOFOLLOW_LINKS)&&
       Files.readString(m).equals("ordinary native survival steps; no teleport\n")){
     s.moving=true;
     s.nextMoveNs=now;
    }
   }catch(Exception ignored){}
  }
  // Separate bounded budgets: startup cannot consume moving quota. Wall
  // pacing gives ~2 samples/s/worker rather than exhausting during first
  // movement burst, so walk AND sprint retain a sample opportunity.
  final int i; final String stage;
  if(s.moving){
   if(s.movingSamples>=MOVE_MAX||now-s.nextMoveNs<0)return null;
   s.nextMoveNs=now+MOVE_NS;i=++s.movingSamples;stage="moving";
  }else{
   if(s.startupSamples>=START_MAX)return null;
   i=++s.startupSamples;stage="startup";
  }
  try {
   if(RANGE==null||list==null||list.getClass()!=ArrayList.class||list.isEmpty()||list.size()>64){
    System.out.println("P121_STAGE744_REFUSE thread="+thread+" stage="+stage+" sample="+i+" ord="+ord+" reason=unsupported-list-or-pin");
    return null;
   }
   int count=list.size(),active=0,min=Integer.MAX_VALUE,max=Integer.MIN_VALUE;
   StringBuilder b=new StringBuilder();
   for(int q=0;q<count;q++){
    Object e=list.get(q);
    if(e==null||e.getClass()!=ReplaceExtrusion.class){
     System.out.println("P121_STAGE744_REFUSE thread="+thread+" stage="+stage+" sample="+i+" ord="+ord+" reason=unknown-extrusion");
     return null;
    }
    Object rr=RANGE.get(e);
    if(rr==null||rr.getClass()!=ConstantRange.class){
     System.out.println("P121_STAGE744_REFUSE thread="+thread+" stage="+stage+" sample="+i+" ord="+ord+" reason=unknown-range");
     return null;
    }
    Range r=(Range)rr;
    int lo=r.getMin(),hi=r.getMax();
    boolean inside=r.isInRange(y);
    if(inside!=(y>=lo&&y<hi)){
     System.out.println("P121_STAGE744_REFUSE thread="+thread+" stage="+stage+" sample="+i+" ord="+ord+" reason=range-changed-during-observation");
     return null;
    }
    if(q>0)b.append(';');
    b.append(lo).append(',').append(hi);
    min=Math.min(min,lo);max=Math.max(max,hi);if(inside)active++;
   }
   if(list.size()!=count){
    System.out.println("P121_STAGE744_REFUSE thread="+thread+" stage="+stage+" sample="+i+" ord="+ord+" reason=list-changed-during-observation");
    return null;
   }
   return new Sample(ord,i,thread,stage,System.currentTimeMillis(),y,count,active,min,max,b.toString(),before);
  }catch(Exception e){
   System.out.println("P121_STAGE744_REFUSE thread="+thread+" stage="+stage+" sample="+i+" ord="+ord+" reason=observation-exception");
   return null;
  }
 }
 public static void end(Sample s,Object after){
  if(s==null)return;
  boolean same=s.before()==after;
  System.out.println("P121_STAGE744_RANGE thread="+s.thread()+" stage="+s.stage()+" sample="+s.index()+" ord="+s.ordinal()+
    " atMs="+s.startMs()+" y="+s.y()+" count="+s.count()+" active="+s.active()+" min="+s.min()+" max="+s.max()+
    " bounds="+s.bounds()+" same="+same);
 }
}
