package org.powernukkitx.terra.crosschunk.finalize;

import java.lang.management.ManagementFactory;
import java.lang.management.ThreadMXBean;
import java.util.Arrays;

/**
 * Build-only journal diagnostic. Deliberately no native arm path in this artifact.
 * One preallocated owner-local accumulator, fixed outer Stage779 ids 1,5,...509.
 * No per-record hook, no journal or owner state mutation.
 */
public final class JournalPhases783 {
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.stage783.journalPhases");
    static final int PRE=0, READ=1, ACK=2, KINDS=3, METRICS=12, SIZE=KINDS*METRICS;
    static final int WAIT=0,HOLD=1,UNLOCK=2,DIGEST=3,COUNT=4,COMPUTE=5,ITERATE=6,
                     APPLIED=7,INDEX=8,APPEND=9,HISTORY=10,WRITE=11;
    private static volatile Thread owner;
    private static ThreadMXBean clock;
    private static Acc acc;
    private static boolean refused;

    static final class Acc {
        OwnerPersistence779.Sample parent;
        final long[] wall=new long[SIZE],cpu=new long[SIZE],sw=new long[SIZE],sc=new long[SIZE];
        final int[] count=new int[SIZE],returns=new int[KINDS];
        final boolean[] open=new boolean[SIZE];
        int lockKind=-1;
        boolean bad;
        void reset(OwnerPersistence779.Sample p) {
            parent=p; Arrays.fill(wall,0);Arrays.fill(cpu,0);Arrays.fill(sw,0);Arrays.fill(sc,0);
            Arrays.fill(count,0);Arrays.fill(returns,0);Arrays.fill(open,false);lockKind=-1;bad=false;
        }
    }

