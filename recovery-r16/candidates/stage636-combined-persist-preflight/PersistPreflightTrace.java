package org.powernukkitx.terra.crosschunk.journal;

import java.nio.charset.StandardCharsets;

/** Scope only the actual owner persistence preflight; never retain an index result. */
public final class PersistPreflightTrace {
    public static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.combinedPersistPreflight");
    public static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.combinedPersistPreflightTrace");
    private static final ThreadLocal<Scope> LOCAL=new ThreadLocal<>();
    private static final ThreadLocal<Stats> STATS=ThreadLocal.withInitial(Stats::new);
    private PersistPreflightTrace(){}
    public static Scope begin(){
        if(!TRACE)return null;
        if(LOCAL.get()!=null)throw new IllegalStateException("nested persist preflight trace");
        Scope s=new Scope();LOCAL.set(s);return s;
    }
    static long beforeLock(){return !TRACE||LOCAL.get()==null?0:System.nanoTime();}
    static long acquired(long before){return before==0?0:System.nanoTime();}
    static void digest(){if(!TRACE)return;Scope s=LOCAL.get();if(s!=null)s.digests++;}
    static void ack(){if(!TRACE)return;Scope s=LOCAL.get();if(s!=null)s.acks++;}
    static void afterUnlock(long before,long entered,long released){
        if(!TRACE||before==0)return;
        Scope s=LOCAL.get();
        if(s==null)return;
        long wait=Math.max(0,entered-before),hold=Math.max(0,released-entered);
        s.locks++;s.wait+=wait;s.hold+=hold;
        s.maxWait=Math.max(s.maxWait,wait);
        if(wait>=10_000_000L)s.over10++;
        if(wait>=100_000_000L)s.over100++;
    }
    public static final class Scope implements AutoCloseable {
        private int locks,digests,acks,over10,over100;
        private long wait,hold,maxWait;
        private String result="failed";
        public void result(String r){result=r;}
        @Override public void close(){
            if(LOCAL.get()!=this)throw new IllegalStateException("persist preflight trace owner mismatch");
            LOCAL.remove();
            var q=STATS.get();q.calls++;q.locks+=locks;q.digests+=digests;q.acks+=acks;
            q.wait+=wait;q.hold+=hold;q.maxWait=Math.max(q.maxWait,maxWait);q.over10+=over10;q.over100+=over100;
            switch(result){case "ready"->q.ready++;case "applied"->q.applied++;case "stale"->q.stale++;default->q.failed++;}
            if(q.calls<=16||(q.calls&31)==0){
                String line="P121_PERSIST_PREFLIGHT_LOCK n="+q.calls+" enabled="+ENABLED+" locks="+q.locks+" digests="+q.digests+" acks="+q.acks+
                    " ready="+q.ready+" applied="+q.applied+" stale="+q.stale+" failed="+q.failed+" waitNs="+q.wait+" holdNs="+q.hold+
                    " maxWaitNs="+q.maxWait+" over10="+q.over10+" over100="+q.over100+" tid="+Thread.currentThread().threadId()+"\n";
                System.out.writeBytes(line.getBytes(StandardCharsets.UTF_8));
            }
        }
    }
    static long[] snapshot(){
        var q=STATS.get();
        return new long[]{q.calls,q.locks,q.digests,q.acks,q.ready,q.applied,q.stale,q.failed};
    }
    private static final class Stats {long calls,locks,digests,acks,ready,applied,stale,failed,wait,hold,maxWait,over10,over100;}
}
