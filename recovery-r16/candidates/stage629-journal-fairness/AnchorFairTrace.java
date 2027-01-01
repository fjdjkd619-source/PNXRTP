package org.powernukkitx.terra.crosschunk.journal;

import java.nio.charset.StandardCharsets;

/** Test-only journal fairness/refresh counters emitted outside acquired locks. */
public final class AnchorFairTrace {
    public static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.journalFair");
    public static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.journalFairTrace");
    private static final ThreadLocal<Trace> stats=ThreadLocal.withInitial(Trace::new);
    private AnchorFairTrace(){}
    public static void record(int rows,int positive,int queued,int over10,int over100,long wait,long hold,long maxWait,long maxHold){
        if(!TRACE)return;
        var t=stats.get();
        t.refreshes++;t.rows+=rows;t.positive+=positive;t.queued+=queued;t.over10+=over10;t.over100+=over100;
        t.wait+=wait;t.hold+=hold;t.maxWait=Math.max(t.maxWait,maxWait);t.maxHold=Math.max(t.maxHold,maxHold);
        if(t.refreshes<=4||t.refreshes%64==0){
            String line="P121_ANCHOR_FAIR_SAMPLE n="+t.refreshes+" fair="+ENABLED+" rows="+t.rows+
                " positive="+t.positive+" queued="+t.queued+" over10="+t.over10+" over100="+t.over100+
                " waitNs="+t.wait+" holdNs="+t.hold+" maxWaitNs="+t.maxWait+" maxHoldNs="+t.maxHold+" tid="+Thread.currentThread().threadId()+"\n";
            System.out.writeBytes(line.getBytes(StandardCharsets.UTF_8));
        }
    }
    private static final class Trace {
        long refreshes,rows,positive,queued,over10,over100,wait,hold,maxWait,maxHold;
    }
}
