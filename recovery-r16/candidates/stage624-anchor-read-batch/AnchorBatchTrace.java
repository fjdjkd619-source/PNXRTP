package org.powernukkitx.terra.crosschunk.journal;

import java.nio.charset.StandardCharsets;

/** Test-only journal refresh counters, emitted outside all acquired locks. */
public final class AnchorBatchTrace {
    public static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.anchorBatch");
    public static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.anchorBatchTrace");
    public static final int CAP=8;
    private static final ThreadLocal<Trace> stats=ThreadLocal.withInitial(Trace::new);
    private AnchorBatchTrace(){}
    public static void record(int rows,int locks,int positive,int maxGroup,int queueCuts,int timeCuts,long wait,long hold,long maxHold){
        if(!TRACE)return;
        var t=stats.get();
        boolean firstGroup=t.maxGroup<=1&&maxGroup>1;
        t.refreshes++;t.rows+=rows;t.locks+=locks;t.positive+=positive;t.maxGroup=Math.max(t.maxGroup,maxGroup);
        t.queueCuts+=queueCuts;t.timeCuts+=timeCuts;t.wait+=wait;t.hold+=hold;t.maxHold=Math.max(t.maxHold,maxHold);
        if(t.refreshes<=4||t.refreshes%64==0||firstGroup){
            String line="P121_ANCHOR_BATCH_SAMPLE n="+t.refreshes+" enabled="+ENABLED+" rows="+t.rows+" locks="+t.locks+
                " positive="+t.positive+" maxGroup="+t.maxGroup+" queueCuts="+t.queueCuts+" timeCuts="+t.timeCuts+
                " waitNs="+t.wait+" holdNs="+t.hold+" maxHoldNs="+t.maxHold+" tid="+Thread.currentThread().threadId()+"\n";
            System.out.writeBytes(line.getBytes(StandardCharsets.UTF_8));
        }
    }
    private static final class Trace {
        long refreshes,rows,locks,positive,queueCuts,timeCuts,wait,hold,maxHold;
        int maxGroup;
    }
}
