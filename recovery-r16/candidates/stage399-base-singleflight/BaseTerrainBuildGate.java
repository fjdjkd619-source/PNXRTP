package org.powernukkitx.terra;
import java.util.concurrent.*;import java.util.concurrent.atomic.AtomicLong;import java.util.concurrent.locks.ReentrantLock;
/** Per-generator, exact signed coordinate only. Pure detached/native base work
 * is never run under a global map lock. A waiter on a compute worker may wait
 * at most 250ms; non-compute and interrupted callers use the original duplicate
 * fallback. No scheduler/future dependency, no cached mutable chunks. */
final class BaseTerrainBuildGate {
 private static final class Slot { final ReentrantLock lock=new ReentrantLock();int refs; }
 private final ConcurrentHashMap<Long,Slot> slots=new ConcurrentHashMap<>();
 private final AtomicLong attempts=new AtomicLong(),contended=new AtomicLong(),acquired=new AtomicLong(),fallback=new AtomicLong(),reuses=new AtomicLong();
 final class Permit implements AutoCloseable{
  final long key;final Slot slot;final boolean held,waited;boolean closed;
  Permit(long k,Slot s,boolean h,boolean w){key=k;slot=s;held=h;waited=w;}
  void reused(){if(waited&&held){long n=reuses.incrementAndGet();if(n==1||(n&31)==0)log();}}
  public void close(){if(closed)return;closed=true;if(held)slot.lock.unlock();slots.compute(key,(k,s)->{if(s!=slot||s.refs<=0)throw new IllegalStateException("base flight ref identity");return --s.refs==0?null:s;});}
 }
 Permit acquire(long key){
  Slot slot=slots.compute(key,(k,s)->{if(s==null)s=new Slot();s.refs++;return s;});
  attempts.incrementAndGet();boolean held=slot.lock.tryLock(),waited=false;
  if(!held){
   waited=true;long n=contended.incrementAndGet();
   if(Thread.currentThread().getName().startsWith("ComputeThreadPool-")&&!Thread.currentThread().isInterrupted()){
    try{held=slot.lock.tryLock(250,TimeUnit.MILLISECONDS);}catch(InterruptedException e){Thread.currentThread().interrupt();}
   }
   if(held)acquired.incrementAndGet();else fallback.incrementAndGet();
   if(n==1||(n&31)==0)log();
  }
  return new Permit(key,slot,held,waited);
 }
 void log(){System.out.printf("P121_BASE_FLIGHT attempts=%d contention=%d acquired=%d fallback=%d reused=%d active=%d%n",attempts.get(),contended.get(),acquired.get(),fallback.get(),reuses.get(),slots.size());}
 int active(){return slots.size();}
}
