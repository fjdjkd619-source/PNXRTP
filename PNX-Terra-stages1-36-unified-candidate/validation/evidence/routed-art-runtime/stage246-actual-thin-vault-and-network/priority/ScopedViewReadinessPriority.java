package org.powernukkitx.level.generator;

import java.util.*;
import java.util.function.LongPredicate;

/** Non-owning, bounded real request hints. No chunk, future, lease or permission
 * to progress: the ordinary stage/identity/dependency/publication checks stay
 * authoritative. The oldest actual pending send is a closure focus; one in
 * eight dispatch slots retains the ordinary oldest-work preference. */
final class ScopedViewReadinessPriority {
    static final int CAP=128;
    static final long TTL=60_000_000_000L;
    private static final long PRUNE_INTERVAL=1_000_000_000L;
    private final LinkedHashMap<Long,Long> active=new LinkedHashMap<>();
    private boolean closed;
    private long lastPrune;
    synchronized void note(long key,long now,LongPredicate unfinished) {
        if(closed||!unfinished.test(key))return;
        if(active.containsKey(key)){active.put(key,now);return;}
        if(active.size()>=CAP&&now-lastPrune>=PRUNE_INTERVAL)prune(now,unfinished);
        if(active.size()<CAP)active.put(key,now);
    }
    private void prune(long now,LongPredicate unfinished){
        active.entrySet().removeIf(e->now-e.getValue()>TTL||!unfinished.test(e.getKey()));
        lastPrune=now;
    }
    synchronized Snapshot live(long now,LongPredicate unfinished){
        prune(now,unfinished);
        if(active.isEmpty())return new Snapshot(0,Set.of());
        return new Snapshot(active.firstEntry().getKey(),Set.copyOf(active.keySet()));
    }
    synchronized void dropUnless(long key,LongPredicate unfinished){
        if(active.containsKey(key)&&!unfinished.test(key))active.remove(key);
    }
    synchronized int size(){return active.size();}
    synchronized void close(){closed=true;active.clear();}

    record Snapshot(long focus,Set<Long> roots){
        boolean empty(){return roots.isEmpty();}
        int score(int state,int x,int z,int sourceRadius){
            if(empty()||sourceRadius<0||sourceRadius>16)return Integer.MAX_VALUE;
            if(state>=4){
                for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                    long xx=(long)x+dx,zz=(long)z+dz;
                    if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
                    if(roots.contains((xx<<32)|(zz&0xffffffffL)))return state>=8?0:1;
                }
                // State 4 is NEEDS_POPULATION: remote source anchors also have
                // to publish their durable population marker before the focus
                // can cross its full-radius barrier. Do not rank them as
                // unrelated background merely because they are not visible.
                if(state!=4)return Integer.MAX_VALUE;
            }
            long xx=(int)(focus>>32),zz=(int)focus;
            long d=Math.max(Math.abs((long)x-xx),Math.abs((long)z-zz));
            if(d>sourceRadius+1)return Integer.MAX_VALUE;
            // Ready source population precedes more speculative base terrain.
            // Keep the entire conservative reach and the one-in-eight fairness.
            return (state==4?2:32)+(int)d;
        }
    }

    static <T> List<T> interleave(List<T> preferred,List<T> oldest,long start,int slots){
        if(preferred.size()!=oldest.size()||slots<0||slots>preferred.size())throw new IllegalArgumentException();
        var seen=Collections.newSetFromMap(new IdentityHashMap<T,Boolean>());
        var result=new ArrayList<T>(preferred.size());int a=0,b=0;
        for(int i=0;i<slots;i++){
            T next;
            if(((start+i)&7)==7){while(seen.contains(oldest.get(b)))b++;next=oldest.get(b++);}
            else{while(seen.contains(preferred.get(a)))a++;next=preferred.get(a++);}
            if(!seen.add(next))throw new IllegalArgumentException("duplicate dispatch");result.add(next);
        }
        for(T e:preferred)if(seen.add(e))result.add(e);
        if(result.size()!=preferred.size())throw new IllegalArgumentException("incomplete dispatch partition");
        return result;
    }
}
