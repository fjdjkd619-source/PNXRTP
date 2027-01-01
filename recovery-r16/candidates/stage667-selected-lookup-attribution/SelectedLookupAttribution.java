package org.powernukkitx.terra.crosschunk.journal;

/** Fixture-only read-only attribution within one synchronous raw target digest.
 * Inclusive wall counters overlap only along explicitly documented parent/child
 * paths. No bytes, IDs, cached routes, or journal state are retained. */
final class SelectedLookupAttribution implements AutoCloseable {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.selectedLookupAttribution");
    private static final ThreadLocal<SelectedLookupAttribution> ACTIVE=new ThreadLocal<>();
    private static final String[] NAMES={"localIndex","activeSpool","historical","fallbackIndex","fallbackSpool","locator","cowPage","cowRead","cowRow","nativeFrame","semantic"};
    static final int LOCAL=0,SPOOL=1,HISTORY=2,FALLBACK_INDEX=3,FALLBACK_SPOOL=4,LOCATOR=5,PAGE=6,ROW_READ=7,ROW_PARSE=8,FRAME=9,SEMANTIC=10;
    private final Thread owner=Thread.currentThread();
    private final long[] counts=new long[NAMES.length], times=new long[NAMES.length];
    private boolean closed,emitted,reading;
    static SelectedLookupAttribution begin(){
        if(!ENABLED)return null;
        if(ACTIVE.get()!=null)throw new IllegalStateException("selected attribution scope overlap");
        var trace=new SelectedLookupAttribution();
        ACTIVE.set(trace);return trace;
    }
    static void enterRead(){
        if(!ENABLED)return;
        var trace=ACTIVE.get();if(trace==null)return;
        if(trace.reading)throw new IllegalStateException("selected attribution nested read");
        trace.reading=true;
    }
    static void leaveRead(){
        if(!ENABLED)return;
        var trace=ACTIVE.get();if(trace==null)return;
        if(!trace.reading)throw new IllegalStateException("selected attribution read lifecycle");
        trace.reading=false;
    }
    static long tick(){
        if(!ENABLED)return 0L;
        var trace=ACTIVE.get();return trace!=null&&trace.reading?System.nanoTime():0L;
    }
    static void elapsed(int phase,long started){
        if(started==0)return;
        var trace=ACTIVE.get();
        if(trace==null||!trace.reading||trace.closed||trace.owner!=Thread.currentThread())throw new IllegalStateException("selected attribution scope owner");
        long dt=System.nanoTime()-started;
        if(dt<0)throw new IllegalStateException("selected attribution negative interval");
        trace.counts[phase]++;trace.times[phase]+=dt;
    }
    void emit(long n,int x,int z,long rows,long lookupNs){
        if(owner!=Thread.currentThread()||ACTIVE.get()!=this||closed||emitted||reading)throw new IllegalStateException("selected attribution emission lifecycle");
        if(counts[LOCAL]+counts[FALLBACK_INDEX]!=rows||counts[SPOOL]+counts[HISTORY]!=counts[LOCAL]||counts[FALLBACK_SPOOL]>counts[FALLBACK_INDEX])
            throw new IllegalStateException("selected attribution route count mismatch");
        long top=times[LOCAL]+times[SPOOL]+times[HISTORY]+times[FALLBACK_INDEX]+times[FALLBACK_SPOOL];
        if(top>lookupNs)throw new IllegalStateException("selected attribution outer wall mismatch");
        var line=new StringBuilder("P121_STAGE667_LOOKUP n=").append(n).append(" tid=").append(owner.threadId())
          .append(" x=").append(x).append(" z=").append(z).append(" rows=").append(rows).append(" lookupNs=").append(lookupNs);
        for(int i=0;i<NAMES.length;i++)line.append(' ').append(NAMES[i]).append('=').append(counts[i]).append(':').append(times[i]);
        System.out.println(line);
        emitted=true;
    }
    @Override public void close(){
        if(owner!=Thread.currentThread()||ACTIVE.get()!=this||closed||reading)throw new IllegalStateException("selected attribution close lifecycle");
        closed=true;ACTIVE.remove();
    }
}
