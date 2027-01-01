package org.powernukkitx;

import org.cloudburstmc.math.vector.Vector3f;
import org.cloudburstmc.protocol.bedrock.data.PlayerRespawnState;
import org.cloudburstmc.protocol.bedrock.packet.RespawnPacket;
import org.powernukkitx.level.GameRule;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.Position;
import org.powernukkitx.level.format.Chunk;
import java.nio.file.*;
import java.util.Locale;

/** Real login safe-spawn authority. No chunk generation, prewarm, fake support or extra teleport.
 * The current player X/Z remains the ordinary PCM view-demand centre until the first native teleport. */
public final class SafeInitialSpawn {
    private static final boolean FIXTURE_TRACE = fixtureTrace();
    private SafeInitialSpawn() {}

    // New player NBT stores only a provisional demand anchor, never a proof of READY.
    // Preserve the configured world spawn / fuzzy radius without sampling unready heightmaps.
    public static Position loginAnchor(Level level) {
        Position p = level.getGameRules().getInteger(GameRule.SPAWN_RADIUS) > 0
            ? level.getFuzzySpawnLocation() : level.getSpawnLocation().add(.5,0,.5);
        var dim = level.getDimensionData();
        double y=Math.max(dim.getMinHeight()+1,Math.min(dim.getMaxHeight()-1,p.y));
        // New provisional anchor only; the true safe position is resolved from actual
        // physical, published, lit and sent terrain, below. No persisted heightmap claim.
        return new Position(p.x,y,p.z,level);
    }

    private static boolean fixtureTrace() {
        if(!Boolean.getBoolean("pnxterra.fixture.stage677SpawnTrace"))return false;
        try {
            Path root=Path.of(".").toRealPath();
            return Files.readString(root.resolve(".pnxterra-local-protocol-fixture"))
                .equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n");
        } catch(Exception e) { return false; }
    }

    private static boolean inDimension(Level l,Position p) {
        if(p==null||p.level!=l||!Double.isFinite(p.x)||!Double.isFinite(p.y)||!Double.isFinite(p.z))return false;
        int y=p.getFloorY(); var d=l.getDimensionData();
        return y>d.getMinHeight()&&y+1<=d.getMaxHeight();
    }

    private static Chunk delivered(Player p,Level l,int bx,int bz) {
        var pcm=p.playerChunkManager;
        if(pcm==null)return null;
        final boolean used;
        synchronized(pcm) { used=pcm.getUsedChunks().contains(Level.chunkHash(bx>>4,bz>>4)); }
        if(!used)return null;
        var held=l.getPhysicalChunkIfLoaded(bx>>4,bz>>4);
        if(!(held instanceof Chunk c)||!ready(c))return null;
        return l.getPhysicalChunkIfLoaded(bx>>4,bz>>4)==c?c:null;
    }

    private static boolean ready(Chunk c) {
        return c.isStorageResolved()&&c.isInitiated()&&c.isGenerationComplete()
            &&!c.isGenerationPublicationPending()&&c.isLightingReady()&&c.isAvailable()&&!c.isDiscarded();
    }

    private static boolean safeMode(Player p) {
        return p.getServer().getSettings().baseSettings().safeSpawn() && (p.getGamemode()&1)==0;
    }

