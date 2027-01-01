package org.powernukkitx.level.generator;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

/** Bounded, read-only eligibility for one existing normal-view NEEDS_LIGHTING request.
 * No acquisition, request creation, extra worker, dependency mutation or publication. */
final class ReadyNearLightingReserve {
    static final long MIN_AGE_NS=250_000_000L;
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.readyNearLightingReserve");
    private static final boolean TRACE=Boolean.getBoolean("pnxterra.readyNearLightingTrace");
    private static final AtomicLong NEXT_GATE=new AtomicLong(),NEXT_ID=new AtomicLong();
    private static final ConcurrentHashMap<Object,Submission> SUBMISSIONS=new ConcurrentHashMap<>();
    private ReadyNearLightingReserve(){}
    record Selection(long hash,Chunk chunk,long ageMillis,int distance,int deferrals){}
    private record Submission(long id,Chunk chunk,long submittedNs){}
    /** The original middle interval only; the native age slot at 7 mod 8 remains unavailable. */
    static boolean canReserve(int active,int low,int high,long opportunities){
        return active>=low&&active<high&&low>0&&high>low&&(opportunities&7L)!=7L;
    }
    static boolean oldEnough(long ageNs){return ageNs>=MIN_AGE_NS;}
    static boolean eligibleAge(long ageMillis){return ageMillis>=MIN_AGE_NS/1_000_000L;}
    static boolean better(long age,int distance,long hash,long oldAge,int oldDistance,long oldHash){
        return distance<oldDistance||distance==oldDistance&&(age>oldAge||age==oldAge&&Long.compare(hash,oldHash)<0);
    }
    static boolean sampleGate(){
        if(!TRACE)return false;
        long now=System.nanoTime(),next=NEXT_GATE.get();
        return (next==0||now-next>=0)&&NEXT_GATE.compareAndSet(next,now+1_000_000_000L);
    }
    private static Set<Long> centers(Level level){
        if(level.isClosing())return Set.of();
        var out=new HashSet<Long>();int n=0;
        for(var p:level.getPlayers().values())if(p.isConnected()){
            if(++n>2)return Set.of();
            out.add(Level.chunkHash(p.getChunkX(),p.getChunkZ()));
        }
        return out;
    }
    private static long distance(long key,long center){
        return Math.max(Math.abs((long)Level.getHashX(key)-Level.getHashX(center)),
                        Math.abs((long)Level.getHashZ(key)-Level.getHashZ(center)));
    }
    private static int distance(long key,Set<Long> centers){
        long best=Long.MAX_VALUE;for(long c:centers)best=Math.min(best,distance(key,c));
        return best<=Integer.MAX_VALUE?(int)best:Integer.MAX_VALUE;
    }
    private static Long offset(long key,int dx,int dz){
        long x=(long)Level.getHashX(key)+dx,z=(long)Level.getHashZ(key)+dz;
        return x<Integer.MIN_VALUE||x>Integer.MAX_VALUE||z<Integer.MIN_VALUE||z>Integer.MAX_VALUE?null:Level.chunkHash((int)x,(int)z);
    }
    private static Chunk physical(Level level,long hash){
        var c=level.getPhysicalChunkIfLoaded(Level.getHashX(hash),Level.getHashZ(hash));
        return c instanceof Chunk ch&&!ch.isDiscarded()&&!ch.hasPersistentGenerationPublicationHold()?ch:null;
    }
    /** Explicit normal view and identical physical 3x3, checked again by original manager dependenciesSatisfied. */
    private static boolean ready(Level level,long hash,Chunk chunk){
        if(chunk==null||level.isClosing()||physical(level,hash)!=chunk
                ||!level.isChunkViewRetained(hash)||level.getChunkViewProgressCeiling(hash)!=ChunkGenerationState.COMPLETE.getNativeId()
                ||chunk.getGenerationState()!=ChunkGenerationState.NEEDS_LIGHTING)return false;
        for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
            Long n=offset(hash,dx,dz);if(n==null)return false;
            Chunk c=physical(level,n);if(c==null||c.getGenerationState().getNativeId()<8||physical(level,n)!=c)return false;
        }
        return physical(level,hash)==chunk&&chunk.getGenerationState()==ChunkGenerationState.NEEDS_LIGHTING
                &&level.getChunkViewProgressCeiling(hash)==ChunkGenerationState.COMPLETE.getNativeId();
    }
    static Selection choose(Level level){
        Set<Long> centers=centers(level);
        if(centers.isEmpty())return null;
        var seen=new HashSet<Long>();Selection best=null;
        for(long center:centers)for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
            Long h=offset(center,dx,dz);if(h==null||!seen.add(h))continue;
            Chunk c=physical(level,h);if(!ready(level,h,c))continue;
            var d=level.getChunkGenerationDiagnostic(Level.getHashX(h),Level.getHashZ(h));
            if(d.requestState()!=ChunkGenerationState.NEEDS_LIGHTING||d.chunkState()!=ChunkGenerationState.NEEDS_LIGHTING
                    ||!d.queued()||!eligibleAge(d.ageMillis())||!"ready".equals(d.dependency()))continue;
            if(physical(level,h)!=c)continue;
            int near=distance(h,centers);
            if(best==null||better(d.ageMillis(),near,h,best.ageMillis(),best.distance(),best.hash()))
                best=new Selection(h,c,d.ageMillis(),near,d.deferrals());
        }
        return best;
    }
    static boolean stillEligible(Level level,Selection s,Chunk c){
        return s!=null&&c==s.chunk()&&distance(s.hash(),centers(level))<=1&&ready(level,s.hash(),c);
    }
    static void gate(Selection s,int active,int low,int high,long opportunities){
        System.out.println("P121_STAGE691_GATE enabled="+ENABLED+" eligible="+(s!=null)+" active="+active+" low="+low+" high="+high
                +" ageSlot="+((opportunities&7L)==7L)+" reserveAllowed="+canReserve(active,low,high,opportunities)
                +" selectedAgeMs="+(s==null?-1:s.ageMillis())+" near="+(s==null?-1:s.distance()));
    }
    static long beforeLaunch(Object request,Selection s,long requestAgeNs,int active,int low,int high,long opportunities){
        if(!TRACE||SUBMISSIONS.size()>=256)return 0;
        long id=NEXT_ID.incrementAndGet();
        var value=new Submission(id,s.chunk(),System.nanoTime());
        if(SUBMISSIONS.putIfAbsent(request,value)!=null)return 0;
        System.out.println("P121_STAGE691_SUBMIT id="+id+" state=8 normalView=true exact3x3=true ageMs="+requestAgeNs/1_000_000L
                +" near="+s.distance()+" active="+active+" low="+low+" high="+high+" opportunity="+opportunities+" deferrals="+s.deferrals());
        return id;
    }
    static void afterLaunch(Object request,long id,boolean ok,int activeAfter){
        if(id==0)return;
        if(!ok)SUBMISSIONS.remove(request);
        System.out.println("P121_STAGE691_LAUNCH id="+id+" accepted="+ok+" activeAfter="+activeAfter);
    }
    static void entry(Object request,Chunk chunk){
        if(!TRACE)return;
        Submission s=SUBMISSIONS.remove(request);if(s==null)return;
        System.out.println("P121_STAGE691_ENTRY id="+s.id()+" same="+(chunk==s.chunk())+" state="+chunk.getGenerationState().getNativeId()
                +" queueNs="+(System.nanoTime()-s.submittedNs()));
    }
}
