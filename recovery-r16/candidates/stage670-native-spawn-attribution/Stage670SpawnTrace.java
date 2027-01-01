package org.powernukkitx;

import java.nio.file.*;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.Position;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.math.Vector3;

/** Fixture-only read-only spawn attribution. Never requests a chunk or changes a player. */
public final class Stage670SpawnTrace {
    private static final Set<String> NAMES=Set.of("R16FixtureA","R16FixtureB");
    private static final boolean ENABLED=fixture();
    private static final AtomicLong SEQ=new AtomicLong();
    private static final Set<String> FIRST_AREA=ConcurrentHashMap.newKeySet();
    private Stage670SpawnTrace(){}
    private static boolean fixture(){
        if(!Boolean.getBoolean("pnxterra.fixture.stage670SpawnTrace"))return false;
        try{
            Path root=Path.of(".").toRealPath();
            return Files.readString(root.resolve(".pnxterra-local-protocol-fixture"))
                .equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n");
        }catch(java.io.IOException e){return false;}
    }
    private static boolean selected(Player p){return ENABLED&&p!=null&&p.getName()!=null&&NAMES.contains(p.getName());}
    private static void out(String kind,String fields){
        System.out.println("P121_STAGE670 kind="+kind+" seq="+SEQ.incrementAndGet()+" tid="+Thread.currentThread().threadId()+" atMs="+System.currentTimeMillis()+" "+fields);
    }
    private static String vector(Vector3 v){
        return v==null?"null":String.format(Locale.ROOT,"%.6f,%.6f,%.6f",v.x,v.y,v.z);
    }
    // A compact snapshot of actual already present chunk authority at the exact column.
    // Unknown is never mistaken for solid support, nor does this method load/request a chunk.
    private static String snapshot(Level level,Vector3 v){
        if(level==null||v==null)return "null";
        int x=v.getFloorX(),y=v.getFloorY(),z=v.getFloorZ();
        int min=level.getDimensionData().getMinHeight(),max=level.getDimensionData().getMaxHeight();
        var physical=level.getPhysicalChunkIfLoaded(x>>4,z>>4);
        if(!(physical instanceof Chunk c))return min+","+max+",absent,unknown,false,false,false,false,false,false,false,unknown,unknown";
        boolean storage=c.isStorageResolved(),init=c.isInitiated(),complete=c.isGenerationComplete(),
                pending=c.isGenerationPublicationPending(),light=c.isLightingReady(),available=c.isAvailable(),discarded=c.isDiscarded();
        String height=storage?Integer.toString(c.getHeightMap(x&15,z&15)):"unknown";
        String stand="unknown";
        boolean ready=storage&&init&&complete&&!pending&&light&&available&&!discarded;
        if(ready&&level.getPhysicalChunkIfLoaded(x>>4,z>>4)==c&&y>min&&y+1<max){
            // Exact native standability predicate, explicit no-load argument.
            stand=Boolean.toString(level.standable(new Vector3(v.x,v.y,v.z),true,false));
        }
        // Repeat identity check so a disappearing/replaced physical handle cannot certify support.
        if(level.getPhysicalChunkIfLoaded(x>>4,z>>4)!=c){ready=false;stand="unknown";}
        return min+","+max+","+c.getGenerationState().name()+","+height+","+storage+","+init+","+complete+","+pending+","+light+","+available+","+discarded+","+ready+","+stand;
    }
    private static String info(Player p){
        Level level=p.getLevel();
        return "player="+p.getName()+" played="+p.hasPlayedBefore()+" logged="+p.loggedIn+" spawned="+p.spawned
            +" setting="+p.getServer().getSettings().baseSettings().safeSpawn()+" gamemode="+p.getGamemode()
            +" health="+p.getHealth()+" ready="+p.initialRespawnReady+" sent="+p.chunkLoadCount+" threshold="+p.spawnThreshold
            +" current="+vector(p)+" now="+snapshot(level,p)
            +" cache="+vector(p.initialRespawnPosition)+" cached="+snapshot(level,p.initialRespawnPosition);
    }
    private static void traceError(String kind,RuntimeException e){out("TRACE_ERROR","where="+kind+" error="+e.getClass().getSimpleName());}
    public static void player(Player p,String kind){
        if(!selected(p)||(kind.startsWith("LOGIN_RETURN_")&&!p.loggedIn))return;
        try{out(kind,info(p));}catch(RuntimeException e){traceError(kind,e);}
    }
    public static void resolved(Position resolved,Player p,String kind){
        if(!selected(p))return;
        try{out(kind,info(p)+" result="+vector(resolved)+" resultState="+snapshot(resolved==null?null:resolved.level,resolved));}
        catch(RuntimeException e){traceError(kind,e);}
    }
    public static void area(boolean result,Player p){
        if(!selected(p)||(!result&&!FIRST_AREA.add(p.getName())))return;
        try{out("AREA_RETURN",info(p)+" result="+result);}catch(RuntimeException e){traceError("AREA_RETURN",e);}
    }
    public static void spawnReady(boolean result,Player p){
        if(result)player(p,"SPAWN_READY_TRUE");
    }
    // Restrict level tracing to actual login/safe-spawn call chains, not unrelated generation queries.
    private static String caller(){
        if(!ENABLED)return null;
        for(var f:Thread.currentThread().getStackTrace()){
            String c=f.getClassName(),n=f.getMethodName();
            if(c.equals("org.powernukkitx.Player")&&(n.equals("processLogin")||n.equals("initEntity")||n.equals("resolveInitialRespawnPosition")))return "Player."+n;
            if(c.equals("org.powernukkitx.Server")&&n.equals("newPlayerData"))return "Server."+n;
        }
        return null;
    }
    private static String input(Vector3 v){
        return " input="+vector(v)+" livePlayer="+(v instanceof Player p?p.getName():"false");
    }
    public static void levelEntry(Level level,Vector3 v,String kind){
        String caller=caller();if(caller==null)return;
        try{out(kind,"caller="+caller+input(v)+" inputState="+snapshot(level,v));}
        catch(RuntimeException e){traceError(kind,e);}
    }
    public static void levelResult(Position result,Level level,Vector3 v,String kind){
        String caller=caller();if(caller==null)return;
        try{out(kind,"caller="+caller+input(v)+" inputState="+snapshot(level,v)+" result="+vector(result)+" resultState="+snapshot(result==null?null:result.level,result));}
        catch(RuntimeException e){traceError(kind,e);}
    }
    public static void highest(int height,Level level,Vector3 v,String kind){
        String caller=caller();if(caller==null)return;
        try{out(kind,"caller="+caller+input(v)+" inputState="+snapshot(level,v)+" highest="+height);}
        catch(RuntimeException e){traceError(kind,e);}
    }
}