    // Validate the actual player footprint columns and native no-load floor/headroom.
    // For ordinary safe-spawn survival, every touched column must support the new pose.
    // When operator disabled safe-spawn or creative allows air, retain an in-range pose
    // but still require all footprint chunks to be actually delivered and complete.
    private static boolean valid(Player p,Position pos,boolean stand) {
        Level l=p.getLevel();
        if(l==null||l.isClosing()||!inDimension(l,pos))return false;
        double half=p.getWidth()/2.0;
        int x0=(int)Math.floor(pos.x-half+1e-6),x1=(int)Math.floor(pos.x+half-1e-6);
        int z0=(int)Math.floor(pos.z-half+1e-6),z1=(int)Math.floor(pos.z+half-1e-6);
        if(x1-x0>2||z1-z0>2)return false;
        for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++){
            Chunk c=delivered(p,l,x,z);
            if(c==null)return false;
            if(stand&&!l.standable(new Position(x+.5,pos.y,z+.5,l),true,false))return false;
            if(l.getPhysicalChunkIfLoaded(x>>4,z>>4)!=c||!ready(c))return false;
        }
        return !stand||l.standable(new Position(pos.x,pos.y,pos.z,l),true,false);
    }

    private static Position copy(Position p){return new Position(p.x,p.y,p.z,p.level);}

    // Try same-column actual existing terrain first. Bound scans; no load/generate APIs.
    // Current valid pose wins even for quick reconnects whose hasPlayedBefore timestamps
    // are ambiguous. A legitimate safe saved pose is not randomized or moved.
    private static Position find(Player p) {
        Level l=p.getLevel(); if(l==null||l.isClosing())return null;
        var current=new Position(p.x,p.y,p.z,l);
        if(valid(p,current,safeMode(p)))return current;
        int bx=current.getFloorX(),bz=current.getFloorZ();
        // Keep normal view demand in place; until its current column is delivered,
        // refuse to resolve rather than scanning distant or unready terrain.
        if(delivered(p,l,bx,bz)==null)return null;
        int radius=Math.max(0,Math.min(4,p.getServer().getSettings().playerSettings().spawnRadius()));
        for(int r=0;r<=radius;r++) for(int dx=-r;dx<=r;dx++)for(int dz=-r;dz<=r;dz++){
            if(Math.max(Math.abs(dx),Math.abs(dz))!=r)continue;
            int x=bx+dx,z=bz+dz; Chunk c=delivered(p,l,x,z); if(c==null)continue;
            // Keep a saved in-range position close to its original vertical level when possible.
            if(inDimension(l,current)){
                int y=current.getFloorY();
                for(int d=0;d<=8;d++){
                    Position q=new Position(x+.5,y+d,z+.5,l);
                    if(valid(p,q,true))return q;
                    if(d!=0){q=new Position(x+.5,y-d,z+.5,l);if(valid(p,q,true))return q;}
                }
            }
            int top=c.getHeightMap(x&15,z&15);
            // HeightMap is a candidate only, never proof of a floor.
            for(int d=0;d<=16;d++){
                Position q=new Position(x+.5,top+d,z+.5,l);
                if(valid(p,q,true))return q;
                if(d!=0){q=new Position(x+.5,top-d,z+.5,l);if(valid(p,q,true))return q;}
            }
        }
        return null;
    }

    private static boolean needsFloor(Player p,Position cached) {
        // If current pose was invalid or moved as part of safe-spawn recovery,
        // the replacement must prove a physical floor even in creative.
        return safeMode(p) || cached.x!=p.x || cached.y!=p.y || cached.z!=p.z;
    }

    /** Resolver is nullable only before READY. Existing first-spawn path calls this
     * after commit guard, and must reuse the exact verified cache, not search again. */
    public static Position resolve(Player p) {
        if(p.spawned) {
            if(p.initialRespawnPosition==null)throw new IllegalStateException("missing verified initial spawn cache");
            return p.initialRespawnPosition;
        }
        Position c=p.initialRespawnPosition;
        if(c!=null&&valid(p,c,needsFloor(p,c)))return c;
        p.initialRespawnPosition=null;
        if(p.initialRespawnReady)p.initialRespawnReady=false;
        Position candidate=find(p);
        if(candidate==null||!valid(p,candidate,needsFloor(p,candidate)))return null;
        return p.initialRespawnPosition=copy(candidate);
    }

    public static boolean areaReady(Player p){return resolve(p)!=null;}

    public static void sendReady(Player p){
        if(p.initialRespawnReady)return;
        Position candidate=resolve(p);
        if(candidate==null)return;
        // Exact native READY packet unchanged; only the authority for position differs.
        final RespawnPacket packet=new RespawnPacket();
        packet.setPosition(Vector3f.from(candidate.x,candidate.y+p.getEyeHeight(),candidate.z));
        packet.setState(PlayerRespawnState.READY_TO_SPAWN);
        packet.setPlayerRuntimeId(0);
        if(p.sendPacketImmediately(packet)){
            p.initialRespawnReady=true;
            trace("READY",p,candidate,valid(p,candidate,needsFloor(p,candidate)));
        }
    }

    private static boolean verified(Player p){
        Position c=p.initialRespawnPosition;
        if(c!=null&&valid(p,c,needsFloor(p,c)))return true;
        // Candidate became invalid after READY. Let native checkNetwork find
        // and send a fresh genuine READY on a later tick; don't use stale cache.
        p.initialRespawnPosition=null;p.initialRespawnReady=false;
        return false;
    }

    public static boolean isReady(Player p){
        // Original login/ready/chunk threshold and accepted-packet accounting retained.
        return p.loggedIn&&!p.spawned&&p.initialRespawnReady&&p.chunkLoadCount>=p.spawnThreshold&&verified(p);
    }

    public static boolean commitGuard(Player p){
        if(!isReady(p))return false;
        trace("COMMIT",p,p.initialRespawnPosition,true);
        return true;
    }

    public static void firstReturned(Player p){
        if(!FIXTURE_TRACE)return;
        var actual=new Position(p.x,p.y,p.z,p.getLevel());
        trace("FIRST",p,actual,valid(p,actual,safeMode(p)));
    }

    private static void trace(String kind,Player p,Position pos,boolean valid){
        if(!FIXTURE_TRACE)return;
        String n=p.getName(); if(!"R16FixtureA".equals(n)&&!"R16FixtureB".equals(n))return;
        System.out.println(String.format(Locale.ROOT,"P121_STAGE677_%s player=%s atMs=%d x=%.8f y=%.8f z=%.8f verified=%s health=%.3f played=%s spawned=%s sent=%d threshold=%d",
            kind,n,System.currentTimeMillis(),pos.x,pos.y,pos.z,valid,p.getHealth(),p.hasPlayedBefore(),p.spawned,p.chunkLoadCount,p.spawnThreshold));
    }
}
