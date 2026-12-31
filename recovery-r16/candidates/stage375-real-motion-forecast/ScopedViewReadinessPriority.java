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
    static final long MOTION_TTL=4_000_000_000L;
    record Motion(long center,long changedAt,int dx,int dz){}
    static Motion observe(Motion previous,long center,long now){
        if(previous==null||now<previous.changedAt())return new Motion(center,now,0,0);
        if(previous.center()==center)return now-previous.changedAt()>MOTION_TTL?new Motion(center,previous.changedAt(),0,0):previous;
        long dx=(long)(int)(center>>32)-(int)(previous.center()>>32),dz=(long)(int)center-(int)previous.center();
        if(now-previous.changedAt()>MOTION_TTL||Math.max(Math.abs(dx),Math.abs(dz))>2)return new Motion(center,now,0,0);
        return new Motion(center,now,Long.signum(dx),Long.signum(dz));
    }
    static Set<Long> forwardRoots(Motion motion,LongPredicate unfinished){
        if(motion.dx()==0&&motion.dz()==0)return Set.of();
        var keys=new HashSet<Long>();long x=(int)(motion.center()>>32),z=(int)motion.center();
        for(int ahead=2;ahead<=3;ahead++)for(int side=-1;side<=1;side++){
            long xx=x+ahead*motion.dx()-side*motion.dz(),zz=z+ahead*motion.dz()+side*motion.dx();
            if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
            long k=key((int)xx,(int)zz);if(distance(k,motion.center())>1&&unfinished.test(k))keys.add(k);
        }
        return Set.copyOf(keys);
    }
    static List<Blocker> combinedBlockers(List<Blocker> current,List<Blocker> forward){
        if(forward.isEmpty())return current;
        var result=new LinkedHashMap<Long,Blocker>();
        for(int i=0;i<Math.min(2,current.size());i++){var b=current.get(i);result.put(b.key(),new Blocker(b.key(),b.state(),b.impact()*2));}
        for(var b:forward){if(result.size()>=MULTI_CAP)break;result.merge(b.key(),b,(a,f)->new Blocker(a.key(),a.state(),a.impact()+f.impact()));}
        for(var b:current){if(result.size()>=MULTI_CAP)break;result.putIfAbsent(b.key(),new Blocker(b.key(),b.state(),b.impact()*2));}
        return List.copyOf(result.values());
    }
    private static final class Memory {
        long at;Set<Long> centers=Set.of();Near near;long sourceFocus;Set<Long> sources;boolean sourceKnown;Multi multi;List<Blocker> blockers=List.of();
        final IdentityHashMap<Object,Motion> motion=new IdentityHashMap<>();Set<Long> forward=Set.of(),forwardClosure=Set.of();
        final LinkedHashMap<Long,Set<Long>> known=new LinkedHashMap<>(16,.75f,true);
    }
    private static final Map<Level,Memory> memory=Collections.synchronizedMap(new WeakHashMap<>());
    private static final boolean DEBT_ENABLED=Boolean.getBoolean("pnxterra.light.debt");
    private static final boolean MULTI_ENABLED=Boolean.getBoolean("pnxterra.light.multiDebt");
    private static final boolean FORECAST_ENABLED=Boolean.getBoolean("pnxterra.light.realForecast");
    private static final java.util.concurrent.atomic.AtomicLong FORECAST_HITS=new java.util.concurrent.atomic.AtomicLong();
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
    static Snapshot withExactSources(Snapshot snapshot,Generator generator,Level level){
        if(!DEBT_ENABLED||snapshot.empty()||!(generator instanceof CertifiedSourcePriority access))return snapshot;
        var centers=new TreeSet<Long>();var holders=new IdentityHashMap<Object,Long>();for(var player:level.getPlayers().values())if(player.isConnected()){
            long k=key(player.getChunkX(),player.getChunkZ());centers.add(k);holders.put(player,k);if(holders.size()>=2)break;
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
                if(FORECAST_ENABLED){
                    m.motion.keySet().removeIf(p->!holders.containsKey(p));
                    var actualForward=new HashSet<Long>();
                    for(var row:holders.entrySet()){
                        var updated=observe(m.motion.get(row.getKey()),row.getValue(),now);
                        m.motion.put(row.getKey(),updated);
                        actualForward.addAll(forwardRoots(updated,unfinished));
                    }
                    actualForward.removeAll(m.near.urgent());m.forward=Set.copyOf(actualForward);m.forwardClosure=ring(m.forward,1);
                    if(!m.forward.isEmpty()){long n=FORECAST_HITS.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_REAL_FORECAST n=%d roots=%d closure=%d%n",n,m.forward.size(),m.forwardClosure.size());}
                }
                if(MULTI_ENABLED){
                    var selected=selectBlockers(m.near,m.centers,state);
                    if(FORECAST_ENABLED&&!m.forward.isEmpty()){
                        var future=new Near(m.forward,m.forwardClosure,0,false);
                        selected=combinedBlockers(selected,selectBlockers(future,m.centers,state,4));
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
            return new Snapshot(focus,snapshot.roots(),m.sources,n.urgent(),n.closure(),m.multi,m.forward,m.forwardClosure);
        }
    }
    record Snapshot(long focus,Set<Long> roots,Set<Long> exactSources,Set<Long> urgent,Set<Long> closure,Multi multi,Set<Long> forward,Set<Long> forwardClosure){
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
            if(state>=8&&forward.contains(here))return 2;
            if(state>=4&&forwardClosure.contains(here))return state>=8?3:5;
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
