package org.powernukkitx.level.generator;

import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;

/** Optional non-owning rank only. Uses the original live network hint registry and physical reads. */
final class NearHolePriority {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.nearHoleFocus");
    private static final boolean TRACE=Boolean.getBoolean("pnxterra.nearHoleTrace")||Boolean.getBoolean("pnxterra.nexuz.measure");
    private static final AtomicLong CHOSEN=new AtomicLong();
    private NearHolePriority(){}
    static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
    static long distance(long a,long b){return Math.max(Math.abs((long)(int)(a>>32)-(int)(b>>32)),Math.abs((long)(int)a-(int)b));}
    static Long offset(long k,int dx,int dz){long x=(long)(int)(k>>32)+dx,z=(long)(int)k+dz;return x<Integer.MIN_VALUE||x>Integer.MAX_VALUE||z<Integer.MIN_VALUE||z>Integer.MAX_VALUE?null:key((int)x,(int)z);}
    private static boolean near(long k,Set<Long> centers){for(long c:centers)if(distance(k,c)<=1)return true;return false;}
    record Hole(long root,int state,Long sourceFocus,int sourceState){}
    record Selection(ScopedViewReadinessPriority.Snapshot snapshot,int roots,boolean exactNeighbor){}
    /** Pure deterministic ordering. Never adds a new root, nor changes the original registry or work. */
    static Selection select(ScopedViewReadinessPriority.Snapshot baseline,Set<Long> centers,List<Hole> holes){
        if(baseline.empty()||centers.isEmpty()||centers.size()>2)return new Selection(baseline,0,false);
        var roots=new HashSet<Long>();Hole pick=null;long bestDist=Long.MAX_VALUE;int bestProgress=-1;
        for(Hole h:holes){
            if(!baseline.roots().contains(h.root())||!near(h.root(),centers)||h.state()<0||h.state()>10)continue;
            roots.add(h.root());
            if(h.sourceFocus()==null||h.sourceState()<0||h.sourceState()>=8||distance(h.root(),h.sourceFocus())>1)continue;
            long d=Long.MAX_VALUE;for(long c:centers)d=Math.min(d,distance(h.root(),c));
            int progress=h.sourceState();
            if(pick==null||d<bestDist||d==bestDist&&(progress>bestProgress||progress==bestProgress&&tie(h,pick,baseline.focus()))){pick=h;bestDist=d;bestProgress=progress;}
        }
        if(roots.isEmpty())return new Selection(baseline,0,false);
        // If the root is already lighting/publishing, don't alter the old source focus.
        long focus=pick==null?baseline.focus():pick.sourceFocus();
        return new Selection(new ScopedViewReadinessPriority.Snapshot(focus,Set.copyOf(roots)),roots.size(),pick!=null&&pick.root()!=focus);
    }
    private static boolean tie(Hole a,Hole b,long old){
        boolean ao=a.sourceFocus().longValue()==old,bo=b.sourceFocus().longValue()==old;
        if(ao!=bo)return ao;
        int c=Long.compare(a.root(),b.root());return c<0||c==0&&Long.compare(a.sourceFocus(),b.sourceFocus())<0;
    }
    static ScopedViewReadinessPriority.Snapshot focus(ScopedViewReadinessPriority.Snapshot baseline,Level level){
        if(!ENABLED||baseline.empty()||level.isClosing())return baseline;
        // Scope matches this two-player build. No lock on another player's chunk manager.
        var centers=new HashSet<Long>();int connected=0;
        for(var p:level.getPlayers().values())if(p.isConnected()){
            if(++connected>2)return baseline;
            centers.add(key(p.getChunkX(),p.getChunkZ()));
        }
        if(centers.isEmpty())return baseline;
        var holes=new ArrayList<Hole>(18);var sampled=new HashSet<Long>();
        for(long center:centers)for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
            Long k=offset(center,dx,dz);
            // No synthetic request, no extra registry entry. Already-noted pending send only.
            if(k==null||!baseline.roots().contains(k)||!sampled.add(k)||!level.isChunkViewRetained(k))continue;
            int x=(int)(k>>32),z=(int)(long)k;
            var physical=level.getPhysicalChunkIfLoaded(x,z);
            if(!(physical instanceof Chunk c)||c.isDiscarded())continue;
            if(c.isGenerationComplete()&&c.isLightingReady()&&c.isAvailable()&&!c.isGenerationPublicationPending())continue;
            int state=c.getGenerationState().getNativeId();
            Long source=state<8?k:null;int sourceState=state<8?state:-1;
            // Native state8 literally depends on every physical 3x3 neighbor reaching >=8.
            if(state==8)for(int bx=-1;bx<=1;bx++)for(int bz=-1;bz<=1;bz++){
                Long b=offset(k,bx,bz);if(b==null||b.equals(k))continue;
                var ptr=level.getPhysicalChunkIfLoaded((int)(b>>32),(int)(long)b);
                if(!(ptr instanceof Chunk blocker)||blocker.isDiscarded())continue;
                int st=blocker.getGenerationState().getNativeId();
                if(st>=0&&st<8&&(source==null||st>sourceState||st==sourceState&&Long.compare(b,source)<0)){
                    source=b;sourceState=st;
                }
            }
            holes.add(new Hole(k,state,source,sourceState));
        }
        Selection selection=select(baseline,centers,holes);
        if(TRACE&&selection.roots()>0){long n=CHOSEN.incrementAndGet();if(n<=4||(n&4095)==0)System.out.println("P121_STAGE675_NEAR_HOLE n="+n+" roots="+selection.roots()+" exactNeighbor="+selection.exactNeighbor()+" originalRoots="+baseline.roots().size());}
        return selection.snapshot();
    }
}
