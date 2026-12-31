package org.powernukkitx.terra.crosschunk.bounds;
import java.util.concurrent.*;import java.util.*;
public final class ParallelBoundedMemoContracts{
 public static void main(String[] args)throws Exception{
  var m=new ParallelBoundedMemo<Integer,Set<Integer>>(2,"fixture");var pool=Executors.newFixedThreadPool(2);
  try{
   CountDownLatch both=new CountDownLatch(2),release=new CountDownLatch(1);
   var a=pool.submit(()->m.getOrCompute(1,()->{both.countDown();await(release);return Set.of(1);}));
   var b=pool.submit(()->m.getOrCompute(2,()->{both.countDown();await(release);return Set.of(2);}));
   if(!both.await(5,TimeUnit.SECONDS))throw new AssertionError("miss serialized");release.countDown();
   if(!a.get().equals(Set.of(1))||!b.get().equals(Set.of(2))||m.peakDistinct()!=2||m.active()!=0)throw new AssertionError();
   if(m.getOrCompute(3,()->Set.of(3)).size()!=1||m.size()!=2)throw new AssertionError("cap");
   try{m.getOrCompute(4,()->{throw new IllegalArgumentException("fixture");});throw new AssertionError();}catch(IllegalArgumentException expected){}
   if(m.active()!=0||m.size()!=2)throw new AssertionError("leaked active");
   var d=new ParallelBoundedMemo<Integer,Set<Integer>>(4,"duplicate");var latch=new CountDownLatch(2);var open=new CountDownLatch(1);
   var x=pool.submit(()->d.getOrCompute(7,()->{latch.countDown();await(open);return Set.of(7);}));
   var y=pool.submit(()->d.getOrCompute(7,()->{latch.countDown();await(open);return Set.of(8);}));
   if(!latch.await(5,TimeUnit.SECONDS))throw new AssertionError("duplicate serialized");open.countDown();
   int rejected=0;for(var f:List.of(x,y))try{f.get();}catch(ExecutionException e){if(!(e.getCause() instanceof IllegalStateException))throw e;rejected++;}
   if(rejected!=1||d.active()!=0||d.size()!=1)throw new AssertionError("duplicate check");
   System.out.println("P121_PARALLEL_SPARSE_CONTRACT_PASS");
  }finally{pool.shutdownNow();}
 }
 private static void await(CountDownLatch l){try{if(!l.await(5,TimeUnit.SECONDS))throw new AssertionError("latch");}catch(InterruptedException e){Thread.currentThread().interrupt();throw new IllegalStateException(e);}}
}
