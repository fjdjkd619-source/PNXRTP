package org.powernukkitx.terra.crosschunk.bounds;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
public final class FastSparseTargetContracts {
 record Key(long seed,int x,int z){}
 static Set<Integer> answer(Key k){return Collections.unmodifiableSet(new TreeSet<>(Arrays.asList(k.x(),k.z(),(int)k.seed())));}
 public static void main(String[] args)throws Exception{
  var c=new FastSparseTargetCache<Key,Set<Integer>>(64);
  var first=new Key(999,-3,7);AtomicInteger calls=new AtomicInteger(),active=new AtomicInteger();
  try(var exec=Executors.newFixedThreadPool(8)){
   CountDownLatch go=new CountDownLatch(1);List<Future<Set<Integer>>> futures=new ArrayList<>();
   for(int i=0;i<8;i++)futures.add(exec.submit(()->{go.await();return c.getOrCompute(first,()->{calls.incrementAndGet();try{Thread.sleep(30);}catch(InterruptedException x){throw new RuntimeException(x);}return answer(first);});}));
   go.countDown();Set<Integer> ref=futures.getFirst().get();for(var f:futures)if(f.get()!=ref)throw new AssertionError("duplicate in-flight result");if(calls.get()!=1)throw new AssertionError("duplicate miss");
   List<Future<?>> tasks=new ArrayList<>();for(int lane=0;lane<8;lane++){int d=lane;tasks.add(exec.submit(()->{var rng=new Random(d);for(int i=0;i<5000;i++){
    Key k=new Key(rng.nextBoolean()?999:20261228,rng.nextInt(200)-100,rng.nextInt(200)-100);
    var r=c.getIfPresent(k);if(r==null)r=c.getOrCompute(k,()->{if(active.incrementAndGet()!=1)throw new AssertionError("provider not serialized");try{return answer(k);}finally{active.decrementAndGet();}});
    if(!r.equals(answer(k)))throw new AssertionError("different closure proxy");
   }}));}for(var f:tasks)f.get();
  }
  if(c.size()>64)throw new AssertionError("size");
  System.out.println("P121_SPARSE_FAST_CONTRACTS checks=40008 capacity="+c.size());
 }
}
