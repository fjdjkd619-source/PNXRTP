package ru.leshaxarisha.pnxrtp;

import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.Set;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicInteger;

/** Pure Stage613 admission contracts; no native generation or disk writes. */
final class PrefetchAdmissionContracts {
    static void require(boolean v,String m){if(!v)throw new AssertionError(m);}
    static void verify() throws InterruptedException {
        var ready=PrefetchAdmission.decide(30,20,20,false,0,0,0,true,true);
        require(ready.cap()==2&&!ready.nearOnly(),"spare normal cap");
        var low=PrefetchAdmission.decide(30,20,10,false,0,0,0,true,true);
        require(!low.allowed(),"server TPS must not hide a throttled Level");
        require(!PrefetchAdmission.decide(30,20,0,false,0,0,0,true,true).allowed(),"known Level zero not warmup");
        var warm=PrefetchAdmission.decide(30,20,0,true,0,0,0,true,true);
        require(warm.cap()==1&&!warm.nearOnly(),"explicit conservative warmup fallback");
        require(!PrefetchAdmission.decide(30,20,0,true,33,0,0,true,true).allowed(),"no warmup congestion bypass");
        require(!PrefetchAdmission.decide(65,20,0,true,0,0,0,true,true).allowed(),"warmup memory headroom");
        var near=PrefetchAdmission.decide(30,20,20,false,33,0,0,true,true);
        require(near.cap()==1&&near.nearOnly(),"existing near-only policy preserved under good real cadence");
        require(!PrefetchAdmission.decide(30,20,18.5f,false,33,0,0,true,true).allowed(),"near override also needs actual TPS>=19");
        require(!PrefetchAdmission.decide(30,20,20,false,33,9,0,true,true).allowed(),"native suspension hard stop");
        require(!PrefetchAdmission.decide(30,20,20,false,33,0,3,true,true).allowed(),"native in-flight hard stop");
        require(!PrefetchAdmission.decide(30,20,Float.NaN,true,0,0,0,true,true).allowed(),"invalid cadence fail closed");
        require(!PrefetchAdmission.decide(75,20,20,false,0,0,0,true,true).allowed(),"75% memory hard stop");
        int combinations=0;
        for(int memory:new int[]{0,64,65,74,75,100})
        for(float s:new float[]{0,17.99f,18,19,20})
        for(float l:new float[]{0,17.99f,18,19,20})
        for(boolean warmup:new boolean[]{false,true})
        for(int p:new int[]{0,8,9,32,33,100})
        for(int suspended:new int[]{0,8,9})
        for(int inFlight:new int[]{0,1,2,3})
        for(boolean travel:new boolean[]{false,true})
        for(boolean nearMode:new boolean[]{false,true}){
            var d=PrefetchAdmission.decide(memory,s,l,warmup,p,suspended,inFlight,travel,nearMode);
            require(d.cap()>=0&&d.cap()<=2,"bounded admission");
            if(d.allowed()){
                require(memory<75&&s>=18&&suspended<=8&&inFlight<=2,"hard guards");
                require(l==0?warmup&&d.cap()==1&&memory<65&&p<=8&&suspended==0&&inFlight<=1&&s>=19:l>=18,"cadence");
                if(p>32)require(d.nearOnly()&&d.cap()==1&&travel&&nearMode&&l>=19&&s>=19&&memory<65,"near-only exception");
                if(memory>=65)require(d.cap()==1,"memory cap");
            }
            combinations++;
        }

        Object owner=new Object(),other=new Object(); long now=17_000_000_000L;
        var tickets=new PrefetchAdmission.Tickets<Object,String>();
        var corridor=new HashSet<>(Set.of("east"));
        var first=new PrefetchAdmission.Ticket<>(owner,7,now,corridor,true,true,30,false);
        tickets.publish(first); corridor.clear();
        require(tickets.claim(owner,7,"east",now)==first,"snapshot must be independent of mutating plan");
        require(tickets.claim(other,7,"east",now)==null,"owner identity required");
        require(tickets.claim(owner,8,"east",now)==null,"epoch required");
        require(tickets.claim(owner,7,"east",now-1)==null,"negative monotone age rejected");
        require(tickets.claim(owner,7,"east",now+PrefetchAdmission.MAX_TICKET_AGE_NANOS)==first,"fresh bound inclusive");
        require(tickets.claim(owner,7,"east",now+PrefetchAdmission.MAX_TICKET_AGE_NANOS+1)==null,"expired ticket rejected");
        var second=new PrefetchAdmission.Ticket<>(owner,7,now+1,Set.of("west"),true,true,30,false);
        tickets.publish(second);
        require(tickets.claim(owner,7,"east",now+2)==null,"same epoch turn invalidates old coordinate");
        require(tickets.claim(owner,7,"west",now+2)==second,"new forward coordinate valid");
        tickets.clear();
        require(tickets.claim(owner,7,"west",now+2)==null,"stop clears new admissions");
        require(first.matches(owner,7,"east",now),"clearing producer does not mutate accepted ticket");

        for(int cap:new int[]{1,2}){
            var entered=new AtomicInteger(); var admitted=new AtomicInteger();
            var start=new CountDownLatch(1);var threads=new ArrayList<Thread>();
            for(int i=0;i<32;i++){
                var t=new Thread(()->{
                    try {start.await();}catch(InterruptedException e){Thread.currentThread().interrupt();return;}
                    if(PrefetchAdmission.reserve(entered,cap))admitted.incrementAndGet();
                });
                threads.add(t);t.start();
            }
            start.countDown();for(var t:threads)t.join();
            require(admitted.get()==cap&&entered.get()==cap,"concurrent native admission cap");
            for(int i=0;i<cap;i++)PrefetchAdmission.release(entered);
            require(entered.get()==0,"native slot release");
        }
        Path root=Path.of("/sys/fs/cgroup");
        require(PrefetchAdmission.unifiedDirectory("0::/pnx-r16-999\n",root).equals(root.resolve("pnx-r16-999")),"actual delegated cgroup");
        require(PrefetchAdmission.unifiedDirectory("0::/\n",root).equals(root),"namespace root cgroup");
        require(PrefetchAdmission.unifiedDirectory("0::/../bad\n",root)==null,"cgroup traversal refused");
        require(PrefetchAdmission.unifiedDirectory("4:memory:/x\n",root)==null,"leave v1 to existing fallback");
        System.out.println("P121_PREFETCH_ADMISSION_CONTRACTS_PASS combinations="+combinations+" atomicTickets=true capRace=true cgroupV2=true");
    }
}
