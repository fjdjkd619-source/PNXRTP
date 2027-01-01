package org.powernukkitx.level.generator;

import java.nio.charset.StandardCharsets;
import java.util.Objects;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Fixture-only control lane for the existing native runScheduler runnable.
 * Native schedulerRunning CAS, schedulerRequested loop, dependencies, request
 * ownership and worker dispatch are untouched. Never executes inline.
 */
public final class ReadyControl {
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.readyControl");
    static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.readyControlTrace");
    static final int CAPACITY=8;
    private static final ThreadLocal<ForkJoinPool> CURRENT=new ThreadLocal<>();
    private static final AtomicLong SEQUENCE=new AtomicLong();
    private static final AtomicLong ROWS=new AtomicLong();
    private static final AtomicLong EMITTED=new AtomicLong();
    private static final ThreadPoolExecutor CONTROL=create();
    private ReadyControl(){}
    static ThreadPoolExecutor create(){
        ThreadPoolExecutor lane=new ThreadPoolExecutor(1,1,1L,TimeUnit.SECONDS,
                new ArrayBlockingQueue<>(CAPACITY),r->{
                    Thread t=new Thread(r,"R16-fixture-ready-control");
                    t.setDaemon(true);
                    return t;
                },new ThreadPoolExecutor.AbortPolicy());
        lane.allowCoreThreadTimeOut(true);
        return lane;
    }
    public static boolean generationWorker(boolean nativeWorker,ForkJoinPool pool){
        return nativeWorker||CURRENT.get()==pool;
    }
    public static void execute(ForkJoinPool pool,Runnable nativeScheduler){
        dispatch(pool,nativeScheduler,CONTROL,ENABLED,TRACE);
    }
    // Same helper in actual fixture and deterministic contract.
    static void dispatch(ForkJoinPool pool,Runnable nativeScheduler,ThreadPoolExecutor lane,boolean enabled,boolean trace){
        Objects.requireNonNull(pool);Objects.requireNonNull(nativeScheduler);
        if(!enabled&&!trace){pool.execute(nativeScheduler);return;}
        long id=trace?SEQUENCE.incrementAndGet():0L;
        long submitted=trace?System.nanoTime():0L;
        long submitter=trace?Thread.currentThread().threadId():0L;
        if(enabled){
            try{
                lane.execute(()->run(pool,nativeScheduler,true,"control",trace,id,submitted,submitter));
                return;
            }catch(RejectedExecutionException fullOrClosed){
                // AbortPolicy means no acceptance. The original submit below may
                // throw as before; native schedule resets schedulerRunning on rejection.
                pool.execute(()->run(pool,nativeScheduler,false,"fallback",trace,id,submitted,submitter));
                return;
            }
        }
        pool.execute(()->run(pool,nativeScheduler,false,"native",trace,id,submitted,submitter));
    }
    private static void run(ForkJoinPool pool,Runnable nativeScheduler,boolean control,String lane,
                            boolean trace,long id,long submitted,long submitter){
        if(control)CURRENT.set(pool);
        long started=trace?System.nanoTime():0L;
        try{
            nativeScheduler.run();
        }finally{
            long ended=trace?System.nanoTime():0L;
            boolean marker=CURRENT.get()==pool;
            boolean nativeWorker=Thread.currentThread() instanceof ForkJoinWorkerThread w&&w.getPool()==pool;
            if(control)CURRENT.remove();
            if(trace){
                long n=ROWS.incrementAndGet();
                if(n<=32||(n&7L)==0){
                    String row="P121_READY_CONTROL n="+n+" id="+id+" lane="+lane+" submitter="+submitter+
                            " worker="+Thread.currentThread().threadId()+" beginNs="+started+" waitNs="+(started-submitted)+
                            " runNs="+(ended-started)+" marker="+marker+" nativeWorker="+nativeWorker+"\n";
                    long out=EMITTED.incrementAndGet();
                    if(out<=4096){byte[] b=row.getBytes(StandardCharsets.UTF_8);System.out.write(b,0,b.length);}
                    else if(out==4097)System.out.println("P121_READY_CONTROL_CAPPED");
                }
            }
        }
    }
}
