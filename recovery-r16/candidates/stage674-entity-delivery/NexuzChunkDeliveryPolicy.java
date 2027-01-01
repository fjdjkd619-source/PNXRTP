package org.powernukkitx;

import java.nio.file.*;
import java.util.*;
import org.cloudburstmc.protocol.bedrock.packet.*;
import org.cloudburstmc.math.vector.Vector3f;
import org.powernukkitx.level.Level;

/** Optional isolated real-host wire-format comparison and accepted-send attribution. No gameplay/world mutation. */
public final class NexuzChunkDeliveryPolicy {
    private static final String MARKER="PNXRTP-NEXUZ-BENCH-v1\n";
    private static final boolean ISOLATED=isolated();
    private static final boolean INLINE=ISOLATED&&Boolean.getBoolean("pnxterra.nexuz.fullInline");
    private static final boolean TRACE=ISOLATED&&Boolean.getBoolean("pnxterra.nexuz.entityTrace");
    private static final int MAX_ROWS=24000,MAX_COLS=4096,MAX_PLAYERS=2;
    private static final Map<Player,Track> tracks=new IdentityHashMap<>();
    private static long seq;
    private static boolean ended;
    private NexuzChunkDeliveryPolicy(){}
    private static boolean isolated() {
        try {
            Path root=Path.of(".").toRealPath();
            Path marker=root.resolve(".pnxterra-nexuz-bench");
            return root.getFileName().toString().matches("nexuz-bench-[A-Za-z0-9_-]+")
                &&root.getParent().getFileName().toString().equals("pnx.fix")
                &&Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)
                &&Files.readString(marker).equals(MARKER);
        } catch(Exception e){return false;}
    }
    static boolean choose(boolean compatible,boolean marked,boolean requested){return compatible&&!(marked&&requested);}
    /** Retain the native compatible result unless the explicitly isolated A/B arm selects full inline. */
    public static boolean choose(boolean compatible){return choose(compatible,ISOLATED,INLINE);}
    private static final class Track {
        final int id; Level level; int nextColumn,subResponses;
        final Map<Long,Column> columns=new HashMap<>();
        Track(int id){this.id=id;}
    }
    private record Column(int label,boolean request,int subchunks,int responseCount){}
    private static void out(String s){System.out.println("P121_STAGE674_SEND seq="+(++seq)+" "+s);}
    private static void end(String reason){if(!ended){ended=true;out("kind=STOP reason="+reason);}}
    private static Track track(Player p) {
        Track t=tracks.get(p);
        if(t==null){if(tracks.size()>=MAX_PLAYERS){end("playerLimit");return null;}t=new Track(tracks.size()+1);tracks.put(p,t);}
        if(t.level!=p.getLevel()){t.level=p.getLevel();t.columns.clear();t.subResponses=0;out("kind=LEVEL player=P"+t.id);}
        return t;
    }
    /** Called immediately before native sendPacketAccepted returns; its original result is preserved. */
    public static void accepted(boolean result,Player p,BedrockPacket packet){
        if(!TRACE||!result||p==null||packet==null)return;
        boolean isSub=packet.getClass().getSimpleName().equals("SubChunkPacket");
        if(!(packet instanceof LevelChunkPacket || packet instanceof AddActorPacket || packet instanceof AddPlayerPacket || packet instanceof AddItemActorPacket)&&!isSub)return;
        synchronized(NexuzChunkDeliveryPolicy.class){
        if(ended)return;
        if(seq>=MAX_ROWS){end("rowLimit");return;}
        try {
            Track t=track(p);if(t==null)return;
            if(packet instanceof LevelChunkPacket c){
                long hash=Level.chunkHash(c.getChunkX(),c.getChunkZ());
                Column old=t.columns.get(hash);
                if(old==null&&t.columns.size()>=MAX_COLS){end("columnLimit");return;}
                int label=old==null?++t.nextColumn:old.label();
                boolean request=c.isClientNeedsToRequestSubChunks();
                Column next=new Column(label,request,c.getSubChunksCount(),t.subResponses);
                t.columns.put(hash,next);
                int bytes=c.getSerializedChunkData()==null?0:c.getSerializedChunkData().readableBytes();
                out("kind=LEVEL_CHUNK player=P"+t.id+" column=C"+label+" request="+request+" subchunks="+c.getSubChunksCount()+" bytes="+bytes+" inlineArm="+INLINE+" resend="+(old!=null));
            }else if(isSub){
                t.subResponses++;
                // No coordinates or section completion inferred: native processor may bypass Player.sendPacketAccepted.
                out("kind=SUBCHUNK_PACKET player=P"+t.id+" observedCount="+t.subResponses);
            }else{
                Vector3f pos;
                String kind;
                if(packet instanceof AddActorPacket a){pos=a.getPosition();kind="actor";}
                else if(packet instanceof AddPlayerPacket a){pos=a.getPosition();kind="player";}
                else if(packet instanceof AddItemActorPacket a){pos=a.getPosition();kind="item";}
                else return;
                if(pos==null||!Float.isFinite(pos.getX())||!Float.isFinite(pos.getZ())){out("kind=ACTOR_UNKNOWN player=P"+t.id+" actorType="+kind);return;}
                int x=(int)Math.floor(pos.getX())>>4,z=(int)Math.floor(pos.getZ())>>4;
                long hash=Level.chunkHash(x,z);Column c=t.columns.get(hash);
                boolean used=p.getPlayerChunkManager()!=null&&p.getPlayerChunkManager().isSentChunk(hash);
                out("kind=ACTOR player=P"+t.id+" actorType="+kind+" column="+(c==null?"unknown":"C"+c.label())+
                    " nativeUsed="+used+" lastMode="+(c==null?"unknown":c.request()?"request":"inline")+
                    " subchunks="+(c==null?-1:c.subchunks())+" anyObservedSubResponseSinceAnnouncement="+(c!=null&&t.subResponses>c.responseCount()));
            }
        }catch(RuntimeException e){end("traceError_"+e.getClass().getSimpleName());}
        }
    }
}
