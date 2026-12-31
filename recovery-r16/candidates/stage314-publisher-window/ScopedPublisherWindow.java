package org.powernukkitx.level;
import it.unimi.dsi.fastutil.longs.*;
import org.powernukkitx.Player;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.generator.ChunkGenerationState;

/** Isolated scoped publisher admission. Retention geometry, finalization,
 * dependencies, persisted readiness and send checks stay authoritative.
 * Deferred distance targets stay in the real publisher queue. */
public final class ScopedPublisherWindow {
    private static final int CAP=Integer.getInteger("pnxterra.publisher.window",0);
    private static final int COMPLETE=ChunkGenerationState.COMPLETE.getNativeId();
    private static final int ANCHOR=ChunkGenerationState.NEEDS_POPULATION.getNativeId();
    private static final java.util.concurrent.atomic.AtomicLong DEFERRALS=new java.util.concurrent.atomic.AtomicLong(),PROMOTIONS=new java.util.concurrent.atomic.AtomicLong();
    private ScopedPublisherWindow(){}
    public static boolean close(int x,int z,int cx,int cz){
        return Math.max(Math.abs((long)x-cx),Math.abs((long)z-cz))<=2;
    }
    public static boolean inTick(int x,int z,int cx,int cz,int tick){
        return tick>=0&&Math.max(Math.abs((long)x-cx),Math.abs((long)z-cz))<=tick;
    }
    public static int ceiling(int original,long hash,int cx,int cz,int visible,int tick,LongOpenHashSet sent,LongOpenHashSet flight,Long2ObjectOpenHashMap<?> loading){
        if(CAP<=0||original!=COMPLETE||tick>visible||visible<3||inTick(Level.getHashX(hash),Level.getHashZ(hash),cx,cz,tick)||close(Level.getHashX(hash),Level.getHashZ(hash),cx,cz)||sent.contains(hash)||flight.contains(hash)||loading.containsKey(hash))return original;
        // Keep physical view retained and at the existing native anchor role (NEEDS_POPULATION); actual selected targets
        // will be promoted to complete, or dependencies can independently drive them.
        return ANCHOR;
    }
    public static boolean defer(Player player,long hash,LongOpenHashSet flight,Long2ObjectOpenHashMap<?> loading){
        if(CAP<=0||!player.getLevel().usesScopedPlayerViewStages()||flight.size()+loading.size()<CAP)return false;
        int x=Level.getHashX(hash),z=Level.getHashZ(hash);
        if(close(x,z,player.getChunkX(),player.getChunkZ())||inTick(x,z,player.getChunkX(),player.getChunkZ(),player.getLevel().getChunkTickRadius()))return false;
        var loaded=player.getLevel().getPhysicalChunkIfLoaded(x,z);
        if(loaded instanceof Chunk c&&c.isGenerationComplete()&&c.isLightingReady()&&c.isAvailable()&&!c.isGenerationPublicationPending()&&!c.hasPersistentGenerationPublicationHold())return false;
        long n=DEFERRALS.incrementAndGet();if(n==1||(n&65535L)==0)System.out.printf("P121_WINDOW_DEFER n=%d cap=%d active=%d%n",n,CAP,flight.size()+loading.size());
        return true;
    }
    public static void promote(Player player,long hash,Long2IntOpenHashMap roles){
        if(CAP<=0||!player.getLevel().usesScopedPlayerViewStages()||!roles.containsKey(hash))return;
        int old=roles.get(hash);
        if(old==COMPLETE){roles.remove(hash);return;}
        // Match the exact native view-role change order: retain new role before releasing old.
        var level=player.getLevel();
        level.retainChunkView(hash,COMPLETE);
        level.releaseChunkView(hash,old);
        roles.remove(hash);
        level.completeChunkViewAcquisition();
        long n=PROMOTIONS.incrementAndGet();if(n==1||(n&31L)==0)System.out.printf("P121_WINDOW_PROMOTE n=%d cap=%d%n",n,CAP);
    }
}
