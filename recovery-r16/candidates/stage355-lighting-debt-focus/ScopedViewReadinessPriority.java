package org.powernukkitx.level.generator;

import java.util.*;
import java.util.function.LongPredicate;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;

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

    record Near(Set<Long> urgent,Set<Long> closure,long focus,boolean focused){}
    private static final class Memory { long at;Set<Long> centers=Set.of();Near near;long sourceFocus;Set<Long> sources;boolean sourceKnown; }
    private static final Map<Level,Memory> memory=Collections.synchronizedMap(new WeakHashMap<>());
    private static final boolean DEBT_ENABLED=Boolean.getBoolean("pnxterra.light.debt");
    private static final java.util.concurrent.atomic.AtomicLong ACTIVE=new java.util.concurrent.atomic.AtomicLong();
    private static final java.util.concurrent.atomic.AtomicLong WITNESSES=new java.util.concurrent.atomic.AtomicLong();
    static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
    static long distance(long a,long b){return Math.max(Math.abs((long)(int)(a>>32)-(int)(b>>32)),Math.abs((long)(int)a-(int)b));}
    static long nearest(long k,Set<Long> centers){long d=Long.MAX_VALUE;for(long c:centers)d=Math.min(d,distance(k,c));return d;}
    static Set<Long> ring(Set<Long> centers,int radius){
        var result=new HashSet<Long>();
        for(long c:centers)for(int dx=-radius;dx<=radius;dx++)for(int dz=-radius;dz<=radius;dz++){
            long x=(long)(int)(c>>32)+dx,z=(long)(int)c+dz;if(x>=Integer.MIN_VALUE&&x<=Integer.MAX_VALUE&&z>=Integer.MIN_VALUE&&z<=Integer.MAX_VALUE)result.add(key((int)x,(int)z));
        }
        return result;
    }
    static Near analyze(Set<Long> centers,java.util.function.LongPredicate unfinished,java.util.function.LongToIntFunction state){
        var urgent=new HashSet<Long>();for(long k:ring(centers,1))if(unfinished.test(k))urgent.add(k);
        var closure=ring(urgent,1);long selected=0,rank=Long.MAX_VALUE;boolean found=false;
        // Only choose a source-closure focus when a true near target/neighbour
        // is still below the native lighting readiness state. Already ready
        // initial-lighting tasks receive the urgent tier directly.
        for(long k:closure){
            int st=state.applyAsInt(k);if(st<0||st>=8)continue;
            long d=nearest(k,centers),r=d*16L+(8-st);
            if(!found||r<rank||(r==rank&&Long.compare(k,selected)<0)){selected=k;rank=r;found=true;}
        }
        return new Near(Set.copyOf(urgent),Set.copyOf(closure),selected,found);
    }
    static Snapshot withExactSources(Snapshot snapshot,Generator generator,Level level){
        if(!DEBT_ENABLED||snapshot.empty()||!(generator instanceof CertifiedSourcePriority access))return snapshot;
        var centers=new TreeSet<Long>();for(var player:level.getPlayers().values())if(player.isConnected()){
            centers.add(key(player.getChunkX(),player.getChunkZ()));if(centers.size()>=2)break;
        }
        Memory m;synchronized(memory){m=memory.computeIfAbsent(level,k->new Memory());}
        synchronized(m){
            long now=System.nanoTime();if(m.near==null||!m.centers.equals(centers)||now-m.at>=100_000_000L){
                m.centers=Set.copyOf(centers);m.at=now;
                m.near=analyze(m.centers,k->{
                    var loaded=level.getPhysicalChunkIfLoaded((int)(k>>32),(int)k);
                    return level.isChunkViewRetained(k)&&(!(loaded instanceof Chunk c)||c.isDiscarded()||!c.isGenerationComplete()||!c.isLightingReady()||!c.isAvailable()||c.isGenerationPublicationPending());
                },k->{var loaded=level.getPhysicalChunkIfLoaded((int)(k>>32),(int)k);return loaded instanceof Chunk c&&!c.isDiscarded()?c.getGenerationState().getNativeId():-1;});
            }
            Near n=m.near;if(!n.urgent().isEmpty()){long hits=ACTIVE.incrementAndGet();if(hits==1||(hits&65535L)==0)System.out.printf("P121_LIGHTING_DEBT_ACTIVE samples=%d urgent=%d closure=%d%n",hits,n.urgent().size(),n.closure().size());}long focus=n.focused()?n.focus():snapshot.focus();
            if(!m.sourceKnown||m.sourceFocus!=focus){
                var sources=access.certifiedSourcePriority(level,(int)(focus>>32),(int)focus);
                m.sources=sources==null||sources.isEmpty()||sources.size()>289||!sources.contains(focus)?null:Set.copyOf(sources);
                m.sourceFocus=focus;m.sourceKnown=true;
                if(!n.urgent().isEmpty()){long count=WITNESSES.incrementAndGet();if(count==1||(count&127L)==0)System.out.printf("P121_LIGHTING_DEBT_FOCUS %d urgent=%d closure=%d focus=%d,%d exact=%d%n",count,n.urgent().size(),n.closure().size(),(int)(focus>>32),(int)focus,m.sources==null?0:m.sources.size());}
            }
            return new Snapshot(focus,snapshot.roots(),m.sources,n.urgent(),n.closure());
        }
    }
    record Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> urgent,Set<Long> closure){
        Snapshot(long focus,Set<Long> roots){this(focus,roots,null,Set.of(),Set.of());}
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources){this(focus,roots,exactSources,Set.of(),Set.of());}
        boolean empty(){return roots.isEmpty();}
        int score(int state,int x,int z,int sourceRadius){
            if(empty()||sourceRadius<0||sourceRadius>16)return Integer.MAX_VALUE;
            long here=key(x,z);
            if(state>=8&&urgent.contains(here))return 0;
            if(state>=4&&closure.contains(here))return state>=8?1:2;
            if(state>=4){
                for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                    long xx=(long)x+dx,zz=(long)z+dz;
                    if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
                    if(roots.contains((xx<<32)|(zz&0xffffffffL)))return state>=8?(urgent.isEmpty()?0:12):(urgent.isEmpty()?1:13);
                }
                return Integer.MAX_VALUE;
            }
            long xx=(int)(focus>>32),zz=(int)focus;
            long d=Math.max(Math.abs((long)x-xx),Math.abs((long)z-zz));
            if(d>sourceRadius+1)return Integer.MAX_VALUE;
            if(exactSources!=null){
                if(state==2&&!exactSources.contains(here))return Integer.MAX_VALUE;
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
            if(state==2)return (urgent.isEmpty()?2:3)+(int)d;
            if(state==0)return (urgent.isEmpty()?32:24)+(int)d;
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
