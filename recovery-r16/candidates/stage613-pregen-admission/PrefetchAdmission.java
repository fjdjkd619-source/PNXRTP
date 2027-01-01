package ru.leshaxarisha.pnxrtp;

import java.nio.file.Path;
import java.util.Objects;
import java.util.Set;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/** Discretionary plugin admission only. Does not own or cancel native demands. */
final class PrefetchAdmission {
    static final long MAX_TICKET_AGE_NANOS = TimeUnit.MILLISECONDS.toNanos(2500);

    record Decision(int cap, boolean nearOnly, String reason) {
        boolean allowed() { return cap>0; }
    }

    static Decision decide(int memory,float serverTps,float levelTps,boolean warmup,
                           int pending,int suspended,int inFlight,boolean travel,boolean nearMode) {
        if(memory<0||memory>100||!Float.isFinite(serverTps)||!Float.isFinite(levelTps)
                ||serverTps<0||levelTps<0||pending<0||suspended<0||inFlight<0)
            return new Decision(0,false,"invalid-sample");
        if(memory>=75||serverTps<18||levelTps>0&&levelTps<18)
            return new Decision(0,false,"pressure-cadence");
        if(levelTps==0) {
            // The native Level metric is initially 0; a conservative fallback
            // avoids treating normal warm-up as permanent overload. Never
            // bypass native congestion or admit two requests on this fallback.
            if(!warmup||serverTps<19||memory>=65||pending>8||suspended>0||inFlight>1)
                return new Decision(0,false,"cadence-unobserved");
            return new Decision(1,false,"cadence-warmup-one");
        }
        if(suspended>8||inFlight>2)return new Decision(0,false,"native-pressure");
        if(pending>32) {
            if(travel&&nearMode&&memory<65&&serverTps>=19&&levelTps>=19)
                return new Decision(1,true,"native-near-one");
            return new Decision(0,false,"native-pressure");
        }
        return new Decision(memory>=65?1:2,false,"spare");
    }

    /** Single immutable owner/corridor/meter snapshot. The synchronized claim
     * is the acceptance point for this producer, not a native durability
     * decision. A later plan clear cannot retract an already accepted demand. */
    record Ticket<O,C>(O owner,long epoch,long capturedNanos,Set<C> coords,
                       boolean travel,boolean nearMode,int memory,boolean warmup) {
        Ticket { Objects.requireNonNull(owner); coords=Set.copyOf(coords); }
        boolean matches(O expected,long e,C c,long now) {
            long age=now-capturedNanos;
            return owner==expected&&epoch==e&&age>=0&&age<=MAX_TICKET_AGE_NANOS&&coords.contains(c);
        }
    }

    static final class Tickets<O,C> {
        private Ticket<O,C> latest;
        synchronized void publish(Ticket<O,C> t) { latest=Objects.requireNonNull(t); }
        synchronized void clear() { latest=null; }
        synchronized Ticket<O,C> claim(O owner,long epoch,C coord,long now) {
            return latest!=null&&latest.matches(owner,epoch,coord,now)?latest:null;
        }
    }

    /** Hard count of entered native futures, independent of scheduler lag. */
    static boolean reserve(AtomicInteger entered,int cap) {
        if(cap<1||cap>2)throw new IllegalArgumentException("producer cap");
        for(;;) {
            int n=entered.get();
            if(n>=cap)return false;
            if(entered.compareAndSet(n,n+1))return true;
        }
    }
    static void release(AtomicInteger entered) {
        if(entered.decrementAndGet()<0)throw new IllegalStateException("negative native entries");
    }

    /** The process can occupy a named cgroup below the mounted hierarchy
     * (e.g. hosted 6 GiB test); root memory.current/max is not necessarily it. */
    static Path unifiedDirectory(String membership,Path hierarchy) {
        Path root=hierarchy.toAbsolutePath().normalize();
        for(String line:membership.split("\\R")) {
            if(!line.startsWith("0::/"))continue;
            String rel=line.substring(4);
            // Do not accept dot traversal or another absolute path.
            if(rel.startsWith("/")||rel.split("/").length>64) return null;
            for(String part:rel.split("/"))if(part.equals("..")||part.equals("."))return null;
            Path p=root.resolve(rel).normalize();
            return p.startsWith(root)?p:null;
        }
        return null;
    }
}
