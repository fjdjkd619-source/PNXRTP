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
        if(active.containsKey(key)){active.remove(key);active.put(key,now);return;}
        if(active.size()>=CAP&&now-lastPrune>=PRUNE_INTERVAL)prune(now,unfinished);
        // Evict only an ordering hint, never an actual generation demand. Ordinary oldest lane remains.
        if(active.size()>=CAP)active.remove(active.firstEntry().getKey());
        active.put(key,now);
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

    // Ordering only: use actual current player positions, not a fabricated view center.
    // Stale network hints remain in the normal registry and its oldest fairness lane.
    static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
    static long distance(long a,long b){
        return Math.max(Math.abs((long)(int)(a>>32)-(int)(b>>32)),Math.abs((long)(int)a-(int)b));
    }
    static long nearest(long k,Set<Long> centers){
        long d=Long.MAX_VALUE;for(long c:centers)d=Math.min(d,distance(k,c));return d;
    }
    static Snapshot focusFor(Snapshot snapshot,Set<Long> centers){
        if(snapshot.empty()||centers.isEmpty())return snapshot;
        var current=new TreeSet<Long>();
        for(long k:snapshot.roots)if(nearest(k,centers)<=12)current.add(k);
        if(current.isEmpty())return snapshot;
        long best=current.first(),min=nearest(best,centers);
        for(long k:current){long d=nearest(k,centers);if(d<min){best=k;min=d;}}
        // Preserve a still-near closure focus instead of thrashing each refill.
        if(current.contains(snapshot.focus)&&nearest(snapshot.focus,centers)<=min+1)best=snapshot.focus;
        return new Snapshot(best,Set.copyOf(current),null,Set.copyOf(centers));
    }
    static long debtScore(long distance,int terrainMissing,int anchorMissing) {
        return Math.min(distance,1000000L)*12L+terrainMissing*3L+anchorMissing;
    }
    static final java.util.concurrent.atomic.AtomicLong FOCUS_SAMPLES=new java.util.concurrent.atomic.AtomicLong();
    static Snapshot withExactSources(Snapshot snapshot,Generator generator,org.powernukkitx.level.Level level) {
        if(snapshot.empty())return snapshot;
        var centers=new HashSet<Long>();
        for(var player:level.getPlayers().values())if(player.isConnected())centers.add(key(player.getChunkX(),player.getChunkZ()));
        snapshot=focusFor(snapshot,centers);
        if(!(generator instanceof CertifiedSourcePriority access))return snapshot;
        if(centers.isEmpty()){
            var sources=access.certifiedSourcePriority(level,(int)(snapshot.focus>>32),(int)snapshot.focus);
            if(sources==null||sources.isEmpty()||sources.size()>289||!sources.contains(snapshot.focus))return snapshot;
            return new Snapshot(snapshot.focus,snapshot.roots,Set.copyOf(sources),snapshot.centers);
        }
        // Real pending send roots only; evaluate bounded closest candidates per player.
        var candidates=new LinkedHashSet<Long>();candidates.add(snapshot.focus);
        final Snapshot current=snapshot;
        int players=0;
        for(long center:new TreeSet<Long>(centers)){
            if(players++>=2)break;
            current.roots.stream().filter(k->distance(k,center)<=12)
                .sorted(Comparator.comparingLong((Long k)->distance(k,center)).thenComparingLong(Long::longValue))
                .limit(4).forEach(candidates::add);
        }
        long best=snapshot.focus,bestCost=Long.MAX_VALUE;
        Set<Long> bestSources=null;
        for(long candidate:candidates){
            var sources=access.certifiedSourcePriority(level,(int)(candidate>>32),(int)candidate);
            if(sources==null||sources.isEmpty()||sources.size()>289||!sources.contains(candidate))continue;
            int terrain=0,anchor=0;
            for(long source:sources){
                var physical=level.getPhysicalChunkIfLoaded((int)(source>>32),(int)source);
                int state=physical==null?-1:physical.getGenerationState().getNativeId();
                if(state<2)terrain++;
                if(state<4)anchor++;
            }
            // Native stage IDs are heuristic only: no completion is inferred, no barrier altered.
            long cost=debtScore(nearest(candidate,centers),terrain,anchor);
            if(cost<bestCost||(cost==bestCost&&candidate==snapshot.focus)){
                best=candidate;bestCost=cost;bestSources=Set.copyOf(sources);
            }
        }
        if(bestSources==null)return snapshot;
        long n=FOCUS_SAMPLES.incrementAndGet();
        if(n==1||(n&1023L)==0)System.out.printf("P121_CLOSURE_DEBT_FOCUS sample=%d target=%d,%d debt=%d candidates=%d sources=%d%n",n,(int)(best>>32),(int)best,bestCost,candidates.size(),bestSources.size());
        return new Snapshot(best,snapshot.roots,bestSources,snapshot.centers);
    }

    record Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> centers){
        Snapshot(long focus,Set<Long> roots){this(focus,roots,null,Set.of());}
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources){this(focus,roots,exactSources,Set.of());}
        boolean empty(){return roots.isEmpty();}
        int score(int state,int x,int z,int sourceRadius){
            if(empty()||sourceRadius<0||sourceRadius>16)return Integer.MAX_VALUE;
            if(state>=4){
                for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                    long xx=(long)x+dx,zz=(long)z+dz;
                    if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
                    if(roots.contains((xx<<32)|(zz&0xffffffffL))){
                        if(centers.isEmpty())return state>=8?0:1;
                        long near=nearest(key(x,z),centers);
                        if(near<=12)return (int)near*2+(state>=8?0:1);
                    }
                }
                return Integer.MAX_VALUE;
            }
            long xx=(int)(focus>>32),zz=(int)focus;
            long d=Math.max(Math.abs((long)x-xx),Math.abs((long)z-zz));
            if(d>sourceRadius+1)return Integer.MAX_VALUE;
            if(exactSources!=null){
                if(state==2&&!exactSources.contains(((long)x<<32)|(z&0xffffffffL)))return Integer.MAX_VALUE;
                if(state==0){
                    boolean needed=false;
                    for(int dx=-1;dx<=1&&!needed;dx++)for(int dz=-1;dz<=1;dz++){
                        long sx=(long)x+dx,sz=(long)z+dz;
                        if(sx<Integer.MIN_VALUE||sx>Integer.MAX_VALUE||sz<Integer.MIN_VALUE||sz>Integer.MAX_VALUE)continue;
                        if(exactSources.contains((sx<<32)|(sz&0xffffffffL))){needed=true;break;}
                    }
                    if(!needed)return Integer.MAX_VALUE;
                }
            }
            // TerraGenerator.getGenerationTasks() maps NEEDS_STRUCTURE_PP (2)
            // to actual anchor population, stopping at NEEDS_POPULATION (4).
            // State 4 is asynchronous cross-chunk finalization, NOT source
            // population. Favor already prepared sources over more terrain;
            // never prioritize remote finalization or expand its barriers.
            if(state==2)return (centers.isEmpty()?2:26)+(int)d;
            if(state==0)return (centers.isEmpty()?32:58)+(int)d;
            return Integer.MAX_VALUE;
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
