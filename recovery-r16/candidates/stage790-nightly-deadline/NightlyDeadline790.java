package ru.leshaxarisha.pnxrtp;

import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;

/** Optional monotonic budget for one explicitly started nightly SPAWN attempt. */
final class NightlyDeadline790 {
    static final long MAX_SECONDS=86400;
    private static final String INVALID="nightly-deadline-invalid", UNARMED="nightly-deadline-not-started",
            CHANGED="nightly-deadline-changed", REACHED="nightly-deadline-reached",
            CLOCK="nightly-deadline-clock-invalid";
    private static final class Attempt {
        final long started;
        final AtomicReference<String> cutoff=new AtomicReference<>();
        Attempt(long started){this.started=started;}
    }
    // 0 disabled (property absent), -1 invalid (explicit bad property).
    private final long budgetNanos;
    private volatile Attempt attempt;
    private NightlyDeadline790(long budgetNanos){this.budgetNanos=budgetNanos;}
    static NightlyDeadline790 parse(String value){
        if(value==null)return new NightlyDeadline790(0);
        if(!value.matches("[1-9][0-9]{0,4}"))return new NightlyDeadline790(-1);
        long seconds=Long.parseLong(value);
        return new NightlyDeadline790(seconds<=MAX_SECONDS?TimeUnit.SECONDS.toNanos(seconds):-1);
    }
    static NightlyDeadline790 configured(){
        try{return parse(System.getProperty("pnxrtp.nightly.maxSeconds"));}
        catch(RuntimeException e){return new NightlyDeadline790(-1);}
    }
    boolean configuredBudget(){return budgetNanos!=0;}
    boolean invalid(){return budgetNanos<0;}
    /** Manual new start only. A redundant arm never extends a running budget. */
    synchronized void arm(long now){
        if(budgetNanos>0&&attempt==null)attempt=new Attempt(now);
    }
    /** Explicit stop (or disable); no queued/accepted work is touched. */
    synchronized void stop(){attempt=null;}
    /** Called at producer and the last unused owner admission boundary. No I/O. */
    String reasonNow(){
        Attempt a=attempt;return evaluate(a,System.nanoTime()); // sample after the attempt identity
    }
    String reason(long now){return evaluate(attempt,now);}
    private String evaluate(Attempt a,long now){
        if(budgetNanos==0)return null;
        if(budgetNanos<0)return INVALID;
        if(a==null)return UNARMED;
        if(attempt!=a)return CHANGED;
        long age=now-a.started; // correct signed-wrap subtraction for bounded attempts
        if(age<0)a.cutoff.compareAndSet(null,CLOCK);
        else if(age>=budgetNanos)a.cutoff.compareAndSet(null,REACHED);
        String held=a.cutoff.get();
        if(held!=null)return held;
        return attempt==a?null:CHANGED;
    }
    String statusNow(){Attempt a=attempt;return statusFor(a,System.nanoTime());}
    String status(long now){return statusFor(attempt,now);}
    private String statusFor(Attempt a,long now){
        if(budgetNanos==0)return "off";
        if(budgetNanos<0)return INVALID;
        String held=evaluate(a,now);
        if(held!=null)return held+" remainingSec=0";
        if(a==null||a.cutoff.get()!=null)return CHANGED+" remainingSec=0";
        long age=now-a.started;
        if(age<0||age>=budgetNanos||attempt!=a)return CHANGED+" remainingSec=0";
        long left=budgetNanos-age;
        return "active remainingSec="+((left+TimeUnit.SECONDS.toNanos(1)-1)/TimeUnit.SECONDS.toNanos(1));
    }
}
