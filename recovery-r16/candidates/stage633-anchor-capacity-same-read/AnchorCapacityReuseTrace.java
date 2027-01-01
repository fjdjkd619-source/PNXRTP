package org.powernukkitx.terra.crosschunk.journal;

import java.nio.charset.StandardCharsets;

/** Sparse cumulative proof of actual live append check, not a row cache. */
public final class AnchorCapacityReuseTrace {
 public static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.anchorCapacitySameRead");
 public static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.anchorCapacitySameReadTrace");
 private static final ThreadLocal<Stats> LOCAL=ThreadLocal.withInitial(Stats::new);
 private AnchorCapacityReuseTrace(){}
 static boolean shadowThisCall(){
    if(!TRACE)return false;
    long n=LOCAL.get().calls+1;
    return n<=4||(n&255)==0;
 }
 static void record(boolean completing,boolean observedNew,boolean duplicateRead){
    if(!TRACE)return;
    var q=LOCAL.get();
    q.calls++;
    if(completing){q.complete++;if(observedNew)q.completeNew++;else q.completeExisting++;}
    else q.start++;
    if(duplicateRead){q.duplicate++;if(ENABLED)q.shadow++;}
    else q.avoided++;
 }
 static void afterUnlock(){
    if(!TRACE)return;
    var q=LOCAL.get();
    if(q.calls==q.last||q.calls==0||q.calls>4&&(q.calls&63)!=0)return;
    q.last=q.calls;
    String line="P121_ANCHOR_CAPACITY_SAME_READ n="+q.calls+" enabled="+ENABLED
      +" start="+q.start+" complete="+q.complete+" completeNew="+q.completeNew
      +" completeExisting="+q.completeExisting+" duplicate="+q.duplicate
      +" avoided="+q.avoided+" shadow="+q.shadow+" tid="+Thread.currentThread().threadId()+"\n";
    System.out.writeBytes(line.getBytes(StandardCharsets.UTF_8));
 }
 static long[] snapshot(){
    var q=LOCAL.get();
    return new long[]{q.calls,q.start,q.complete,q.completeNew,q.completeExisting,q.duplicate,q.avoided,q.shadow};
 }
 private static final class Stats {long calls,start,complete,completeNew,completeExisting,duplicate,avoided,shadow,last;}
}
