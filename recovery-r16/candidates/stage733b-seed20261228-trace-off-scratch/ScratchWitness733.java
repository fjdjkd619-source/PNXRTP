package org.powernukkitx.terra.probe;

import java.lang.reflect.Field;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

/** Two bounded worker reads, only after both clients finish measured motion/drain.
 * No acquisition/generation invocation, no gameplay state changes, no timed counter.
 * ThreadLocal.get may initialise an empty OFF frame after timing; it cannot create
 * a 3-double scratch array. A positive ON slot is written only by real evaluate().
 */
public final class ScratchWitness733 {
 private ScratchWitness733(){}
 private static Field f(Class<?> c,String n)throws Exception{Field x=c.getDeclaredField(n);x.setAccessible(true);return x;}
 private static void req(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 public static void submit(ForkJoinPool pool,ClassLoader cl,Path expectedAdapter,boolean on,String phase)throws Exception{
  req(pool.getParallelism()==2,"expected native compute pool unchanged");
  req(Set.of("fresh","cold").contains(phase),"phase");
  Class<?> h=Class.forName("com.dfsek.paralithic.util.ExpressionScratch711",false,cl);
  req(h.getClassLoader()==cl&&Path.of(h.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(expectedAdapter.toRealPath()),"actual helper adapter origin");
  req((boolean)h.getMethod("enabled").invoke(null)==on&&!(boolean)h.getMethod("trace").invoke(null),"actual scratch flag/trace");
  ThreadLocal<?> frames=(ThreadLocal<?>)f(h,"FRAMES").get(null);
  var arrived=new CountDownLatch(2);var left=new AtomicInteger(2);var errors=new AtomicInteger();
  Set<String> names=ConcurrentHashMap.newKeySet();
  System.out.printf("P121_STAGE733_SCRATCH_MODE phase=%s mode=%s trace=false parentHelper=true atMs=%d%n",phase,on,System.currentTimeMillis());
  for(int i=0;i<2;i++)pool.execute(()->{
   try{
    String thread=Thread.currentThread().getName();
    req(thread.startsWith("ComputeThreadPool-thread-")&&Thread.currentThread() instanceof ForkJoinWorkerThread w&&w.getPool()==pool,"actual compute worker");
    req(names.add(thread),"distinct compute worker");
    arrived.countDown();
    req(arrived.await(3,TimeUnit.SECONDS),"both workers must respond");
    Object frame=frames.get();Class<?> c=frame.getClass();
    req(c.getName().equals("com.dfsek.paralithic.util.ExpressionScratch711$Frames")&&c.getClassLoader()==cl,"exact frame class identity");
    int depth=f(c,"depth").getInt(frame),max=f(c,"maxDepth").getInt(frame);
    req(depth==0&&max==0,"trace-off idle boundary");
    for(String counter:List.of("calls","eligible","used","allocated","overflow","unknown"))req(f(c,counter).getLong(frame)==0,"trace counter not zero");
    double[][] a=(double[][])f(c,"arrays").get(frame);
    req(a.length==64,"bounded frame capacity");
    Set<double[]> identities=Collections.newSetFromMap(new IdentityHashMap<>());int slots=0;boolean empty=false;
    for(double[] row:a){if(row==null){empty=true;continue;}req(!empty&&row.length==3&&identities.add(row),"contiguous unique exact scratch frames");slots++;}
    req(on?slots>=2:slots==0,"actual trace-off nested path not observed");
    System.out.printf("P121_STAGE733_SCRATCH_WORKER phase=%s thread=%s slots=%d depth=%d traceCountersZero=true atMs=%d%n",phase,thread,slots,depth,System.currentTimeMillis());
   }catch(Exception|LinkageError failure){
    errors.incrementAndGet();System.out.printf("P121_STAGE733_WITNESS_ERROR phase=%s type=%s%n",phase,failure.getClass().getSimpleName());
   }finally{
    if(left.decrementAndGet()==0)System.out.printf("P121_STAGE733_WITNESS_DONE phase=%s count=%d valid=%s atMs=%d%n",phase,names.size(),errors.get()==0&&names.size()==2,System.currentTimeMillis());
   }
  });
 }
}
