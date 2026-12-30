package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.util.concurrent.*;

/** Actual hierarchical admission invariants. Parent remains visible globally;
 * child checks live headroom and cap rather than reserving the same bytes twice. */
public final class RecoveryEnvelopeBorrowWitness {
    static final long M=1024L*1024L;
    public static void main(String[] args)throws Exception{
        long initial=JournalHeapBudget.reservedBytesForTest();
        try(var gate=JournalMaintenanceGate.acquire();var parent=JournalHeapBudget.reserve(64*M)){
            require(JournalHeapBudget.reservedBytesForTest()==initial+64*M,"parent reserved");
            try(var scope=JournalHeapBudget.borrowRecoveryEnvelopeForTest(parent)){
                var child=JournalHeapBudget.reserve(40*M);
                require(JournalHeapBudget.reservedBytesForTest()==initial+64*M,"child counted twice");
                try{JournalHeapBudget.reserve(25*M);throw new AssertionError("borrow exceeded parent cap");}catch(IOException expected){}
                try{parent.close();throw new AssertionError("parent closed early");}catch(IllegalStateException expected){}
                var gateWorker=new CountDownLatch(1);
                var release=new CountDownLatch(1);
                var worker=new FutureTask<Void>(()->{
                    try(var unrelated=JournalHeapBudget.reserve(4*M)){
                        gateWorker.countDown();release.await();
                    }
                    return null;
                });new Thread(worker).start();
                require(gateWorker.await(5,TimeUnit.SECONDS),"worker not admitted");
                require(JournalHeapBudget.reservedBytesForTest()==initial+68*M,"foreign thread borrowed parent");
                release.countDown();worker.get(5,TimeUnit.SECONDS);
                child.close();child.close();
                try(var reused=JournalHeapBudget.reserve(63*M)){require(JournalHeapBudget.reservedBytesForTest()==initial+64*M,"closed child not released");}
            }
        }
        require(JournalHeapBudget.reservedBytesForTest()==initial,"parent leak");
        System.out.println("RECOVERY_ENVELOPE_BORROW_PASS parentGlobal=1 childNoDoubleCount=1 overCapRefusal=1 threadIsolation=1 parentEarlyRefusal=1 noLeak=1");
    }
    static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
}