    /** Package-private, called only by the isolated build contract. Future actual guard is distinct. */
    static boolean armForContract() {
        if(!ENABLED || !OwnerPersistence779.ENABLED || owner!=null) return false;
        try {
            ThreadMXBean b=ManagementFactory.getThreadMXBean();
            if(!b.isCurrentThreadCpuTimeSupported() || !b.isThreadCpuTimeEnabled() || b.getCurrentThreadCpuTime()<0) return false;
            clock=b;acc=new Acc();owner=Thread.currentThread();return true;
        }catch(Throwable failure){return false;}
    }
    static boolean selected(long id) {return id>0 && id<=512 && (id&3)==1;}
    // No worker ThreadLocal access or clock calls, even when ON.
    private static boolean permitted() {return ENABLED && owner==Thread.currentThread() && !refused;}
    private static void fault() {if(acc!=null && acc.parent!=null)acc.bad=true;else refused=true;}
    private static Acc active(int kind) {
        if(!permitted())return null;
        OwnerPersistence779.State s=OwnerPersistence779.STATE.get();
        if(s==null || s.active==null || !selected(s.active.id)) return null;
        OwnerPersistence779.Sample p=s.active;
        if(p.phase!=(kind==ACK?6:1)) return null;
        if(acc.parent==null)acc.reset(p);
        if(acc.parent!=p){refused=true;return null;} // missing original finish is inconclusive, never silently reset
        return acc;
    }
    private static int digestKind() {
        if(!permitted())return -1;
        OwnerPersistence779.State s=OwnerPersistence779.STATE.get();
        if(s==null || s.active==null || !selected(s.active.id))return -1;
        return s.active.phase==1?PRE:s.active.phase==6?ACK:-1;
    }
    private static void start(Acc a,int k,int m) {
        int i=k*METRICS+m;
        if(a.open[i]||a.count[i]!=0){a.bad=true;return;}
        long w=System.nanoTime(),c=clock.getCurrentThreadCpuTime();
        if(c<0){a.bad=true;return;}
        a.sw[i]=w;a.sc[i]=c;a.open[i]=true;
    }
    private static void stop(Acc a,int k,int m) {
        int i=k*METRICS+m;if(!a.open[i]){a.bad=true;return;}
        long c=clock.getCurrentThreadCpuTime(),w=System.nanoTime();
        long dw=w-a.sw[i],dc=c-a.sc[i];
        a.open[i]=false;
        if(dw<0||dc<0||dc>dw){a.bad=true;return;}
        a.wall[i]=dw;a.cpu[i]=dc;a.count[i]++;
    }
    private static void lockStart(int k) {
        if(!permitted())return;
        try {
            Acc a=active(k);if(a==null)return;
            if(a.lockKind!=-1||a.returns[k]!=0||(k==READ&&a.returns[PRE]!=1)||(k==ACK&&a.returns[READ]!=1)){a.bad=true;return;}
            a.lockKind=k;start(a,k,WAIT);
        }catch(Throwable e){fault();}
    }
    private static void locked(int k) {
        if(!permitted())return;
        try {Acc a=active(k);if(a==null)return;if(a.lockKind!=k){a.bad=true;return;}stop(a,k,WAIT);start(a,k,HOLD);}
        catch(Throwable e){fault();}
    }
    private static void unlockStart(int k) {
        if(!permitted())return;
        try {Acc a=active(k);if(a==null)return;if(a.lockKind!=k){a.bad=true;return;}stop(a,k,HOLD);start(a,k,UNLOCK);}
        catch(Throwable e){fault();}
    }
    private static void unlocked(int k) {
        if(!permitted())return;
        try {Acc a=active(k);if(a==null)return;if(a.lockKind!=k){a.bad=true;return;}stop(a,k,UNLOCK);a.lockKind=-1;}
        catch(Throwable e){fault();}
    }
    private static void returned(int k,int value) {
        if(!permitted())return;
        try {Acc a=active(k);if(a==null)return;if(a.lockKind!=-1||a.returns[k]!=0){a.bad=true;return;}a.returns[k]=value;}
        catch(Throwable e){fault();}
    }
    private static void mark(int k,int m,boolean begin) {
        if(!permitted()||k<0)return;
        try {Acc a=active(k);if(a==null)return;if(a.lockKind!=k){a.bad=true;return;}if(begin)start(a,k,m);else stop(a,k,m);}
        catch(Throwable e){fault();}
    }
    private static void digestMark(int m,boolean begin) {
        if(!permitted())return;
        try{mark(digestKind(),m,begin);}catch(Throwable e){fault();}
    }
    // Zero-argument markers, leave original operands (including long return values) on stack.
    public static void preLock(){lockStart(PRE);} public static void preLocked(){locked(PRE);}
    public static void preUnlock(){unlockStart(PRE);} public static void preUnlocked(){unlocked(PRE);}
    public static void preReturn(){returned(PRE,1);}
    public static void readLock(){lockStart(READ);} public static void readLocked(){locked(READ);}
    public static void readUnlock(){unlockStart(READ);} public static void readUnlocked(){unlocked(READ);}
    public static void readReturn(){returned(READ,1);}
    public static void ackLock(){lockStart(ACK);} public static void ackLocked(){locked(ACK);}
    public static void ackUnlock(){unlockStart(ACK);} public static void ackUnlocked(){unlocked(ACK);}
    public static void ackExisting(){returned(ACK,1);} public static void ackNew(){returned(ACK,2);}
    public static void preDigest(){mark(PRE,DIGEST,true);} public static void preDigestEnd(){mark(PRE,DIGEST,false);}
    public static void readApplied(){mark(READ,APPLIED,true);} public static void readAppliedEnd(){mark(READ,APPLIED,false);}
    public static void ackDigest(){mark(ACK,DIGEST,true);} public static void ackDigestEnd(){mark(ACK,DIGEST,false);}
    public static void ackApplied(){mark(ACK,APPLIED,true);} public static void ackAppliedEnd(){mark(ACK,APPLIED,false);}
    public static void ackIndex(){mark(ACK,INDEX,true);} public static void ackIndexEnd(){mark(ACK,INDEX,false);}
    public static void ackAppend(){mark(ACK,APPEND,true);} public static void ackAppendEnd(){mark(ACK,APPEND,false);}
    public static void ackHistory(){mark(ACK,HISTORY,true);} public static void ackHistoryEnd(){mark(ACK,HISTORY,false);}
    public static void ackWrite(){mark(ACK,WRITE,true);} public static void ackWriteEnd(){mark(ACK,WRITE,false);}
    public static void digestCount(){digestMark(COUNT,true);} public static void digestCountEnd(){digestMark(COUNT,false);}
    public static void digestCompute(){digestMark(COMPUTE,true);} public static void digestComputeEnd(){digestMark(COMPUTE,false);}
    public static void digestIterate(){digestMark(ITERATE,true);} public static void digestIterateEnd(){digestMark(ITERATE,false);}
    static boolean expect(int[] c,int k,int... one) {
        for(int m=0;m<METRICS;m++){boolean yes=false;for(int x:one)if(x==m)yes=true;if(c[k*METRICS+m]!=(yes?1:0))return false;}return true;
    }
    static boolean sums(long[] values,int k) {
        int o=k*METRICS;long hold=values[o+HOLD],digest=values[o+DIGEST],compute=values[o+COMPUTE];
        return values[o+COUNT]+compute<=digest && values[o+ITERATE]<=compute &&
            digest+values[o+APPLIED]+values[o+INDEX]+values[o+APPEND]+values[o+HISTORY]+values[o+WRITE]<=hold;
    }
    private static boolean valid(Acc a) {
        OwnerPersistence779.Sample p=a.parent;
        if(a.bad||p.bad||p.phase!=8||p.ret<1||p.ret>2||a.lockKind!=-1)return false;
        for(boolean o:a.open)if(o)return false;
        if(a.returns[PRE]!=1||a.returns[READ]!=1)return false;
        if(!expect(a.count,PRE,WAIT,HOLD,UNLOCK,DIGEST,COUNT,COMPUTE,ITERATE)||
           !expect(a.count,READ,WAIT,HOLD,UNLOCK,APPLIED))return false;
        if(p.ret==1){if(a.returns[ACK]!=0||!expect(a.count,ACK))return false;}
        else if(a.returns[ACK]==1){if(!expect(a.count,ACK,WAIT,HOLD,UNLOCK,DIGEST,COUNT,COMPUTE,ITERATE,APPLIED))return false;}
        else if(a.returns[ACK]==2){if(!expect(a.count,ACK,WAIT,HOLD,UNLOCK,DIGEST,COUNT,COMPUTE,ITERATE,APPLIED,INDEX,APPEND,HISTORY,WRITE))return false;}
        else return false;
        for(int k=0;k<KINDS;k++)if(!sums(a.wall,k)||!sums(a.cpu,k))return false;
        long pre=0;for(int k=0;k<2;k++)for(int m=WAIT;m<=UNLOCK;m++)pre+=a.wall[k*METRICS+m];
        long ack=a.wall[ACK*METRICS+WAIT]+a.wall[ACK*METRICS+HOLD]+a.wall[ACK*METRICS+UNLOCK];
        return pre<=p.ns[1] && ack<=p.ns[6];
    }
    static String csv(long[] a){StringBuilder s=new StringBuilder();for(long v:a){if(s.length()>0)s.append(',');s.append(v);}return s.toString();}
    static String csv(int[] a){StringBuilder s=new StringBuilder();for(int v:a){if(s.length()>0)s.append(',');s.append(v);}return s.toString();}
    /** Only final normal RETURN of exact OwnerPersistence779.finish; original sample already closed and emitted. */
    public static void flush() {
        if(!permitted())return;
        try {
            Acc a=acc;if(a==null||a.parent==null)return;
            OwnerPersistence779.State state=OwnerPersistence779.STATE.get();
            if(state==null||state.active!=null){a.bad=true;}
            boolean ok=valid(a);
            System.out.println("P121_STAGE783_JOURNAL id="+a.parent.id+" outerReturn="+a.parent.ret+
                " returns="+csv(a.returns)+" counts="+csv(a.count)+" wallNs="+csv(a.wall)+" cpuNs="+csv(a.cpu)+" valid="+ok);
            a.reset(null);
        }catch(Throwable e){refused=true;}
    }
}
