package ru.leshaxarisha.pnxrtp;

import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

final class Stage790Contracts {
    private static void require(boolean value,String what){if(!value)throw new AssertionError(what);}
    private static void reason(String got,String expected){require(java.util.Objects.equals(got,expected),"reason "+got+" != "+expected);}
    static void verify(){
        long second=TimeUnit.SECONDS.toNanos(1),start=123456789L;
        var off=NightlyDeadline790.parse(null);
        require(!off.configuredBudget()&&!off.invalid(),"default off");
        off.arm(start);reason(off.reason(Long.MIN_VALUE),null);require(off.status(start).equals("off"),"off status");off.stop();
        for(String bad:new String[]{"","0","-1","+1"," 1","1 ","01","1.0","86401","99999","99999999999999999999999999999"}){
            var v=NightlyDeadline790.parse(bad);require(v.configuredBudget()&&v.invalid(),"invalid property "+bad);
            v.arm(start);reason(v.reason(start),"nightly-deadline-invalid");
        }
        var max=NightlyDeadline790.parse("86400");
        require(!max.invalid(),"upper accepted");max.arm(start);
        reason(max.reason(start+86400*second-1),null);
        reason(max.reason(start+86400*second),"nightly-deadline-reached");
        var d=NightlyDeadline790.parse("28800");
        reason(d.reason(start),"nightly-deadline-not-started");
        d.arm(start);
        require(d.status(start).equals("active remainingSec=28800"),"initial status");
        require(d.status(start+second).equals("active remainingSec=28799"),"elapsed status");
        d.arm(start+100*second); // redundant manual start must not extend
        reason(d.reason(start+28800*second-1),null);
        require(d.status(start+28800*second-1).equals("active remainingSec=1"),"last nanosecond");
        // Producer allowed, later owner checks exact cutoff. Release only this
        // unused slot; earlier accepted work is unchanged and may drain.
        var outstanding=new AtomicInteger(1);
        require(PrefetchAdmission.reserve(outstanding,2),"reserve unused owner slot");
        reason(d.reason(start+28800*second),"nightly-deadline-reached");
        PrefetchAdmission.release(outstanding);
        require(outstanding.get()==1,"prior accepted request retained");
        reason(d.reason(start),"nightly-deadline-reached"); // latched despite earlier clock argument
        require(d.status(start+28800*second).equals("nightly-deadline-reached remainingSec=0"),"cutoff status");
        d.arm(start+40000*second); // no rearm after expiry while attempt active
        reason(d.reason(start+40000*second),"nightly-deadline-reached");
        d.stop();reason(d.reason(start+40000*second),"nightly-deadline-not-started");
        d.arm(start+40000*second); // explicit stop then new manual start
        reason(d.reason(start+40000*second),null);
        var restarted=NightlyDeadline790.parse("28800");
        reason(restarted.reason(start+40000*second),"nightly-deadline-not-started");
        // No persistence or automatic start on process restart; new manual arm only.
        restarted.arm(start+40000*second);reason(restarted.reason(start+40000*second),null);
        var clock=NightlyDeadline790.parse("1");clock.arm(start);
        reason(clock.reason(start-1),"nightly-deadline-clock-invalid");
        reason(clock.reason(start+1),"nightly-deadline-clock-invalid");
        var wrap=NightlyDeadline790.parse("1");
        long high=Long.MAX_VALUE-100;wrap.arm(high);
        reason(wrap.reason(high+second-1),null);
        reason(wrap.reason(high+second),"nightly-deadline-reached");
        System.out.println("P121_STAGE790_CONTRACTS_PASS defaultOff=true invalid=true exactBoundary=true noRearm=true explicitRestart=true clockLatch=true signedWrap=true ownerRecheckModel=true noNative=true");
    }
}
