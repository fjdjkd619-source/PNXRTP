package org.powernukkitx.level.generator;

import java.util.concurrent.ForkJoinWorkerThread;
import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.atomic.AtomicLongArray;

/** Diagnostic wrapper: no submission, scheduling, cancellation, priority or readiness decisions. */
public final class QueueOrder693 {
    private static final boolean FIFO=Boolean.getBoolean("pnxterra.stage693.fifo");
    private static final boolean TRACE=Boolean.getBoolean("pnxterra.stage693.trace");
    private static final int KINDS=12, MAX_ROWS=4096;
    private static final AtomicLongArray counts=new AtomicLongArray(KINDS), same=new AtomicLongArray(KINDS),
        reversed=new AtomicLongArray(KINDS), maxNs=new AtomicLongArray(KINDS), totalNs=new AtomicLongArray(KINDS);
    private static final ThreadLocal<Order> ORDER=ThreadLocal.withInitial(Order::new);
    private static final class Order { long submitted, greatestStarted; }
    public static boolean poolMode(boolean original) {
        if(original) throw new IllegalStateException("Stage693 expected native LIFO constructor");
        if(TRACE) System.out.println("P121_STAGE693_POOL fifo="+FIFO);
        return FIFO;
    }
    public static Runnable wrap(Runnable task,int stable) {
        if(!TRACE) return task;
        if(stable<-1||stable>10) throw new IllegalArgumentException("Stage693 stable state "+stable);
        final Thread submitter=Thread.currentThread();
        final Order order=ORDER.get();
        final long serial=++order.submitted;
        final long sent=System.nanoTime();
        return () -> {
            long wait=Math.max(0,System.nanoTime()-sent);
            int k=stable+1;
            Thread current=Thread.currentThread();
            boolean sameWorker=current==submitter && current instanceof ForkJoinWorkerThread;
            boolean inverse=false;
            if(sameWorker) {
                inverse=serial<order.greatestStarted;
                order.greatestStarted=Math.max(order.greatestStarted,serial);
                same.incrementAndGet(k);
                if(inverse) reversed.incrementAndGet(k);
            }
            totalNs.addAndGet(k,wait);
            long prior=maxNs.get(k);
            while(wait>prior&&!maxNs.compareAndSet(k,prior,wait)) prior=maxNs.get(k);
            long n=counts.incrementAndGet(k);
            // Each active lighting-entry and scheduler-entry through the actual execute boundary.
            // Cap diagnostic volume, fail closed for movement proof if cap exceeded.
            if((stable==8&&n<=MAX_ROWS)||(stable==-1&&n%16==0&&n<=16L*MAX_ROWS)) {
                boolean actualFifo=current instanceof ForkJoinWorkerThread w && w.getPool().getAsyncMode();
                System.out.println("P121_STAGE693_ENTRY stable="+stable+" seq="+n+" waitNs="+wait+
                    " sameWorker="+sameWorker+" inverted="+inverse+" worker="+(current instanceof ForkJoinWorkerThread)+
                    " fifo="+actualFifo+" atMs="+System.currentTimeMillis());
            }
            task.run();
        };
    }
    /** Existing compute pool shutdownNow completed; do not wait or affect native shutdown. */
    public static void reportClosed(ForkJoinPool pool){
        if(!TRACE) return;
        boolean shutdown=pool.isShutdown(), quiescent=pool.isQuiescent();
        System.out.println("P121_STAGE693_CLOSE shutdown="+shutdown+" quiescent="+quiescent+" fifo="+pool.getAsyncMode());
        if(!shutdown||!quiescent) return;
        report();System.out.flush();
    }
    private static void report(){
        for(int k=0;k<KINDS;k++) if(counts.get(k)>0) System.out.println("P121_STAGE693_SUMMARY stable="+(k-1)+
            " starts="+counts.get(k)+" sameWorker="+same.get(k)+" inverted="+reversed.get(k)+
            " maxNs="+maxNs.get(k)+" totalNs="+totalNs.get(k));
    }
}
