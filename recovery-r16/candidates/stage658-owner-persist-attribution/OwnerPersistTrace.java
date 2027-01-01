package org.powernukkitx.terra.crosschunk.journal;

import java.lang.management.ManagementFactory;
import java.lang.management.ThreadMXBean;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

/** Fixture-only, owner-thread inclusive phase and actual journal lock attribution.
 * No caching, validation or publication decisions. No native state read. */
public final class OwnerPersistTrace {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.ownerPersistTrace");
    private static final ThreadMXBean CPU=ManagementFactory.getThreadMXBean();
    private static final ThreadLocal<Scope> CURRENT=new ThreadLocal<>();
    private OwnerPersistTrace(){}
    private static long cpu(){try{return CPU.isCurrentThreadCpuTimeSupported()&&CPU.isThreadCpuTimeEnabled()?CPU.getCurrentThreadCpuTime():-1;}catch(RuntimeException refused){return -1;}}
    public static Scope begin(int x,int z){
        if(!ENABLED)return null;
        Scope s=new Scope(x,z,CURRENT.get());
        CURRENT.set(s);
        return s;
    }
    /** Preflight actual acquired/released interval from the Stage636 scope. */
    public static void preLock(long wait,long hold){
        Scope s=CURRENT.get();
        if(s!=null){s.preLocks++;s.preWait+=wait;s.preHold+=hold;}
    }
    public static void phase(int index){
        Scope s=CURRENT.get();
        if(s!=null)s.snap(s.wall,s.cpus,index+1);
    }
    /** 0 before lock, 1 acquired, 2 digest, 3 ACK lookup, 4 preflight,
     * 5 append frame/history, 6 finally before unlock. */
    public static void ack(int index){
        Scope s=CURRENT.get();
        if(s!=null)s.snap(s.ackWall,s.ackCpu,index);
    }
    public static void outcome(String result){
        Scope s=CURRENT.get();
        if(s!=null)s.result=result;
    }
    private static String list(long[] v){
        StringBuilder b=new StringBuilder();
        for(long n:v){if(!b.isEmpty())b.append(',');b.append(n);}
        return b.toString();
    }
    public static final class Scope implements AutoCloseable {
        private final int x,z;
        private final Scope previous;
        private final long beganMs=System.currentTimeMillis(), begin=System.nanoTime(), beginCpu=cpu();
        private final long[] wall=new long[5],cpus=new long[5],ackWall=new long[7],ackCpu=new long[7];
        private long preLocks,preWait,preHold;
        private boolean invalid;
        private String result="failed";
        private Scope(int x,int z,Scope previous){
            this.x=x;this.z=z;this.previous=previous;
            Arrays.fill(wall,-1); Arrays.fill(cpus,-1);Arrays.fill(ackWall,-1);Arrays.fill(ackCpu,-1);
            wall[0]=0;cpus[0]=beginCpu<0?-1:0;
        }
        private void snap(long[] w,long[] c,int i){
            if(w[i]!=-1)invalid=true;
            w[i]=System.nanoTime()-begin;
            long value=cpu();c[i]=beginCpu<0||value<0?-1:value-beginCpu;
        }
        @Override public void close(){
            long elapsed=System.nanoTime()-begin, endCpu=cpu(), endMs=System.currentTimeMillis();
            boolean same=CURRENT.get()==this;
            if(previous==null)CURRENT.remove();else CURRENT.set(previous);
            String line="P121_OWNER_PERSIST_TRACE tid="+Thread.currentThread().threadId()+" x="+x+" z="+z+
                " beginMs="+beganMs+" endMs="+endMs+" elapsedNs="+elapsed+" cpuNs="+
                (beginCpu<0||endCpu<0?-1:endCpu-beginCpu)+" result="+result+" valid="+
                (same&&previous==null&&!invalid)+" preLocks="+preLocks+" preWaitNs="+preWait+
                " preHoldNs="+preHold+" rootWall="+list(wall)+" rootCpu="+list(cpus)+
                " ackWall="+list(ackWall)+" ackCpu="+list(ackCpu)+"\n";
            System.out.writeBytes(line.getBytes(StandardCharsets.UTF_8));
        }
    }
}
