package org.powernukkitx.terra;

import java.lang.management.ManagementFactory;
import java.lang.management.ThreadMXBean;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.concurrent.atomic.AtomicLong;

/** Fixture only: actual source population timing, no generation decision. */
public final class SourceStageProfile implements AutoCloseable {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.sourceStageProfile");
    private static final int STAGES=13, PHASES=16, CAP=512;
    private static final AtomicLong SEQ=new AtomicLong(),SAMPLED=new AtomicLong();
    private static final ThreadLocal<SourceStageProfile> CURRENT=new ThreadLocal<>();
    private static final ThreadMXBean CPU=ENABLED?ManagementFactory.getThreadMXBean():null;
    private final long n,tid=Thread.currentThread().threadId();
    private final int x,z;
    private final long[] wall=new long[PHASES],cpu=new long[PHASES];
    private final long[] attempts=new long[STAGES],accepted=new long[STAGES],nonempty=new long[STAGES],writes=new long[STAGES];
    private int phase=-1,next;
    private long start,startCpu;
    private boolean invalid;
    private SourceStageProfile(long n,int x,int z){this.n=n;this.x=x;this.z=z;Arrays.fill(cpu,-1);}
    private static void emit(String line){byte[] b=(line+"\n").getBytes(StandardCharsets.UTF_8);System.out.write(b,0,b.length);}
    private static long cpu(){try{return CPU!=null&&CPU.isCurrentThreadCpuTimeSupported()&&CPU.isThreadCpuTimeEnabled()?CPU.getCurrentThreadCpuTime():-1;}catch(RuntimeException unavailable){return -1;}}
    public static SourceStageProfile begin(int x,int z){
        if(!ENABLED)return null;
        long n=SEQ.incrementAndGet();
        if(n>16&&(n&3L)!=0)return null;
        if(SAMPLED.incrementAndGet()>CAP)return null; // bounded prefix, no work added
        if(CURRENT.get()!=null){emit("P121_SOURCE_STAGE_FAILED reason=nested-anchor");return null;}
        SourceStageProfile p=new SourceStageProfile(n,x,z);CURRENT.set(p);return p;
    }
    public void enter(int index){
        if(index!=next||phase!=-1||index<0||index>=PHASES){invalid=true;return;}
        phase=index;start=System.nanoTime();startCpu=cpu();
    }
    public void leave(int index){
        long endCpu=cpu(),end=System.nanoTime();
        if(phase!=index||index<0||index>=PHASES||end<start){invalid=true;return;}
        wall[index]=end-start;
        if(startCpu>=0&&endCpu>=startCpu)cpu[index]=endCpu-startCpu;
        phase=-1;next++;
    }
    private static SourceStageProfile active(){
        if(!ENABLED)return null;
        SourceStageProfile p=CURRENT.get();
        return p!=null&&p.phase>=0&&p.phase<STAGES&&!p.invalid?p:null;
    }
    public static void rootAttempt(){SourceStageProfile p=active();if(p!=null)p.attempts[p.phase]++;}
    public static void rootAccepted(){SourceStageProfile p=active();if(p!=null)p.accepted[p.phase]++;}
    public static void rootNonempty(int writes){SourceStageProfile p=active();if(p!=null){p.nonempty[p.phase]++;p.writes[p.phase]+=writes;}}
    private static String csv(long[] values){var s=new java.util.StringJoiner(",");for(long v:values)s.add(Long.toString(v));return s.toString();}
    @Override public void close(){
        if(CURRENT.get()==this)CURRENT.remove();else invalid=true;
        if(phase!=-1||next!=PHASES||invalid){emit("P121_SOURCE_STAGE_FAILED reason=incomplete n="+n);return;}
        emit("P121_SOURCE_STAGE n="+n+" x="+x+" z="+z+" tid="+tid+" wall="+csv(wall)+" cpu="+csv(cpu)+
            " attempts="+csv(attempts)+" accepted="+csv(accepted)+" nonempty="+csv(nonempty)+" writes="+csv(writes));
    }
}
