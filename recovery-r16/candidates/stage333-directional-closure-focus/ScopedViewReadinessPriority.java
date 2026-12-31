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

    /** Only actual player centers and measured movement; no synthetic requests.
     * Focus is sticky until actual native root finishes/leaves near view. */
    private static final class Track {
        double x,z;long at,changed;int dx,dz;
        Track(double x,double z,long now){this.x=x;this.z=z;this.at=now;}
        void update(double x,double z,long now){
            long dt=now-at;if(dt<100_000_000L)return;
            double ax=x-this.x,az=z-this.z,m=Math.hypot(ax,az),speed=m/(dt/1e9);
            if(m>32||speed>96){dx=0;dz=0;changed=0;}
            else if(m>.08){
                double major=Math.max(Math.abs(ax),Math.abs(az));
                dx=Math.abs(ax)>=major*.5?(ax>0?1:-1):0;
                dz=Math.abs(az)>=major*.5?(az>0?1:-1):0;changed=now;
            }else if(now-changed>1_000_000_000L){dx=0;dz=0;}
            this.x=x;this.z=z;this.at=now;
        }
    }
    private record Center(long id,long chunk,int dx,int dz){}
    private static final class Memory{
        final HashMap<Long,Track> players=new HashMap<>();
        long focus,player;boolean focused;Set<Long> sources;int next;
    }
    private static final Map<Generator,Memory> memories=Collections.synchronizedMap(new WeakHashMap<>());
    static long directionalRank(long target,long center,int dx,int dz){
        long x=(long)(int)(target>>32)-(int)(center>>32),z=(long)(int)target-(int)center,d=Math.max(Math.abs(x),Math.abs(z));
        if(d>12)return Long.MAX_VALUE;
        long forward=x*dx+z*dz,cross=Math.abs(x*dz-z*dx);
        if(d<=1)return d*4+(forward<0?1:0); // complete immediate safety neighborhood first
        if((dx!=0||dz!=0)&&forward>0&&cross<=1&&d<=3)return 8+d;
        return 32+d*4+(forward<0?1:0);
    }
    static long chooseRoot(Set<Long> roots,long center,int dx,int dz){
        long best=0,rank=Long.MAX_VALUE;
        for(long root:roots){long r=directionalRank(root,center,dx,dz);if(r<rank||(r==rank&&r!=Long.MAX_VALUE&&Long.compare(root,best)<0)){best=root;rank=r;}}
        return rank==Long.MAX_VALUE?Long.MIN_VALUE:best;
    }
    static boolean keepRoot(long focus,Set<Long> roots,long center,int dx,int dz){
        if(!roots.contains(focus)||distance(focus,center)>3)return false;
        long next=chooseRoot(roots,center,dx,dz);
        if(next==Long.MIN_VALUE)return false;
        // Finish admitted closure, unless a genuinely closer safety root is missing.
        return distance(next,center)>1||distance(focus,center)<=1;
    }
    static Snapshot withExactSources(Snapshot snapshot,Generator generator,org.powernukkitx.level.Level level){
        if(snapshot.empty()||!(generator instanceof CertifiedSourcePriority access))return snapshot;
        Memory m;
        synchronized(memories){m=memories.computeIfAbsent(generator,g->new Memory());}
        synchronized(m){
            long now=System.nanoTime();var list=new ArrayList<Center>();var ids=new HashSet<Long>();
            for(var p:level.getPlayers().values())if(p.isConnected()){
                long id=p.getId();ids.add(id);var t=m.players.computeIfAbsent(id,k->new Track(p.getX(),p.getZ(),now));
                t.update(p.getX(),p.getZ(),now);list.add(new Center(id,key(p.getChunkX(),p.getChunkZ()),t.dx,t.dz));
            }
            m.players.keySet().retainAll(ids);
            list.sort(Comparator.comparingLong(Center::id));if(list.size()>2)list.subList(2,list.size()).clear();
            if(list.isEmpty()){
                if(!m.focused||!snapshot.roots.contains(m.focus)){m.focus=snapshot.focus;m.sources=null;m.focused=true;m.player=0;}
                if(m.sources==null){var s=access.certifiedSourcePriority(level,(int)(m.focus>>32),(int)m.focus);if(s==null||s.isEmpty()||s.size()>289||!s.contains(m.focus))return snapshot;m.sources=Set.copyOf(s);}
                return new Snapshot(m.focus,snapshot.roots,m.sources,Set.of());
            }
            var centers=new HashSet<Long>();for(var c:list)centers.add(c.chunk);
            Center selected=null;
            if(m.focused)for(var c:list)if(c.id==m.player&&keepRoot(m.focus,snapshot.roots,c.chunk,c.dx,c.dz)){selected=c;break;}
            if(selected==null){
                long next=Long.MIN_VALUE;
                for(int i=0;i<list.size();i++){
                    var c=list.get(Math.floorMod(m.next+i,list.size()));
                    long candidate=chooseRoot(snapshot.roots,c.chunk,c.dx,c.dz);
                    if(candidate!=Long.MIN_VALUE){selected=c;next=candidate;m.next=(m.next+i+1)%list.size();break;}
                }
                if(selected==null){m.focused=false;m.sources=null;return snapshot;}
                m.focus=next;m.player=selected.id;m.sources=null;m.focused=true;
            }
            if(m.sources==null){
                var s=access.certifiedSourcePriority(level,(int)(m.focus>>32),(int)m.focus);
                if(s==null||s.isEmpty()||s.size()>289||!s.contains(m.focus)){m.focused=false;return snapshot;}
                m.sources=Set.copyOf(s);
                long n=FOCUS_SAMPLES.incrementAndGet();if(n==1||(n&127L)==0)System.out.printf("P121_DIRECTIONAL_CLOSURE_FOCUS %d target=%d,%d center=%d,%d heading=%d,%d sources=%d%n",n,(int)(m.focus>>32),(int)m.focus,(int)(selected.chunk>>32),(int)selected.chunk,selected.dx,selected.dz,m.sources.size());
            }
            return new Snapshot(m.focus,snapshot.roots,m.sources,Set.copyOf(centers));
        }
    }

    record Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> centers){
        Snapshot(long focus,Set<Long> roots){this(focus,roots,null,Set.of());}
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources){this(focus,roots,exactSources,Set.of());}
        boolean empty(){return roots.isEmpty();}
        int score(int state,int x,int z,int sourceRadius){
            if(empty()||sourceRadius<0||sourceRadius>16)return Integer.MAX_VALUE;
            if(state>=4){
                long here=key(x,z),d=distance(here,focus);
                if(d<=1)return state>=8?0:1;
                for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                    long xx=(long)x+dx,zz=(long)z+dz;
                    if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
                    long root=key((int)xx,(int)zz);
                    if(roots.contains(root)&&!centers.isEmpty()&&nearest(root,centers)<=1)return state>=8?2:3;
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
            if(state==2)return 4+(int)d;
            if(state==0)return 24+(int)d;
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
