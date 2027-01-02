package ru.leshaxarisha.pnxrtp;

import java.util.HashSet;
import java.util.List;
import java.util.Map;

/** Pure gate for an additional read-only snapshot after one complete SPAWN
 * batch. Does not confer native demand or storage authority. */
final class Stage762BatchPipeline {
    static boolean eligible(boolean spawn,int speed,int memory,int interval,int cap,boolean nearOnly,
                            int pending,int nativeOutstanding,boolean probeBusy,boolean noPlayers,boolean noIssued) {
        return spawn&&speed==4&&memory>=0&&memory<65&&interval==1&&cap==2&&!nearOnly
                &&pending==0&&nativeOutstanding==0&&!probeBusy&&noPlayers&&noIssued;
    }

    static boolean nativeIdle(int queued,int suspended,int inFlight) {
        return queued==0&&suspended==0&&inFlight==0;
    }

    static <C> boolean exactBatch(List<C> wanted,Map<C,?> results) {
        if(wanted==null||results==null||wanted.isEmpty()||wanted.size()>24||results.size()!=wanted.size())return false;
        var keys=new HashSet<>(wanted);
        return keys.size()==wanted.size()&&!keys.contains(null)&&keys.equals(results.keySet());
    }

    static <C,R> boolean fullPersisted(List<C> wanted,Map<C,R> results,R persisted) {
        if(persisted==null||!exactBatch(wanted,results))return false;
        for(var c:wanted)if(!persisted.equals(results.get(c)))return false;
        return true;
    }
}
