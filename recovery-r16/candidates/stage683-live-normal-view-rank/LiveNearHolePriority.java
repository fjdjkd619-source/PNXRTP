package org.powernukkitx.level.generator;

import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;

/** Only an ephemeral ordering snapshot of already-retained normal network view owners.
 * No acquisition, request, demand, ceiling change, readiness or journal operation. */
final class LiveNearHolePriority {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.liveNearHoleFocus");
    private static final boolean TRACE=Boolean.getBoolean("pnxterra.liveNearHoleTrace");
    private static final AtomicLong NEXT_FOCUS=new AtomicLong(), LAUNCHES=new AtomicLong(), STRONG=new AtomicLong(), CAP_STRONG=new AtomicLong();
    private static final ThreadLocal<Selection> WITNESS=new ThreadLocal<>();
    private LiveNearHolePriority(){}
    static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
    static long distance(long a,long b){return Math.max(Math.abs((long)(int)(a>>32)-(int)(b>>32)),Math.abs((long)(int)a-(int)b));}
    static Long offset(long k,int dx,int dz){long x=(long)(int)(k>>32)+dx,z=(long)(int)k+dz;return x<Integer.MIN_VALUE||x>Integer.MAX_VALUE||z<Integer.MIN_VALUE||z>Integer.MAX_VALUE?null:key((int)x,(int)z);}
    static long nearest(long k,Set<Long> centers){long d=Long.MAX_VALUE;for(long c:centers)d=Math.min(d,distance(k,c));return d;}
    record Hole(long root,int state,Long sourceFocus,int sourceState){}
    record Selection(ScopedViewReadinessPriority.Snapshot baseline,ScopedViewReadinessPriority.Snapshot snapshot,
                     Set<Long> added,int ring,int sourceState,boolean exactLightNeighbor,int[] states){}
    /** The caller supplies only physical current, full normal-view, unfinished owners.
     * Pure ranking: choose current near holes; anticipate one existing ring only
     * when every current 3x3 normal-view owner is physically send-ready. */
    static Selection select(ScopedViewReadinessPriority.Snapshot baseline,Set<Long> centers,List<Hole> holes,boolean allNearReady){
        if(centers.isEmpty()||centers.size()>2)return null;
        int ring=1;
        if(holes.stream().noneMatch(h->h.state()>=0&&h.state()<=10&&nearest(h.root(),centers)<=1)){
            if(!allNearReady)return null;ring=2;
        }
        var roots=new HashSet<Long>();var added=new HashSet<Long>();var states=new int[11];
        Hole pick=null;long bestDist=Long.MAX_VALUE;int bestProgress=-1;
        for(Hole h:holes){
            long d=nearest(h.root(),centers);
            if(h.state()<0||h.state()>10||(ring==1?d>1:d!=2)||!roots.add(h.root()))continue;
            states[h.state()]++;
            if(!baseline.roots().contains(h.root()))added.add(h.root());
            if(h.sourceFocus()==null||h.sourceState()<0||h.sourceState()>=8||distance(h.root(),h.sourceFocus())>1)continue;
            int progress=h.sourceState();
            if(pick==null||d<bestDist||d==bestDist&&(progress>bestProgress||progress==bestProgress&&tie(h,pick,baseline.focus()))){
                pick=h;bestDist=d;bestProgress=progress;
            }
        }
        if(roots.isEmpty())return null;
        // A root waiting in lighting or owner completion has no known terrain source blocker.
        // Keep its closest actual owner as bounded focus rather than resurrect a stale far hint.
        long focus=pick==null?roots.stream().min(Comparator.<Long>comparingLong(k->nearest(k,centers)).thenComparingLong(Long::longValue)).orElseThrow():pick.sourceFocus();
        return new Selection(baseline,new ScopedViewReadinessPriority.Snapshot(focus,Set.copyOf(roots)),
                Set.copyOf(added),ring,pick==null?-1:pick.sourceState(),pick!=null&&pick.state()==8&&pick.root()!=pick.sourceFocus(),states);
    }
    private static boolean tie(Hole a,Hole b,long old){
        boolean ao=a.sourceFocus().longValue()==old,bo=b.sourceFocus().longValue()==old;
        if(ao!=bo)return ao;
        int c=Long.compare(a.root(),b.root());return c<0||c==0&&Long.compare(a.sourceFocus(),b.sourceFocus())<0;
    }
    static void clear(){if(TRACE)WITNESS.remove();}
    private static boolean ready(Chunk c){return c.isStorageResolved()&&c.isInitiated()&&c.isGenerationComplete()&&c.isLightingReady()&&c.isAvailable()&&!c.isGenerationPublicationPending();}
    private static Chunk physical(Level level,long k){
        var c=level.getPhysicalChunkIfLoaded((int)(k>>32),(int)k);
        if(c instanceof Chunk ch&&!ch.isDiscarded())return ch;
        return null;
    }
    static ScopedViewReadinessPriority.Snapshot focus(ScopedViewReadinessPriority.Snapshot baseline,Level level){
        clear();
        if(!ENABLED||level.isClosing())return NearHolePriority.focus(baseline,level);
        var centers=new HashSet<Long>();int connected=0;
        for(var p:level.getPlayers().values())if(p.isConnected()){
            if(++connected>2)return NearHolePriority.focus(baseline,level);
            centers.add(key(p.getChunkX(),p.getChunkZ()));
        }
        if(centers.isEmpty())return NearHolePriority.focus(baseline,level);
        int missingReference=0,missingPhysical=0,publication=0,validNormal=0;boolean allNearReady=true;
        var holes=new ArrayList<Hole>(50);var sampled=new HashSet<Long>();
        // Phase 1: sample only current 3x3. Phase 2 samples radius2 border only
        // after every current full normal-view owner was observed send-ready.
        for(int ring=1;ring<=2;ring++){
            if(ring==2&&!allNearReady)break;
            for(long center:centers)for(int dx=-ring;dx<=ring;dx++)for(int dz=-ring;dz<=ring;dz++){
                if(ring==2&&Math.max(Math.abs(dx),Math.abs(dz))!=2)continue;
                Long k=offset(center,dx,dz);
                if(k==null){if(ring==1)allNearReady=false;continue;}
                if(!sampled.add(k))continue;
                // COMPLETE ceiling (11) in the exact native Level means an actual normal
                // network view reference, not projection-only (8) or anchor-only (4).
                if(level.getChunkViewProgressCeiling(k)!=ChunkGenerationState.COMPLETE.getNativeId()){
                    missingReference++;if(ring==1)allNearReady=false;continue;
                }
                Chunk c=physical(level,k);
                if(c==null||c.hasPersistentGenerationPublicationHold()){
                    missingPhysical++;if(ring==1)allNearReady=false;continue;
                }
                // Owner identity and normal-reference readback; snapshots are rank-only
                // and native refill independently resolves/revalidates every candidate.
                if(physical(level,k)!=c||level.getChunkViewProgressCeiling(k)!=ChunkGenerationState.COMPLETE.getNativeId()){
                    missingPhysical++;if(ring==1)allNearReady=false;continue;
                }
                validNormal++;
                if(ready(c))continue;
                if(ring==1)allNearReady=false;
                int state=c.getGenerationState().getNativeId();
                // Native state11 can await publication but has no worker stage to rank.
                if(state==11){publication++;continue;}
                if(state<0||state>10)continue;
                Long source=state<8?k:null;int sourceState=state<8?state:-1;
                // Native state8 is gated by ALL physically current 3x3 neighbors >=8.
                // Identify a real loaded blocker; no speculative source acquisition or state write.
                if(state==8)for(int bx=-1;bx<=1;bx++)for(int bz=-1;bz<=1;bz++){
                    Long b=offset(k,bx,bz);if(b==null||b.equals(k))continue;
                    Chunk blocker=physical(level,b);if(blocker==null||blocker.hasPersistentGenerationPublicationHold())continue;
                    int st=blocker.getGenerationState().getNativeId();
                    if(st>=0&&st<8&&physical(level,b)==blocker&&(source==null||st>sourceState||st==sourceState&&Long.compare(b,source)<0)){
                        source=b;sourceState=st;
                    }
                }
                if(physical(level,k)==c&&!c.isDiscarded()&&level.getChunkViewProgressCeiling(k)==ChunkGenerationState.COMPLETE.getNativeId())
                    holes.add(new Hole(k,state,source,sourceState));
            }
        }
        Selection selection=select(baseline,centers,holes,allNearReady);
        if(selection==null){if(TRACE)focusTrace(null,baseline,validNormal,missingReference,missingPhysical,publication);return NearHolePriority.focus(baseline,level);}
        if(TRACE){WITNESS.set(selection);focusTrace(selection,baseline,validNormal,missingReference,missingPhysical,publication);}
        return selection.snapshot();
    }
    private static void focusTrace(Selection s,ScopedViewReadinessPriority.Snapshot baseline,int valid,int missingReference,int missingPhysical,int publication){
        // Bounded diagnostics: at most one row / second across all levels.
        long now=System.nanoTime(),next=NEXT_FOCUS.get();if(next!=0&&now-next<0||!NEXT_FOCUS.compareAndSet(next,now+1_000_000_000L))return;
        System.out.println("P121_STAGE683_FOCUS ring="+(s==null?0:s.ring())+" roots="+(s==null?0:s.snapshot().roots().size())+
                " outsideHint="+(s==null?0:s.added().size())+" baseline="+baseline.roots().size()+" validNormal="+valid+
                " noNormalRef="+missingReference+" noPhysicalOrHeld="+missingPhysical+" publication11="+publication+
                " sourceState="+(s==null?-1:s.sourceState())+" exactLightNeighbor="+(s!=null&&s.exactLightNeighbor())+" states="+(s==null?"none":Arrays.toString(s.states()).replace(" ","")));
    }
    /** For stable state>=4 native scoring permits exactly a 1-ring around a
     * root. Strong witness only if native FULL baseline snapshot cannot rank
     * the launched task and the new normal-view root absent from it can.
     * Stage675's old root subset cannot produce this rank either. */
    static boolean stronger(Selection s,int state,int x,int z){
        if(s==null||state<4||state>10||s.added().isEmpty())return false;
        int old=s.baseline().score(state,x,z,0),now=s.snapshot().score(state,x,z,0);
        return old==Integer.MAX_VALUE&&now<Integer.MAX_VALUE&&nearest(key(x,z),s.added())<=1;
    }
    static void dispatched(boolean launched,int state,int x,int z){
        if(!TRACE||!launched)return;
        Selection s=WITNESS.get();if(s==null)return;
        long n=LAUNCHES.incrementAndGet();
        if(!stronger(s,state,x,z))return;
        long strong=STRONG.incrementAndGet();
        boolean atCap=s.baseline().roots().size()==128;long full=atCap?CAP_STRONG.incrementAndGet():CAP_STRONG.get();
        if(strong<=8||(strong&127)==0||atCap&&full==1)
            System.out.println("P121_STAGE683_LAUNCH n="+n+" strong="+strong+" nativeLaunch=true ring="+s.ring()+
                    " state="+state+" outsideHint="+s.added().size()+" oldHintCount="+s.baseline().roots().size()+" atCap="+atCap+" capStrong="+full+" oldRank=MAX newRank="+s.snapshot().score(state,x,z,0));
    }
}
