package org.powernukkitx;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import org.cloudburstmc.math.vector.Vector3f;
import org.cloudburstmc.protocol.bedrock.packet.*;
import org.powernukkitx.entity.Entity;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.PlayerChunkManager;
import org.powernukkitx.network.SharedPacket;
/** Bounded, opt-in observation of accepted sender queue, not receipt/rendering. */
public final class NexuzActorLifecycleTrace {
    private static final boolean TRACE=Boolean.getBoolean("pnxterra.nexuz.actorLifecycleTrace")&&marked();
    private static final int CAP=4096,MAX_ROWS=24000;
    private static final AtomicLong observedMoves=new AtomicLong(),errors=new AtomicLong();
    private static final IdentityHashMap<Player,Integer> players=new IdentityHashMap<>();
    private static final Map<Long,Integer> actors=new HashMap<>();
    private static int seq;
    private NexuzActorLifecycleTrace(){}
    private static boolean marked(){
        try{
            Path root=Path.of(".").toRealPath();Path f=root.resolve(".pnxterra-nexuz-bench");
            return root.getFileName().toString().matches("nexuz-bench-[A-Za-z0-9_-]+")
                &&root.getParent().getFileName().toString().equals("pnx.fix")
                &&Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)
                &&Files.size(f)==22&&Files.readString(f).equals("PNXRTP-NEXUZ-BENCH-v1\n");
        }catch(Exception e){return false;}
    }
    private static synchronized void line(Player p,Long runtime,String fields){
        if(seq>=MAX_ROWS)return;
        Integer player=players.get(p);
        if(player==null){if(players.size()==2)return;player=players.size()+1;players.put(p,player);}
        Integer actor=null;
        if(runtime!=null){actor=actors.get(runtime);if(actor==null&&actors.size()<CAP){actor=actors.size()+1;actors.put(runtime,actor);}}
        System.out.println("P121_STAGE684_ACTOR seq="+(++seq)+" player=P"+player+" actor=A"+(actor==null?0:actor)+" "+fields);
    }
    private static int col(double v){return ((int)Math.floor(v))>>4;}
    /** Original result and packet unmodified; never hold diagnostic monitor while calling native chunk/level accessors. */
    public static void accepted(boolean result,Player p,BedrockPacket packet){
        if(!TRACE||!result||p==null||packet==null)return;
        if(packet instanceof SharedPacket shared)packet=shared.getPacket();
        try{
            long runtime;Vector3f pos=null;String kind,wire;
            if(packet instanceof AddActorPacket a){runtime=a.getTargetRuntimeID();pos=a.getPosition();kind="ADD";wire="actor";}
            else if(packet instanceof AddPlayerPacket a){runtime=a.getTargetRuntimeID();pos=a.getPosition();kind="ADD";wire="player";}
            else if(packet instanceof AddItemActorPacket a){runtime=a.getTargetRuntimeID();pos=a.getPosition();kind="ADD";wire="item";}
            else if(packet instanceof MoveActorDeltaPacket m){runtime=m.getMoveData().getActorRuntimeID();kind="MOVE";wire="delta";}
            else if(packet instanceof MoveActorAbsolutePacket m){runtime=m.getMoveData().getActorRuntimeID();kind="MOVE";wire="absolute";}
            else if(packet instanceof MovePlayerPacket m){runtime=m.getPlayerRuntimeID();kind="MOVE";wire="player";pos=m.getPosition();}
            else if(packet instanceof RemoveActorPacket r){
                Level l=p.getLevel();Entity e=l==null?null:l.getEntityByUniqueId(r.getTargetActorID());
                line(p,e==null?null:e.runtimeId(),"kind=REMOVE sourceKnown="+(e!=null));return;
            }else return;
            Level l=p.getLevel();PlayerChunkManager m=p.getPlayerChunkManager();
            if(l==null||m==null)return;
            Entity e=l.getEntity(runtime);
            boolean packetKnown=pos!=null&&Float.isFinite(pos.getX())&&Float.isFinite(pos.getZ());
            int px=packetKnown?col(pos.getX()):0,pz=packetKnown?col(pos.getZ()):0;
            boolean packetUsed=packetKnown&&m.isSentChunk(Level.chunkHash(px,pz));
            var owner=e==null?null:e.chunk;
            boolean ownerUsed=owner!=null&&m.isSentChunk(Level.chunkHash(owner.getX(),owner.getZ()));
            boolean viewer=e!=null&&e.getViewers().containsKey(p.getLoaderId());
            boolean same=packetKnown&&owner!=null&&px==owner.getX()&&pz==owner.getZ();
            boolean positionKnown=e!=null&&Double.isFinite(e.getX())&&Double.isFinite(e.getZ());
            boolean entityPositionUsed=positionKnown&&m.isSentChunk(Level.chunkHash(col(e.getX()),col(e.getZ())));
            if(kind.equals("MOVE")){
                long n=observedMoves.incrementAndGet();
                // Observe every movement for a count; log anomalies and exponentially bounded positive samples.
                if((e==null||ownerUsed&&entityPositionUsed)&&(!packetKnown||packetUsed)&&n!=1&&(n&1023)!=0)return;
            }
            line(p,runtime,"kind="+kind+" wire="+wire+" sourceKnown="+(e!=null)+" ownerKnown="+(owner!=null)
                +" ownerUsed="+ownerUsed+" packetKnown="+packetKnown+" packetUsed="+packetUsed
                +" packetEqualsOwner="+same+" entityPositionUsed="+entityPositionUsed+" viewer="+viewer
                +" moveObservations="+observedMoves.get());
        }catch(RuntimeException e){if(errors.incrementAndGet()==1)System.out.println("P121_STAGE684_TRACE_ERROR "+e.getClass().getSimpleName());}
    }
    public static void detached(boolean sent,boolean unloaded,int count){
        if(TRACE&&sent&&!unloaded&&count>0)System.out.println("P121_STAGE684_RETAINED_VIEW_DETACH wasSent=true unloadAllowed=false viewers="+count);
    }
}
