package org.powernukkitx.level.generator;

import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Fixture-only native scheduler acquisition. Upstream schedulerRequested.set(true)
 * is intentionally untouched even for already-running owners.
 * The fast-path volatile true observation is a valid linearization of a failed
 * compareAndSet(false,true); when false we still perform the original native CAS.
 * No debounce, no request suppression, no lock/rank/dirty-center change.
 */
public final class ScheduleReadBeforeCas {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.scheduleReadBeforeCas");
    private static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.scheduleReadBeforeCasTrace");
    private static final ThreadLocal<Prefix> PREFIX=ThreadLocal.withInitial(Prefix::new);
    private ScheduleReadBeforeCas(){}
    static int attempt(AtomicBoolean running,boolean enabled) {
        if(enabled && running.get()) return 0; // linearizes failed CAS at true read
        return running.compareAndSet(false,true) ? 2 : 1;
    }
    public static boolean acquire(AtomicBoolean running,boolean expected,boolean update) {
        if(expected || !update) throw new IllegalStateException("unexpected native scheduler CAS parameters");
        int outcome=attempt(running,ENABLED);
        if(TRACE){
            Prefix p=PREFIX.get();p.calls++;
            if(outcome==0)p.avoided++;
            else {p.attempted++;if(outcome==2)p.wins++;}
            if(p.calls<=8 || (p.calls&4095L)==0){
                System.out.println("P121_SCHEDULE_READ_CAS enabled="+ENABLED+" thread="+Thread.currentThread().threadId()+
                    " calls="+p.calls+" avoided="+p.avoided+" attempted="+p.attempted+" wins="+p.wins);
            }
        }
        return outcome==2;
    }
    private static final class Prefix {long calls,avoided,attempted,wins;}
}
