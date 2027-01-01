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
    record Critical(long target,long source,long sampledAt){
        Critical(long target,long source){this(target,source,System.nanoTime());}
    }
    record ClosingHint(long target,long source,int nativeState,int remaining,long sampledAt){}
    record ClosingGroup(Map<Long,ClosingHint> hints,int remaining,int impact,long target){}
    record LightHint(long target,int votes,Set<Long> sources,long sampledAt,int nativeState,int remaining){}
    record BlockerRanking(List<Blocker> legacy,List<Blocker> exact,Map<Long,Integer> votes){}
    static final boolean EXACT_LIGHT_ENABLED=Boolean.getBoolean("pnxterra.fixture.exactLightClosure");
    private static final java.util.concurrent.atomic.AtomicLong LIGHT_SAMPLES=new java.util.concurrent.atomic.AtomicLong();
    static final int CLOSING_CAP=8;
    static final boolean CLOSING_ENABLED=Boolean.getBoolean("pnxterra.fixture.closingBarrierCohort");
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
        Map<Long,Critical> critical=Map.of(); Map<Long,ClosingHint> closing=Map.of(); Map<Long,LightHint> lightHints=Map.of();
        final LinkedHashMap<Long,Set<Long>> known=new LinkedHashMap<>(16,.75f,true);
    }
    private static final Map<Level,Memory> memory=Collections.synchronizedMap(new WeakHashMap<>());
    static final boolean CRITICAL_ENABLED=Boolean.getBoolean("pnxterra.fixture.criticalTerrainLast");
    private static final boolean DEBT_ENABLED=Boolean.getBoolean("pnxterra.light.debt");
    private static final boolean MULTI_ENABLED=Boolean.getBoolean("pnxterra.light.multiDebt");
    private static final boolean JOIN_ENABLED=Boolean.getBoolean("pnxterra.light.initialCohort");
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
    /** A blocker is only a real current missing native neighbour (including the
     * target itself) of an actual retained near send. Score shared blockers by
     * how many missing chunks depend on them. Reserve one focus per real
     * player when available; no synthetic demand or completion flag. */
    static List<Blocker> selectBlockers(Near near,Set<Long> centers,java.util.function.LongToIntFunction state){
        return selectBlockers(near,centers,state,2);
    }
    static List<Blocker> selectBlockers(Near near,Set<Long> centers,java.util.function.LongToIntFunction state,int range){
        return rankBlockers(near,centers,state,range).legacy();
    }
    /** One common bounded sample, two orderings. Exact votes are only actual
     * native state-8 tasks blocked by a loaded state-5 neighbour. The original
     * broad rank remains the fallback; no work is admitted by this hint. */
    static BlockerRanking rankBlockers(Near near,Set<Long> centers,java.util.function.LongToIntFunction state,int range){
        if(near.urgent().isEmpty()||centers.isEmpty())return new BlockerRanking(List.of(),List.of(),Map.of());
        var counts=new HashMap<Long,Integer>(); var exactVotes=new HashMap<Long,Integer>();
        for(long urgent:near.urgent()){
            boolean light=state.applyAsInt(urgent)==8;
            for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                long xx=(long)(int)(urgent>>32)+dx,zz=(long)(int)urgent+dz;
                if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
                long dep=key((int)xx,(int)zz);int st=state.applyAsInt(dep);
                if(st>=0&&st<8)counts.merge(dep,1,Integer::sum);
                if(light&&dep!=urgent&&st==5)exactVotes.merge(dep,1,Integer::sum);
            }
        }
        var ordered=new ArrayList<Blocker>();
        for(var row:counts.entrySet())ordered.add(new Blocker(row.getKey(),state.applyAsInt(row.getKey()),row.getValue()));
        ordered.removeIf(b->b.state()<0||b.state()>=8);
        var broad=Comparator.comparingInt(Blocker::impact).reversed()
            .thenComparingLong(b->nearest(b.key(),centers)).thenComparing(Comparator.comparingInt(Blocker::state).reversed()).thenComparingLong(Blocker::key);
        ordered.sort(broad);
        var legacy=chooseRanked(ordered,centers,range);
        // Keep only actual re-sampled state 5; a state transition may race this
        // advisory sample and never modifies the original native CAS checks.
        var stillStateFive=new HashSet<Long>();for(var v:ordered)if(v.state()==5)stillStateFive.add(v.key());
        exactVotes.keySet().retainAll(stillStateFive);
        ordered.sort(Comparator.comparingInt((Blocker v)->exactVotes.getOrDefault(v.key(),0)).reversed().thenComparing(broad));
        return new BlockerRanking(legacy,chooseRanked(ordered,centers,range),Map.copyOf(exactVotes));
    }
    private static List<Blocker> chooseRanked(List<Blocker> ordered,Set<Long> centers,int range){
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
    /** Existing loaded, state-2 anchor only. Exactly one state-0 neighbour and all
     * other native terrain states >=2. In-flight/unloaded/overflow never count as a ready hint. */
    static Long lastTerrain(long source,java.util.function.LongToIntFunction state) {
        if(state.applyAsInt(source)!=2)return null;
        Long sole=null;
        for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
            long x=(long)(int)(source>>32)+dx,z=(long)(int)source+dz;
            if(x<Integer.MIN_VALUE||x>Integer.MAX_VALUE||z<Integer.MIN_VALUE||z>Integer.MAX_VALUE)return null;
            long k=key((int)x,(int)z);
            int st=state.applyAsInt(k);
            if(st==0){if(sole!=null)return null;sole=k;}
            else if(st<2)return null;
        }
        // Native state is sampled, not locked. The scheduler retains its own live CAS guard.
        return state.applyAsInt(source)==2?sole:null;
    }
    /** Bounded advice from actual accepted unresolved anchors. No request creation,
     * no native or scheduler lock acquisition here. State/identity still checked by refill. */
    static ClosingGroup closingGroup(Blocker blocker,Set<Long> remaining,Set<Long> certified,Multi multi,
            java.util.function.LongToIntFunction state,LongPredicate demanded,long sampledAt){
        if(blocker.state()!=5||state.applyAsInt(blocker.key())!=5||remaining==null
            ||remaining.size()<2||remaining.size()>CLOSING_CAP||certified==null||multi==null)return null;
        if(!certified.containsAll(remaining)||!multi.anchors().keySet().containsAll(remaining))return null;
        var hints=new LinkedHashMap<Long,ClosingHint>();
        for(long source:new TreeSet<>(remaining)){
            int st=state.applyAsInt(source);
            // Active sessions count toward actual unresolved cost but cannot be promoted.
            if(st!=0&&st!=2)continue;
            if(!demanded.test(source))continue;
            var terrain=new ArrayList<Long>();boolean loaded=true,ready=true;
            for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                long xx=(long)(int)(source>>32)+dx,zz=(long)(int)source+dz;
                if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE){loaded=false;continue;}
                long k=key((int)xx,(int)zz);int ns=state.applyAsInt(k);
                if(ns<0)loaded=false;
                if(ns<2)ready=false;
                if(ns==0&&multi.terrain().containsKey(k))terrain.add(k);
            }
            if(!loaded||state.applyAsInt(source)!=st)continue;
            if(st==2&&ready)hints.putIfAbsent(source,new ClosingHint(blocker.key(),source,2,remaining.size(),sampledAt));
            for(long k:terrain)if(state.applyAsInt(k)==0)
                hints.putIfAbsent(k,new ClosingHint(blocker.key(),source,0,remaining.size(),sampledAt));
        }
        if(hints.isEmpty()||hints.size()>9*CLOSING_CAP||state.applyAsInt(blocker.key())!=5)return null;
        return new ClosingGroup(Map.copyOf(hints),remaining.size(),blocker.impact(),blocker.key());
    }
    /** Existing exact native state8 -> state5 edge, then actual accepted unresolved
     * anchor set (1..8) from the adapter. Promote only native ready state2 anchor
     * or its exactly-one remaining state0 terrain dependency. State1/3/5 work is
     * already active and never re-admitted. Native readiness remains authoritative. */
    static void addExactClosure(Map<Long,LightHint> out,Blocker blocker,int votes,Set<Long> remaining,
            Set<Long> certified,Multi multi,java.util.function.LongToIntFunction state,LongPredicate demanded,long at){
        if(votes<=0||blocker.state()!=5||state.applyAsInt(blocker.key())!=5||
                remaining==null||remaining.isEmpty()||remaining.size()>CLOSING_CAP||certified==null||
                multi==null||!certified.containsAll(remaining)||!multi.anchors().keySet().containsAll(remaining))return;
        for(long source:remaining){
            if(state.applyAsInt(source)!=2||!demanded.test(source))continue;
            Long last=lastTerrain(source,state);
            long work=source;int nativeState=2;
            if(last!=null){
                if(!multi.terrain().containsKey(last)||state.applyAsInt(last)!=0)continue;
                work=last;nativeState=0;
            }else{
                boolean ready=true;
                for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                    long xx=(long)(int)(source>>32)+dx,zz=(long)(int)source+dz;
                    if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE||
                      state.applyAsInt(key((int)xx,(int)zz))<2)ready=false;
                }
                if(!ready)continue;
            }
            if(state.applyAsInt(source)!=2||state.applyAsInt(blocker.key())!=5)continue;
            if(out.size()>=32&&!out.containsKey(work))continue;
            LightHint hint=new LightHint(blocker.key(),votes,Set.of(source),at,nativeState,remaining.size());
            out.merge(work,hint,(a,b)->{
                int n=Integer.compare(a.remaining(),b.remaining());
                if(n==0)n=Integer.compare(b.votes(),a.votes());
                if(n==0)n=Long.compare(a.target(),b.target());
                return n<=0?a:b;
            });
        }
    }
    static ClosingGroup closer(ClosingGroup a,ClosingGroup b){
        if(a==null)return b;if(b==null)return a;
        int n=Integer.compare(a.remaining(),b.remaining());
        if(n==0)n=Integer.compare(a.hints().size(),b.hints().size());
        if(n==0)n=Integer.compare(b.impact(),a.impact());
        if(n==0)n=Long.compare(a.target(),b.target());
        return n<=0?a:b;
    }
    static Set<Long> exact(Memory m,CertifiedSourcePriority access,Level level,long key){
        if(m.known.containsKey(key))return m.known.get(key);
        var src=access.certifiedSourcePriority(level,(int)(key>>32),(int)key);
        var checked=src==null||src.isEmpty()||src.size()>289||!src.contains(key)?null:Set.copyOf(src);
        if(checked!=null){m.known.put(key,checked);while(m.known.size()>32)m.known.remove(m.known.firstEntry().getKey());}return checked;
    }
    static Snapshot withExactSources(Snapshot snapshot,Generator generator,Level level){
        if(!DEBT_ENABLED||snapshot.empty()||!(generator instanceof CertifiedSourcePriority access))return snapshot;
        var centers=new TreeSet<Long>();var joining=new ArrayList<JoinBudget>();int holders=0;boolean anyUnspawned=false;
        for(var player:level.getPlayers().values())if(player.isConnected()){
            long k=key(player.getChunkX(),player.getChunkZ());centers.add(k);if(!player.spawned)anyUnspawned=true;
            if(JOIN_ENABLED&&!player.spawned){
                int threshold=player.getServer().getSettings().chunkSettings().spawnThreshold();
                int remaining=(int)Math.max(0L,(long)threshold-player.getPlayerChunkManager().getLevelChunksSentSinceStart());
                joining.add(new JoinBudget(k,Math.max(1,Math.min(8,player.getViewDistance())),remaining));
            }
            if(++holders>=2)break;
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
                if(JOIN_ENABLED){
                    var actual=new HashSet<Long>();for(var join:joining)actual.addAll(loginRoots(join,snapshot.roots(),unfinished));
                    actual.removeAll(m.near.urgent());m.login=Set.copyOf(actual);m.loginClosure=ring(m.login,1);
                    if(!m.login.isEmpty()){long n=JOIN_HITS.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_INITIAL_COHORT n=%d roots=%d closure=%d%n",n,m.login.size(),m.loginClosure.size());}
                }
                if(MULTI_ENABLED){
                    var ranked=rankBlockers(m.near,m.centers,state,2);
                    // Initial join keeps its exact existing broad ranking in both arms.
                    boolean motionSelection=holders>0&&!anyUnspawned;
                    var selected=ranked.legacy();
                    m.lightHints=Map.of();
                    if(JOIN_ENABLED&&!m.login.isEmpty()){
                        var initial=new Near(m.login,m.loginClosure,0,false);
                        selected=combinedJoinBlockers(selected,selectBlockers(initial,m.centers,state,8));
                    }
                    if(!selected.equals(m.blockers)||(m.multi==null&&!selected.isEmpty())){
                        m.blockers=selected;m.multi=weighted(selected,k->exact(m,access,level,k));
                        if(m.multi!=null){long n=MULTI_HITS.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_MULTI_DEBT n=%d blockers=%d anchors=%d terrain=%d maxImpact=%d%n",n,m.multi.blockers(),m.multi.anchors().size(),m.multi.terrain().size(),m.multi.maxAnchor());}
                    }
                    // Actual accepted barrier debt, not merely a voted coordinate.
                    // Both arms sample the same legacy selected targets and use the exact
                    // same native/adapter calls. No extra source requests or lock wait.
                    var exactCandidates=new HashMap<Long,LightHint>();
                    int accepted=0;
                    // Bound to the current four actual blockers, once per existing 100ms sample.
                    // Adapter returns the *actual* sole incomplete accepted source from its live
                    // barrier, not a geometric guess. Native isChunkGenerating runs after tryLock
                    // has been released. Only pre-existing certified terrain hints may be promoted.
                    var critical=new HashMap<Long,Critical>();
                    if(m.multi!=null)for(var b:selected){
                        if(b.state()!=5||state.applyAsInt(b.key())!=5)continue;
                        Long source=access.soleAcceptedMissingSource(level,(int)(b.key()>>32),(int)b.key());
                        Set<Long> certified=source==null?null:exact(m,access,level,b.key());
                        if(certified==null||!certified.contains(source)||!m.multi.anchors().containsKey(source)
                                ||!level.isChunkGenerating((int)(source>>32),(int)(long)source))continue;
                        if(motionSelection&&ranked.votes().getOrDefault(b.key(),0)>0){
                            addExactClosure(exactCandidates,b,ranked.votes().get(b.key()),Set.of(source),
                                    certified,m.multi,state,k->level.isChunkGenerating((int)(k>>32),(int)k),now);
                            accepted++;
                        }
                        Long terrain=lastTerrain(source,state);
                        if(terrain!=null&&m.multi.terrain().containsKey(terrain))
                            critical.putIfAbsent(terrain,new Critical(b.key(),source));
                    }
                    m.critical=Map.copyOf(critical);
                    // Both arms sample the same four bounded live blockers. Only the score flag differs.
                    // Adapter returns a small immutable snapshot after releasing its tryLock.
                    ClosingGroup best=null;
                    if(m.multi!=null&&!m.near.urgent().isEmpty())for(var b:selected){
                        if(!m.near.closure().contains(b.key())||b.state()!=5||state.applyAsInt(b.key())!=5)continue;
                        long sampledAt=System.nanoTime();
                        Set<Long> remaining=access.closingAcceptedMissingSources(level,(int)(b.key()>>32),(int)b.key());
                        int votes=ranked.votes().getOrDefault(b.key(),0);
                        if(remaining==null)continue;
                        Set<Long> certified=exact(m,access,level,b.key());
                        if(motionSelection&&votes>0){
                            addExactClosure(exactCandidates,b,votes,remaining,certified,m.multi,state,
                                    k->level.isChunkGenerating((int)(k>>32),(int)k),sampledAt);
                            accepted++;
                        }
                        best=closer(best,closingGroup(b,remaining,certified,m.multi,state,
                                k->level.isChunkGenerating((int)(k>>32),(int)k),sampledAt));
                    }
                    m.closing=best==null?Map.of():best.hints();
                    m.lightHints=Map.copyOf(exactCandidates);
                    if(motionSelection&&!ranked.votes().isEmpty()){
                        long seq=LIGHT_SAMPLES.incrementAndGet();
                        if(seq<=16||(seq&255L)==0||(!exactCandidates.isEmpty()&&seq<=512)){
                            byte[] row=("P121_EXACT_LIGHT_RANK n="+seq+" enabled="+EXACT_LIGHT_ENABLED+" voted="+ranked.votes().size()+" accepted="+accepted+" hints="+exactCandidates.size()+"\n").getBytes(java.nio.charset.StandardCharsets.UTF_8);System.out.write(row,0,row.length);
                        }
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
            return new Snapshot(focus,snapshot.roots(),m.sources,n.urgent(),n.closure(),m.multi,m.login,m.loginClosure,m.critical,m.closing,m.lightHints);
        }
    }
    record Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> urgent,Set<Long> closure,Multi multi,Set<Long> login,Set<Long> loginClosure,Map<Long,Critical> critical,Map<Long,ClosingHint> closing,Map<Long,LightHint> lightHints){
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> urgent,Set<Long> closure,Multi multi,Set<Long> login,Set<Long> loginClosure,Map<Long,Critical> critical,Map<Long,ClosingHint> closing){this(focus,roots,exactSources,urgent,closure,multi,login,loginClosure,critical,closing,Map.of());}
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> urgent,Set<Long> closure,Multi multi,Set<Long> login,Set<Long> loginClosure,Map<Long,Critical> critical){this(focus,roots,exactSources,urgent,closure,multi,login,loginClosure,critical,Map.of());}
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> urgent,Set<Long> closure,Multi multi,Set<Long> login,Set<Long> loginClosure){this(focus,roots,exactSources,urgent,closure,multi,login,loginClosure,Map.of());}
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> urgent,Set<Long> closure,Multi multi){this(focus,roots,exactSources,urgent,closure,multi,Set.of(),Set.of());}
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> urgent,Set<Long> closure){this(focus,roots,exactSources,urgent,closure,null);}
        Snapshot(long focus,Set<Long> roots){this(focus,roots,null,Set.of(),Set.of());}
        Snapshot(long focus,Set<Long> roots,Set<Long> exactSources){this(focus,roots,exactSources,Set.of(),Set.of());}
        boolean empty(){return roots.isEmpty();}
        int score(int state,int x,int z,int sourceRadius){
            return adjustExactScore(baseScore(state,x,z,sourceRadius),state,x,z);
        }
        int adjustExactScore(int base,int state,int x,int z){
            LightHint hint=lightHints.get(key(x,z));
            return EXACT_LIGHT_ENABLED&&hint!=null&&hint.nativeState()==state&&base<Integer.MAX_VALUE
                    &&System.nanoTime()-hint.sampledAt()<=250_000_000L?Math.min(base,state==2?3:4):base;
        }
        int baseScore(int state,int x,int z,int sourceRadius){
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
                if(state==0&&CRITICAL_ENABLED&&critical.containsKey(here))return 3;
                int original=(state==2?3:20)+(max-weight)*12/max+(int)Math.min(3,distance(here,focus));
                if(CLOSING_ENABLED&&!closing.isEmpty()){
                    ClosingHint hint=closing.get(here);
                    if(hint!=null&&hint.nativeState()==state)return state==2?3:4;
                    // Defer other broad certified jobs behind a directly observed near closure,
                    // but do not modify their original eligibility or the oldest-work lane.
                    return original+12;
                }
                return original;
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
