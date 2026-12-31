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
    record Blocker(long key,int state,int impact){}
    record Multi(Map<Long,Integer> anchors,Map<Long,Integer> terrain,int maxAnchor,int maxTerrain,int blockers){}
    static final int MULTI_CAP=4;
    record JoinBudget(long center,int radius,int remaining){}
    static Set<Long> loginRoots(JoinBudget join,Set<Long> requests,LongPredicate unfinished){
        if(join.remaining()<=0||join.radius()<1||join.radius()>8)return Set.of();
        var roots=new ArrayList<Long>();for(long k:requests)if(distance(k,join.center())<=join.radius()&&unfinished.test(k))roots.add(k);
        roots.sort(Comparator.comparingLong((Long k)->distance(k,join.center())).thenComparingLong(k->Math.abs((long)(int)(k>>32)-(int)(join.center()>>32))+Math.abs((long)(int)k.longValue()-(int)join.center())).thenComparingLong(Long::longValue));
        return Set.copyOf(roots.subList(0,Math.min(roots.size(),Math.min(64,join.remaining()))));
    }
    static List<Blocker> combinedJoinBlockers(List<Blocker> current,List<Blocker> join){
        if(join.isEmpty())return current;
        var result=new LinkedHashMap<Long,Blocker>();
        for(int i=0;i<Math.min(2,current.size());i++){var b=current.get(i);result.put(b.key(),new Blocker(b.key(),b.state(),2*b.impact()));}
        for(var b:join){if(result.size()>=MULTI_CAP)break;result.merge(b.key(),b,(a,f)->new Blocker(a.key(),a.state(),a.impact()+f.impact()));}
        for(var b:current){if(result.size()>=MULTI_CAP)break;result.putIfAbsent(b.key(),new Blocker(b.key(),b.state(),2*b.impact()));}
        return List.copyOf(result.values());
    }
    private static final class Memory {
        long at;Set<Long> centers=Set.of();Near near;long sourceFocus;Set<Long> sources;boolean sourceKnown;Multi multi;List<Blocker> blockers=List.of();Set<Long> login=Set.of(),loginClosure=Set.of();
        final LinkedHashMap<Long,Set<Long>> known=new LinkedHashMap<>(16,.75f,true);
        final Map<UUID,ScopedExplicitViewDemand.Motion> motion=new HashMap<>();
        boolean forwardActive;
    }
    private static final Map<Level,Memory> memory=Collections.synchronizedMap(new WeakHashMap<>());
    private static final boolean DEBT_ENABLED=Boolean.getBoolean("pnxterra.light.debt");
    private static final boolean MULTI_ENABLED=Boolean.getBoolean("pnxterra.light.multiDebt");
    private static final boolean JOIN_ENABLED=Boolean.getBoolean("pnxterra.light.initialCohort");
    private static final boolean FORWARD_FOCUS=Boolean.getBoolean("pnxterra.light.forwardSourceFocus");
    private static final boolean RETAINED_FILTER=Boolean.getBoolean("pnxterra.light.retainedRootFilter");
    private static final java.util.concurrent.atomic.AtomicLong RETAINED_FILTER_HITS=new java.util.concurrent.atomic.AtomicLong();
    /** Only trim non-owning priority hints. If no actual retained COMPLETE demand is
     * visible the original snapshot remains; underlying native queues/ownership/oldest fairness unchanged. */
    static Snapshot retainedRoots(Snapshot original,Set<Long> centers,LongPredicate actual){
        if(centers.isEmpty()||original.roots().isEmpty()||original.exactSources()!=null||!original.urgent().isEmpty())return original;
        var retained=new HashSet<Long>();for(long k:original.roots())if(actual.test(k))retained.add(k);
        if(retained.isEmpty()||retained.size()==original.roots().size())return original;
        long focus=original.focus();
        if(!retained.contains(focus))focus=retained.stream().min(Comparator.comparingLong((Long k)->nearest(k,centers)).thenComparingLong(Long::longValue)).orElseThrow();
        return new Snapshot(focus,Set.copyOf(retained));
    }
    private static final java.util.concurrent.atomic.AtomicLong FORWARD_FOCUS_HITS=new java.util.concurrent.atomic.AtomicLong();
    private static final java.util.concurrent.atomic.AtomicLong FORWARD_EXIT_HITS=new java.util.concurrent.atomic.AtomicLong();
    private static final java.util.concurrent.atomic.AtomicLong JOIN_HITS=new java.util.concurrent.atomic.AtomicLong();
    private static final java.util.concurrent.atomic.AtomicLong ACTIVE=new java.util.concurrent.atomic.AtomicLong();
    private static final java.util.concurrent.atomic.AtomicLong MULTI_HITS=new java.util.concurrent.atomic.AtomicLong();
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
        return analyzeRoots(centers,urgent,state);
    }
    static Near analyzeRoots(Set<Long> centers,Set<Long> urgent,java.util.function.LongToIntFunction state){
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
    record Traveler(UUID identity,long center,double x,double z,boolean spawned){}
    record Heading(long center,ScopedExplicitViewDemand.Motion motion){}
    static boolean exactNearReady(Set<Long> centers,LongPredicate ready){
        if(centers.isEmpty())return false;
        for(long c:centers){
            // Signed edge never qualifies as a full 3x3.
            if(ring(Set.of(c),1).size()!=9)return false;
        }
        for(long k:ring(centers,1))if(!ready.test(k))return false;
        return true;
    }
    /** No synthetic demand: the caller supplies only retained genuine native
     * COMPLETE requests. Choose no more than four roots, fair round-robin
     * between actual headings, closest forward band first. */
    static Set<Long> forwardRoots(List<Heading> headings,LongPredicate eligible,java.util.function.LongToIntFunction state){
        var options=new ArrayList<List<Long>>();
        for(var h:headings){
            var keys=new ArrayList<>(ScopedExplicitViewDemand.forwardKeys((int)(h.center()>>32),(int)h.center(),h.motion(),eligible));
            var captured=new HashMap<Long,Integer>();for(long k:keys)captured.put(k,state.applyAsInt(k));
            keys.sort(Comparator.comparingLong((Long k)->distance(k,h.center()))
                .thenComparing(Comparator.comparingInt((Long k)->captured.get(k)).reversed())
                .thenComparingLong(Long::longValue));
            options.add(keys);
        }
        var selected=new LinkedHashSet<Long>();
        // Reserve one actual root per player first; shared root counts for both.
        for(var keys:options)if(!keys.isEmpty())selected.add(keys.getFirst());
        for(int i=0;selected.size()<4&&i<9;i++)
            for(var keys:options){if(i<keys.size())selected.add(keys.get(i));if(selected.size()>=4)break;}
        return Set.copyOf(selected);
    }
    /** A blocker is only a real current missing native neighbour (including the
     * target itself) of an actual retained near send. Score shared blockers by
     * how many missing chunks depend on them. Reserve one focus per real
     * player when available; no synthetic demand or completion flag. */
    static List<Blocker> selectBlockers(Near near,Set<Long> centers,java.util.function.LongToIntFunction state){
        return selectBlockers(near,centers,state,2);
    }
    static List<Blocker> selectBlockers(Near near,Set<Long> centers,java.util.function.LongToIntFunction state,int range){
        if(near.urgent().isEmpty()||centers.isEmpty())return List.of();
        var counts=new HashMap<Long,Integer>();
        for(long urgent:near.urgent())for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
            long xx=(long)(int)(urgent>>32)+dx,zz=(long)(int)urgent+dz;
            if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
            long dep=key((int)xx,(int)zz);int st=state.applyAsInt(dep);if(st>=0&&st<8)counts.merge(dep,1,Integer::sum);
        }
        var ordered=new ArrayList<Blocker>();
        for(var row:counts.entrySet())ordered.add(new Blocker(row.getKey(),state.applyAsInt(row.getKey()),row.getValue()));
        ordered.removeIf(b->b.state()<0||b.state()>=8);
        ordered.sort(Comparator.comparingInt(Blocker::impact).reversed()
            .thenComparingLong(b->nearest(b.key(),centers)).thenComparing(Comparator.comparingInt(Blocker::state).reversed()).thenComparingLong(Blocker::key));
        var result=new ArrayList<Blocker>();var seen=new HashSet<Long>();
        for(long center:new TreeSet<>(centers)){
            if(result.size()>=MULTI_CAP)break;
            for(var b:ordered)if(distance(center,b.key())<=range&&seen.add(b.key())){result.add(b);break;}
        }
        for(var b:ordered){if(result.size()>=MULTI_CAP)break;if(seen.add(b.key()))result.add(b);}
        return List.copyOf(result);
    }
    static Multi weighted(List<Blocker> blockers,java.util.function.LongFunction<Set<Long>> cert){
        var anchors=new HashMap<Long,Integer>();int accepted=0;
        for(var b:blockers){
            Set<Long> src=cert.apply(b.key());
            if(src==null||src.isEmpty()||src.size()>289||!src.contains(b.key()))continue;
            accepted++;
            for(long key:src)anchors.merge(key,b.impact(),Integer::sum);
        }
        if(anchors.isEmpty())return null;
        var terrain=new HashMap<Long,Integer>();
        for(var a:anchors.entrySet())for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
            long k=a.getKey(),xx=(long)(int)(k>>32)+dx,zz=(long)(int)k+dz;
            if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
            terrain.merge(key((int)xx,(int)zz),a.getValue(),Math::max);
        }
        int am=anchors.values().stream().mapToInt(Integer::intValue).max().orElseThrow(),tm=terrain.values().stream().mapToInt(Integer::intValue).max().orElseThrow();
        return new Multi(Map.copyOf(anchors),Map.copyOf(terrain),am,tm,accepted);
    }
    static Set<Long> exact(Memory m,CertifiedSourcePriority access,Level level,long key){
        if(m.known.containsKey(key))return m.known.get(key);
        var src=access.certifiedSourcePriority(level,(int)(key>>32),(int)key);
        var checked=src==null||src.isEmpty()||src.size()>289||!src.contains(key)?null:Set.copyOf(src);
        if(checked!=null){m.known.put(key,checked);while(m.known.size()>32)m.known.remove(m.known.firstEntry().getKey());}return checked;
    }
    static Snapshot withExactSources(Snapshot incoming,Generator generator,Level level){
        if(!DEBT_ENABLED||incoming.empty()||!(generator instanceof CertifiedSourcePriority access))return incoming;
        var centers=new TreeSet<Long>();var joining=new ArrayList<JoinBudget>();int holders=0;
        List<Traveler> travelers=FORWARD_FOCUS?new ArrayList<>(2):List.of();boolean allSpawned=true,overflow=false,filterReady=RETAINED_FILTER;
        for(var player:level.getPlayers().values())if(player.isConnected()){
            long k=key(player.getChunkX(),player.getChunkZ());centers.add(k);
            if(RETAINED_FILTER&&!player.spawned)filterReady=false;
            if(FORWARD_FOCUS){
                UUID identity=player.getUniqueId();
                if(identity==null||!player.spawned)allSpawned=false;
                if(identity!=null)travelers.add(new Traveler(identity,k,player.getX(),player.getZ(),player.spawned));
            }
            if(JOIN_ENABLED&&!player.spawned){
                int threshold=player.getServer().getSettings().chunkSettings().spawnThreshold();
                int remaining=(int)Math.max(0L,(long)threshold-player.getPlayerChunkManager().getLevelChunksSentSinceStart());
                joining.add(new JoinBudget(k,Math.max(1,Math.min(8,player.getViewDistance())),remaining));
            }
            if(++holders>=2)break;
        }
        if((FORWARD_FOCUS||RETAINED_FILTER)&&level.getPlayers().size()>2&&level.getPlayers().values().stream().filter(p->p.isConnected()).limit(3).count()>2)overflow=true;
        Snapshot snapshot=filterReady&&!overflow&&!centers.isEmpty()&&joining.isEmpty()?retainedRoots(incoming,centers,k->level.isChunkViewRetained(k)&&level.hasCompleteChunkGenerationDemand((int)(k>>32),(int)k)):incoming;
        if(snapshot!=incoming){
            long n=RETAINED_FILTER_HITS.incrementAndGet();if(n<=8||(n&127L)==0)
                System.out.printf("P121_RETAINED_ROOT_FILTER n=%d original=%d retained=%d focusChanged=%s%n",n,incoming.roots().size(),snapshot.roots().size(),incoming.focus()!=snapshot.focus());
        }
        Memory m;synchronized(memory){m=memory.computeIfAbsent(level,k->new Memory());}
        synchronized(m){
            long now=System.nanoTime();if(m.near==null||!m.centers.equals(centers)||now-m.at>=100_000_000L){
                m.centers=Set.copyOf(centers);m.at=now;
                java.util.function.LongToIntFunction state=k->{var loaded=level.getPhysicalChunkIfLoaded((int)(k>>32),(int)k);return loaded instanceof Chunk c&&!c.isDiscarded()?c.getGenerationState().getNativeId():-1;};
                LongPredicate unfinished=k->{
                    var loaded=level.getPhysicalChunkIfLoaded((int)(k>>32),(int)k);
                    return level.isChunkViewRetained(k)&&(!(loaded instanceof Chunk c)||c.isDiscarded()||!c.isGenerationComplete()||!c.isLightingReady()||!c.isAvailable()||c.isGenerationPublicationPending());
                };
                m.near=analyze(m.centers,unfinished,state);
                if(FORWARD_FOCUS){
                    boolean before=m.forwardActive;m.forwardActive=false;
                    var live=new HashSet<UUID>();var headings=new ArrayList<Heading>();
                    for(var traveler:travelers){
                        live.add(traveler.identity());
                        var observed=ScopedExplicitViewDemand.observe(m.motion.get(traveler.identity()),traveler.x(),traveler.z(),now);
                        m.motion.put(traveler.identity(),observed);
                        if(traveler.spawned())headings.add(new Heading(traveler.center(),observed));
                    }
                    m.motion.keySet().removeIf(id->!live.contains(id));
                    // A missing/unretained physical near chunk is not "ready".
                    LongPredicate ready=k->{var loaded=level.getPhysicalChunkIfLoaded((int)(k>>32),(int)k);
                        return level.isChunkViewRetained(k)&&loaded instanceof Chunk c&&!c.isDiscarded()
                            &&c.isGenerationComplete()&&c.isLightingReady()&&c.isAvailable()&&!c.isGenerationPublicationPending();};
                    if(!overflow&&allSpawned&&joining.isEmpty()&&m.near.urgent().isEmpty()&&exactNearReady(m.centers,ready)){
                        var forward=forwardRoots(headings,k->snapshot.roots().contains(k)&&unfinished.test(k)
                            &&level.hasCompleteChunkGenerationDemand((int)(k>>32),(int)k),state);
                        if(!forward.isEmpty()){
                            m.near=analyzeRoots(m.centers,forward,state);m.forwardActive=true;
                            long n=FORWARD_FOCUS_HITS.incrementAndGet();
                            if(n<=8||(n&127L)==0)System.out.printf("P121_FORWARD_SOURCE_FOCUS n=%d roots=%d closure=%d nearReady=true%n",n,forward.size(),m.near.closure().size());
                        }
                    }
                    if(before&&!m.forwardActive){
                        long n=FORWARD_EXIT_HITS.incrementAndGet();
                        if(n<=8||(n&127L)==0)System.out.printf("P121_FORWARD_SOURCE_EXIT n=%d nearHoles=%d%n",n,m.near.urgent().size());
                    }
                }
                if(JOIN_ENABLED){
                    var actual=new HashSet<Long>();for(var join:joining)actual.addAll(loginRoots(join,snapshot.roots(),unfinished));
                    actual.removeAll(m.near.urgent());m.login=Set.copyOf(actual);m.loginClosure=ring(m.login,1);
                    if(!m.login.isEmpty()){long n=JOIN_HITS.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_INITIAL_COHORT n=%d roots=%d closure=%d%n",n,m.login.size(),m.loginClosure.size());}
                }
                if(MULTI_ENABLED){
                    var selected=selectBlockers(m.near,m.centers,state,m.forwardActive?5:2);
                    if(JOIN_ENABLED&&!m.login.isEmpty()){
                        var initial=new Near(m.login,m.loginClosure,0,false);
                        selected=combinedJoinBlockers(selected,selectBlockers(initial,m.centers,state,8));
                    }
                    if(!selected.equals(m.blockers)||(m.multi==null&&!selected.isEmpty())){
                        m.blockers=selected;m.multi=weighted(selected,k->exact(m,access,level,k));
                        if(m.multi!=null){long n=MULTI_HITS.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_MULTI_DEBT n=%d blockers=%d anchors=%d terrain=%d maxImpact=%d%n",n,m.multi.blockers(),m.multi.anchors().size(),m.multi.terrain().size(),m.multi.maxAnchor());}
                    }
                }
            }
            Near n=m.near;if(!n.urgent().isEmpty()){long hits=ACTIVE.incrementAndGet();if(hits==1||(hits&65535L)==0)System.out.printf("P121_LIGHTING_DEBT_ACTIVE samples=%d urgent=%d closure=%d%n",hits,n.urgent().size(),n.closure().size());}long focus=n.focused()?n.focus():snapshot.focus();
            if(!m.sourceKnown||m.sourceFocus!=focus){
                if(MULTI_ENABLED)m.sources=exact(m,access,level,focus);
                else{
                    var sources=access.certifiedSourcePriority(level,(int)(focus>>32),(int)focus);
                    m.sources=sources==null||sources.isEmpty()||sources.size()>289||!sources.contains(focus)?null:Set.copyOf(sources);
                }
                m.sourceFocus=focus;m.sourceKnown=true;
                if(!n.urgent().isEmpty()){long count=WITNESSES.incrementAndGet();if(count==1||(count&127L)==0)System.out.printf("P121_LIGHTING_DEBT_FOCUS %d urgent=%d closure=%d focus=%d,%d exact=%d%n",count,n.urgent().size(),n.closure().size(),(int)(focus>>32),(int)focus,m.sources==null?0:m.sources.size());}
            }
            return new Snapshot(focus,snapshot.roots(),m.sources,n.urgent(),n.closure(),m.multi,m.login,m.loginClosure);
        }
    }
    record Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> urgent,Set<Long> closure,Multi multi,Set<Long> login,Set<Long> loginClosure){
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> urgent,Set<Long> closure,Multi multi){this(focus,roots,exactSources,urgent,closure,multi,Set.of(),Set.of());}
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> urgent,Set<Long> closure){this(focus,roots,exactSources,urgent,closure,null);}
        Snapshot(long focus,Set<Long> roots){this(focus,roots,null,Set.of(),Set.of());}
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources){this(focus,roots,exactSources,Set.of(),Set.of());}
        boolean empty(){return roots.isEmpty();}
        int score(int state,int x,int z,int sourceRadius){
            if(empty()||sourceRadius<0||sourceRadius>16)return Integer.MAX_VALUE;
            long here=key(x,z);
            if(state>=8&&urgent.contains(here))return 0;
            if(state>=4&&closure.contains(here))return state>=8?1:2;
            if(state>=8&&login.contains(here))return 2;
            if(state>=4&&loginClosure.contains(here))return state>=8?3:5;
            if(state>=4){
                for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                    long xx=(long)x+dx,zz=(long)z+dz;
                    if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
                    if(roots.contains((xx<<32)|(zz&0xffffffffL)))return state>=8?(urgent.isEmpty()?0:12):(urgent.isEmpty()?1:13);
                }
                return Integer.MAX_VALUE;
            }
            if(multi!=null&&(state==2||state==0)){
                Integer weight=(state==2?multi.anchors():multi.terrain()).get(here);
                if(weight==null)return Integer.MAX_VALUE; // original oldest/ordinary fallback still owns scheduling
                int max=state==2?multi.maxAnchor():multi.maxTerrain();
                return (state==2?3:20)+(max-weight)*12/max+(int)Math.min(3,distance(here,focus));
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
