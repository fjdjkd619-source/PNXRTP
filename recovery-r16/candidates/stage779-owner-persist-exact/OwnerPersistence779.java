package org.powernukkitx.terra.crosschunk.finalize;

import java.io.IOException;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;

/** Fixture only. Bounded owner-local observation; never a generation action. */
public final class OwnerPersistence779 {
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.stage779.ownerPersistProfile");
    static final int CAP=512;
    static final ThreadLocal<State> STATE=ENABLED?new ThreadLocal<>():null;
    static final class State { long next; Sample active; boolean limit; }
    static final class Sample {
        final long id,startNs,startMs; final long[] ns=new long[9];
        long last; int phase,ret; boolean bad;
        Sample(long id) { this.id=id;startMs=System.currentTimeMillis();startNs=last=System.nanoTime(); }
    }
    static Sample begin(boolean closing) {
        if(!ENABLED || closing || !Thread.currentThread().getName().equals("main")) return null;
        State s=STATE.get();
        if(s==null){s=new State();STATE.set(s);}
        if(s.active!=null){s.active.bad=true;return null;}
        if(s.next>=CAP){
            if(!s.limit){s.limit=true;System.out.println("P121_STAGE779_LIMIT cap="+CAP);}
            return null;
        }
        return s.active=new Sample(++s.next);
    }
    static void switchTo(int next,int ret) {
        try {
        if(!ENABLED || !Thread.currentThread().getName().equals("main")) return;
        State s=STATE.get(); if(s==null||s.active==null)return;
        Sample a=s.active;
        boolean early=ret==1 && a.phase==1 && next==8;
        boolean ack=ret==2 && a.phase==7 && next==8;
        if(!(early||ack||ret==0&&next==a.phase+1&&next<8)) {a.bad=true;return;}
        long now=System.nanoTime();a.ns[a.phase]+=now-a.last;a.last=now;a.phase=next;
        if(ret!=0)a.ret=ret;
        }catch(RuntimeException ignored){/* diagnostic failure cannot replace original invocation */}
    }
    // Zero-argument markers preserve original operand stack at the exact invocation boundaries.
    public static void coordinatorEntry(){switchTo(1,0);}
    public static void save(){switchTo(2,0);}
    public static void entity(){switchTo(3,0);}
    public static void blockEntity(){switchTo(4,0);}
    public static void physics(){switchTo(5,0);}
    public static void ack(){switchTo(6,0);}
    public static void ackReturned(){switchTo(7,0);}
    public static void returnEarly(){switchTo(8,1);}
    public static void returnAck(){switchTo(8,2);}
    static void finish(Sample a,boolean returned) {
        if(a==null)return;
        long end=System.nanoTime(),wall=System.currentTimeMillis();
        State s=STATE.get();
        if(s==null||s.active!=a){return;}
        s.active=null;
        a.ns[a.phase]+=end-a.last;
        if(returned&&(a.ret==0||a.phase!=8))a.bad=true;
        try {
            StringBuilder v=new StringBuilder();for(long n:a.ns){if(v.length()>0)v.append(',');v.append(n);}
            System.out.println("P121_STAGE779_PERSIST id="+a.id+" startAtMs="+a.startMs+" endAtMs="+wall+
                " elapsedNs="+(end-a.startNs)+" phaseNs="+v+" terminal="+a.phase+
                " coordinatorReturn="+a.ret+" originalReturned="+returned+" valid="+(!a.bad));
        }catch(RuntimeException ignored){/* no observation failure may replace original result */}
    }
    public static void scheduled(PnxGenerationJournalRuntime runtime,Level level,IChunk chunk)throws IOException {
        // Original target invoked exactly once, same argument identities; no helper scope for closing or other threads.
        if(!ENABLED || level==null){PnxCrossChunkFinalizer.persistTarget(runtime,level,chunk);return;}
        Sample a=null;
        try{a=begin(level.isClosing());}catch(RuntimeException ignored){/* observer declines */}
        boolean returned=false;
        try{
            PnxCrossChunkFinalizer.persistTarget(runtime,level,chunk);
            returned=true;
        }finally{
            try{finish(a,returned);}catch(RuntimeException ignored){/* observer cannot replace the original result */}
        }
    }
}
