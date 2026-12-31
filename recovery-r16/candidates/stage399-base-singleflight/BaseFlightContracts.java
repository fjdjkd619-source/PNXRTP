package org.powernukkitx.terra;
import java.util.concurrent.*;
public final class BaseFlightContracts{
 static void must(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  var g=new BaseTerrainBuildGate();long a=((long)-7<<32)^9L,b=((long)7<<32)^9L;
  var pool=Executors.newSingleThreadExecutor(r->new Thread(r,"ComputeThreadPool-contract"));var latch=new CountDownLatch(1);
  Future<Boolean> f;
  try(var p=g.acquire(a)){must(p.held&&!p.waited);
   f=pool.submit(()->{latch.countDown();try(var q=g.acquire(a)){q.reused();return q.held&&q.waited;}});
   must(latch.await(1,TimeUnit.SECONDS));Thread.sleep(50);
   try(var q=g.acquire(b)){must(q.held&&!q.waited);}
  }
  must(f.get(2,TimeUnit.SECONDS));must(g.active()==0);
  try(var p=g.acquire(a)){
   var timed=pool.submit(()->{try(var q=g.acquire(a)){return !q.held&&q.waited;}});
   must(timed.get(2,TimeUnit.SECONDS));must(g.active()==1);
  }
  pool.shutdown();must(pool.awaitTermination(2,TimeUnit.SECONDS));must(g.active()==0);
  System.out.println("BASE_FLIGHT_CONTRACT_PASS exactKey=true concurrentDifferentKey=true timeoutFallback=true noSlotLeak=true");
 }
}
