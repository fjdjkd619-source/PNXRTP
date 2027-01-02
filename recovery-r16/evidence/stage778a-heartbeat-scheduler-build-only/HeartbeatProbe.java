package stage778;

import java.lang.management.ManagementFactory;
import java.lang.management.ThreadMXBean;
import org.powernukkitx.level.Level;
import org.powernukkitx.scheduler.ServerScheduler;
import org.powernukkitx.scheduler.TaskHandler;
import org.powernukkitx.scheduler.AsyncTask;

/** Diagnostic-only. Default OFF. No task/queue change, callback attribution is inclusive. */
public final class HeartbeatProbe {
    private static final boolean ENABLED = Boolean.getBoolean("pnx.stage778.heartbeatProbe");
    private static volatile Session session;
    private static final int CAP = 32;
    private HeartbeatProbe() {}
    private static final class Session {
        final Level level;
        final ServerScheduler scheduler;
        final Thread owner;
        final int firstTick, stride, count;
        final ThreadMXBean cpu;
        final long[][] rows;
        // Only owner writes these. completed is a release publication of finished rows.
        volatile int completed;
        boolean active, invalid, inBucket;
        long syncWall, syncCpu, collectWall, collectCpu;
        int syncCount, collectCount;
        boolean cpuValid;
        Session(Level l, ServerScheduler s, Thread o, int f, int stride, int n) {
            level=l; scheduler=s; owner=o; firstTick=f; this.stride=stride; count=n;
            rows=new long[n][9];
            ThreadMXBean c=null;
            try {
                ThreadMXBean b=ManagementFactory.getThreadMXBean();
                if (b.isCurrentThreadCpuTimeSupported() && b.isThreadCpuTimeEnabled()) c=b;
            } catch (RuntimeException ignored) {}
            cpu=c;
        }
        long cpuNow() {
            if (cpu==null || !cpuValid) return -1;
            try { long v=cpu.getCurrentThreadCpuTime(); if (v>=0) return v; }
            catch(RuntimeException ignored) {}
            cpuValid=false; return -1;
        }
        boolean selected(int tick) {
            long delta=(tick-firstTick)&0xffffffffL;
            return delta % stride==0 && delta/stride<count;
        }
    }
    /** Prearm externally, before selected window. No invocation of gameplay methods. */
    public static synchronized boolean arm(Level l, ServerScheduler s, Thread o, int firstTick, int stride, int count) {
        if (!ENABLED || session!=null || l==null || s==null || o==null || stride<=0 || count<1 || count>CAP) return false;
        session=new Session(l,s,o,firstTick,stride,count);
        return true;
    }
    /** Returns stable copied rows only. Never called by the hot path. Each row:
      tick, total wall, total CPU or -1, sync wall, sync CPU or -1,
      collect wall, collect CPU or -1, sync count, collect count.
      Invalid scope or conservation is marked by negative total wall. */
    public static long[][] snapshot() {
        Session s=session;
        if(s==null)return new long[0][];
        int n=s.completed;
        long[][] copy=new long[n][];
        for(int i=0;i<n;i++)copy[i]=s.rows[i].clone();
        return copy;
    }
    /** One arm per process; no mid-sample disarming or mutable schedule. */
    public static void ownerHeartbeat(ServerScheduler scheduler, int tick, Level level) {
        Session s=ENABLED?session:null;
        if(s!=null && s.owner==Thread.currentThread() && s.active) {
            s.invalid=true; scheduler.mainThreadHeartbeat(tick);return;
        }
        if(s==null || s.owner!=Thread.currentThread() || s.level!=level || s.scheduler!=scheduler) {
            scheduler.mainThreadHeartbeat(tick);return;
        }
        int i=s.completed;
        if(i>=s.count || !s.selected(tick)) { scheduler.mainThreadHeartbeat(tick);return; }
        // Duplicate selected tick invalidates the duplicate row rather than silently overweighting it.
        s.invalid=i>0 && s.rows[i-1][0]==tick;
        s.syncWall=s.syncCpu=s.collectWall=s.collectCpu=0;
        s.syncCount=s.collectCount=0; s.inBucket=false; s.cpuValid=s.cpu!=null; s.active=true;
        long c0=s.cpuNow(), w0=System.nanoTime();
        boolean returned=false;
        try { scheduler.mainThreadHeartbeat(tick); returned=true; }
        finally {
            long wall=System.nanoTime()-w0, c1=s.cpuNow();
            s.active=false;
            long totalCpu=s.cpuValid && c0>=0 && c1>=c0?c1-c0:-1;
            if(totalCpu>=0 && (s.syncCpu<0 || s.collectCpu<0 || s.syncCpu>totalCpu || s.collectCpu>totalCpu-s.syncCpu)) totalCpu=-1;
            long[] row=s.rows[i]; row[0]=tick;
            row[1]=!returned || s.invalid || wall<0 || s.syncWall<0 || s.collectWall<0 ||
                    s.syncWall>wall || s.collectWall>wall-s.syncWall ? -1:wall;
            row[2]=totalCpu; row[3]=s.syncWall; row[4]=totalCpu<0?-1:s.syncCpu;
            row[5]=s.collectWall; row[6]=totalCpu<0?-1:s.collectCpu; row[7]=s.syncCount;row[8]=s.collectCount;
            s.completed=i+1;
        }
    }
    private static Session active(ServerScheduler scheduler) {
        Session s=ENABLED?session:null;
        return s!=null && s.owner==Thread.currentThread() && s.active && !s.invalid && s.scheduler==scheduler?s:null;
    }
    public static void sync(TaskHandler handler,int tick,ServerScheduler scheduler) {
        Session s=active(scheduler);
        if(s==null){handler.run(tick);return;}
        if(s.inBucket){s.invalid=true;handler.run(tick);return;}
        s.inBucket=true;
        long c=s.cpuNow(), w=System.nanoTime();
        try { handler.run(tick); }
        finally {
            s.syncWall+=System.nanoTime()-w; long end=s.cpuNow();
            if(c>=0 && end>=c)s.syncCpu+=end-c;else s.cpuValid=false;
            s.syncCount++;s.inBucket=false;
        }
    }
    public static void collect(ServerScheduler scheduler) {
        Session s=active(scheduler);
        if(s==null){AsyncTask.collectTask();return;}
        if(s.inBucket){s.invalid=true;AsyncTask.collectTask();return;}
        s.inBucket=true;
        long c=s.cpuNow(), w=System.nanoTime();
        try { AsyncTask.collectTask(); }
        finally {
            s.collectWall+=System.nanoTime()-w; long end=s.cpuNow();
            if(c>=0 && end>=c)s.collectCpu+=end-c;else s.cpuValid=false;
            s.collectCount++;s.inBucket=false;
        }
    }
}
