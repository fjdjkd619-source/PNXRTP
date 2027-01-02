package org.powernukkitx.level.generator;

import java.lang.ref.WeakReference;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.*;

final class ControlledArm755Contracts {
    static void req(boolean b){if(!b)throw new AssertionError();}
    static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
    public static void main(String[] args)throws Exception{
        long target=key(7,2),root=key(6,1),anchor=key(11,6),born=123,armNanos=98765;
        req(ExactBarrierRank749.known(target,root,anchor));
        req(ExactBarrierRank749.exactMotionText("ordinary native survival steps; no teleport\n"));
        req(!ExactBarrierRank749.exactMotionText("ordinary native survival steps; no teleport"));
        req(!ExactBarrierRank749.exactMotionText("ordinary native survival steps; no teleport\n\n"));
        req(!ExactBarrierRank749.exactMotionText(null));
        req(!ExactBarrierRank749.known(target,root,key(11,5)));
        for(int i=0;i<100_000;i++){
            Object q=new Object(),b=new Object(),wrong=new Object();
            var c=new ExactBarrierRank749.ControlArm(new WeakReference<>(q),new WeakReference<>(b),target,root,anchor,born,129,armNanos,1000,System.identityHashCode(q),System.identityHashCode(b));
            req(ExactBarrierRank749.matchesArm(c,q,b,target,root,anchor,born,129,armNanos));
            req(ExactBarrierRank749.matchesArm(c,q,b,target,root,anchor,born,130,armNanos+3_000_000_000L));
            req(!ExactBarrierRank749.matchesArm(c,q,b,target,root,anchor,born,129,armNanos+3_000_000_001L));
            req(!ExactBarrierRank749.matchesArm(c,q,b,target,root,anchor,born,129,armNanos-1));
            req(!ExactBarrierRank749.matchesArm(c,wrong,b,target,root,anchor,born,129,armNanos));
            req(!ExactBarrierRank749.matchesArm(c,q,wrong,target,root,anchor,born,129,armNanos));
            req(!ExactBarrierRank749.matchesArm(c,q,b,target,key(6,0),anchor,born,129,armNanos));
            req(!ExactBarrierRank749.matchesArm(c,q,b,target,root,key(11,5),born,129,armNanos));
            req(!ExactBarrierRank749.matchesArm(c,q,b,target,root,anchor,born+1,129,armNanos));
            req(!ExactBarrierRank749.matchesArm(c,q,b,target,root,anchor,born,128,armNanos));
            AtomicBoolean started=new AtomicBoolean();AtomicReference<ExactBarrierRank749.ControlArm> arm=new AtomicReference<>();
            req(ExactBarrierRank749.reserveOnce(started)&&!ExactBarrierRank749.reserveOnce(started));
            req(ExactBarrierRank749.publishArm(arm,c)&&!ExactBarrierRank749.publishArm(arm,c));
            var other=new ExactBarrierRank749.ControlArm(new WeakReference<>(q),new WeakReference<>(b),target,root,anchor,born,129,armNanos,1000,System.identityHashCode(q),System.identityHashCode(b));
            req(ExactBarrierRank749.takeOnce(arm,other)==null&&arm.get()==c);
            req(ExactBarrierRank749.takeOnce(arm,c)==c&&ExactBarrierRank749.takeOnce(arm,c)==null&&arm.get()==null&&!ExactBarrierRank749.reserveOnce(started));
            if((i&1)==0)c.request().clear();else c.barrier().clear();
            req(!ExactBarrierRank749.matchesArm(c,q,b,target,root,anchor,born,129,armNanos));
        }
        AtomicBoolean once=new AtomicBoolean();AtomicInteger wins=new AtomicInteger();
        try(var ex=Executors.newFixedThreadPool(8)){
            ArrayList<Future<?>> futures=new ArrayList<>();
            for(int i=0;i<64;i++)futures.add(ex.submit(()->{if(ExactBarrierRank749.reserveOnce(once))wins.incrementAndGet();}));
            for(var f:futures)f.get();
        }
        req(wins.get()==1);
        System.out.println("P121_STAGE755_ARM_CONTRACT 100000 exact identity/expiry/weak-reference/one-shot tests and concurrent reserve; synthetic only");
    }
}
