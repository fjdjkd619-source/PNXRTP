package org.powernukkitx.level.generator;

import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.function.BooleanSupplier;

/** Actual executor admission, marker identity, bounded rejection fallback and lifecycle. */
public final class ReadyControlContracts {
    static void req(boolean value,String why){if(!value)throw new AssertionError(why);}
    static void await(CountDownLatch latch)throws Exception{req(latch.await(10,TimeUnit.SECONDS),"timeout");}
    static void waitUntil(BooleanSupplier p)throws Exception{
        long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(10);
        while(!p.getAsBoolean()&&System.nanoTime()<deadline)Thread.sleep(10);
        req(p.getAsBoolean(),"deadline");
    }
    public static void main(String[] args)throws Exception{
        ForkJoinPool nativePool=new ForkJoinPool(2),foreign=new ForkJoinPool(1);
        ThreadPoolExecutor lane=ReadyControl.create();
        CountDownLatch blocked=new CountDownLatch(1),release=new CountDownLatch(1),done=new CountDownLatch(10);
        AtomicInteger control=new AtomicInteger(),running=new AtomicInteger(),maximum=new AtomicInteger(),fallback=new AtomicInteger();
        AtomicReference<Throwable> fail=new AtomicReference<>();
        long caller=Thread.currentThread().threadId();
        Runnable task=()->{
            try{
                req(Thread.currentThread().threadId()!=caller,"no inline");
                if(ReadyControl.generationWorker(false,nativePool)){
                    req(!ReadyControl.generationWorker(false,foreign),"foreign native pool marker");
                    int n=running.incrementAndGet();maximum.accumulateAndGet(n,Math::max);
                    try{
                        req(Thread.currentThread().isDaemon(),"control daemon");
                        if(control.incrementAndGet()==1){blocked.countDown();await(release);}
                    }finally{running.decrementAndGet();}
                }else{
                    req(Thread.currentThread() instanceof ForkJoinWorkerThread w&&w.getPool()==nativePool,"native fallback");
                    fallback.incrementAndGet();
                }
            }catch(Throwable failure){fail.compareAndSet(null,failure);}
            finally{done.countDown();}
        };
        try{
            ReadyControl.dispatch(nativePool,task,lane,true,false);
            await(blocked);
            // Real simultaneous submissions target one occupied lane; the queue
            // capacity admits exactly eight, every further call uses native pool.
            CountDownLatch go=new CountDownLatch(1),submitted=new CountDownLatch(9);
            for(int i=0;i<9;i++){
                Thread t=new Thread(()->{
                    try{await(go);ReadyControl.dispatch(nativePool,task,lane,true,false);}
                    catch(Throwable failure){fail.compareAndSet(null,failure);}
                    finally{submitted.countDown();}
                });
                t.start();
            }
            go.countDown();await(submitted);
            req(lane.getQueue().size()==ReadyControl.CAPACITY,"bounded queue");
            release.countDown();await(done);
            req(fail.get()==null,"worker assertions "+fail.get());
            req(control.get()==9&&fallback.get()==1&&maximum.get()==1,"exactly once and one active control");
            waitUntil(()->lane.getPoolSize()==0);
            CountDownLatch off=new CountDownLatch(1);
            ReadyControl.dispatch(nativePool,()->{
                try{
                    req(!ReadyControl.generationWorker(false,nativePool),"off marker absent");
                    req(Thread.currentThread() instanceof ForkJoinWorkerThread w&&w.getPool()==nativePool,"off original pool");
                }catch(Throwable failure){fail.compareAndSet(null,failure);}
                finally{off.countDown();}
            },lane,false,false);
            await(off);
            lane.shutdown();req(lane.awaitTermination(10,TimeUnit.SECONDS),"close");
            CountDownLatch closedFallback=new CountDownLatch(1);
            ReadyControl.dispatch(nativePool,closedFallback::countDown,lane,true,false);await(closedFallback);
            req(fail.get()==null,"off assertions "+fail.get());
            nativePool.shutdown();req(nativePool.awaitTermination(10,TimeUnit.SECONDS),"native close");
            boolean rejected=false;try{ReadyControl.dispatch(nativePool,()->{},lane,true,false);}
            catch(RejectedExecutionException expected){rejected=true;}
            req(rejected,"original rejection propagates to native caller");
            System.out.println("P121_READY_CONTROL_CONTRACT pass=true admitted=9 fallback=1 closeFallback=1 nativeRejected=true idle=true marker=true");
        }finally{
            release.countDown();lane.shutdownNow();nativePool.shutdownNow();foreign.shutdownNow();
        }
    }
}
