package org.powernukkitx.terra.validation;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.PlayerChunkManager;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.plugin.PluginBase;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.nio.file.*;

/** Local server fixture: ordinary pre-network lifecycle only. No fabricated player, login,
 * Bedrock packet, "spawn-ready", forced generation-to-COMPLETE, headless generate-neighbors, or live deployment. */
public final class OrdinaryRetainedViewProbe extends PluginBase {
    private static final String MARKER=".pnxterra-ordinary-view-fixture";
    private final List<Set<Long>> owners=new ArrayList<>();
    private final Set<Long> baseline=new HashSet<>(), union=new HashSet<>(), visibleSet=new HashSet<>(), callbacks=new HashSet<>();
    private final Map<Long,CompletableFuture<IChunk>> pending=new HashMap<>();
    private final Set<Long> firstFlag=new HashSet<>(); private List<Long> visible=List.of();
    private Method retain,release,done,physical,display; private Level level;
    private boolean started,finished; private long begin, nextReport;
    private int threshold, perTick, observe; private boolean deadlineMarked; private String lastCounts="";
    @Override public void onEnable(){
        try{
            String marker=Files.readString(Path.of(MARKER));String expected="private-ordinary-view-v1\n"+Path.of(".").toRealPath()+"\n";
            if(!marker.equals(expected)||Boolean.getBoolean("pnx.terra.smoke.generate-neighbors"))throw new IllegalStateException("not a fresh dedicated non-headless fixture");
            retain=method(Level.class,"retainChunkView",long.class);release=method(Level.class,"releaseChunkView",long.class);
            done=method(Level.class,"completeChunkViewAcquisition");physical=method(PlayerChunkManager.class,"isInServerViewRadius",int.class,int.class,int.class);display=method(PlayerChunkManager.class,"isInChunkViewRadius",int.class,int.class,int.class);
            getServer().getScheduler().scheduleDelayedTask(this,this::start,10);
        }catch(Exception e){failure(e);}
    }
    static Method method(Class<?> cls,String n,Class<?>...args)throws Exception{var m=cls.getDeclaredMethod(n,args);m.setAccessible(true);return m;}
    static int constant(String n)throws Exception{var f=PlayerChunkManager.class.getDeclaredField(n);f.setAccessible(true);return f.getInt(null);}
    void start(){
        if(finished)return;
        try{
            if(!getServer().getIp().equals("127.0.0.1")||!getServer().getOnlinePlayers().isEmpty()||!getServer().hasWhitelist())throw new IllegalStateException("loopback/allow-list/zero-player witness violated");
            level=getServer().getDefaultLevel();if(level==null||level.getSeed()!=20261227L||!level.getGenerator().getClass().getName().equals("org.powernukkitx.terra.TerraGenerator"))throw new IllegalStateException("wrong generator/seed");
            observe=Integer.getInteger("pnxterra.testOnly.observeOrdinaryAfter420",0);if(observe<0||observe>600)throw new IllegalStateException("invalid bounded observation");
            threshold=getServer().getSettings().chunkSettings().spawnThreshold();
            perTick=Math.max(1,getServer().getSettings().chunkSettings().maxChunkLoadsPerPlayerTick());
            int vd=2;int td=Math.max(constant("MIN_SERVER_TICK_DISTANCE"),Math.min(constant("MAX_SERVER_TICK_DISTANCE"),getServer().getSettings().chunkSettings().tickRadius()));
            int radius=Math.max(vd,td)+constant("SERVER_VIEW_PADDING");
            if(radius!=10 || threshold<=0)throw new IllegalStateException("unsupported native view profile radius="+radius+" threshold="+threshold);
            begin=System.nanoTime();for(int[] center:new int[][]{{0,0},{1,0}}){
                Set<Long> held=new LinkedHashSet<>();owners.add(held);
                for(int dx=-radius;dx<=radius;dx++)for(int dz=-radius;dz<=radius;dz++){
                    if(!(Boolean)physical.invoke(null,dx,dz,radius))continue;
                    long k=Level.chunkHash(center[0]+dx,center[1]+dz);
                    if(union.add(k)&&level.isChunkViewRetained(k))baseline.add(k);
                    retain.invoke(level,k);held.add(k);
                    if(Math.abs(dx)<=vd&&Math.abs(dz)<=vd&&(Boolean)display.invoke(null,dx,dz,vd))visibleSet.add(k);
                }
                done.invoke(level);
            }
            visible=new ArrayList<>(visibleSet);visible.sort(Comparator.comparingLong(k->{long x=Level.getHashX(k),z=Level.getHashZ(k);return Math.min(x*x+z*z,(x-1)*(x-1)+z*z);}));
            started=true;getLogger().info("ORDINARY_VIEW_START owners=2 physicalUnion="+union.size()+" visibleUnion="+visible.size()+" physicalRadius="+radius+" testedViewDistance=2 configuredSpawnThreshold="+threshold+" noRealPlayers=true noForcedComplete=true");
            getServer().getScheduler().scheduleRepeatingTask(this,this::tick,2);
        }catch(Throwable e){failure(e);}
    }
    void tick(){
        if(!started||finished)return;
        try{
            if(!getServer().getOnlinePlayers().isEmpty())throw new IllegalStateException("unexpected real player in synthetic view fixture");
            int ready=0,cross=0,loads=0;var census=new TreeMap<String,Integer>();
            for(long k:visible){
                int x=Level.getHashX(k),z=Level.getHashZ(k);
                var f=pending.get(k);
                if(f==null&&loads<perTick){
                    f=level.getChunkAsync(x,z);pending.put(k,f);loads++;
                }
                if(f==null||!f.isDone())continue;
                IChunk value=f.getNow(null);IChunk now=level.getChunkIfLoaded(x,z);
                if(!(value instanceof Chunk c)||value!=now||c.isDiscarded()){pending.remove(k);continue;}
                callbacks.add(k);boolean complete=c.isGenerationComplete(),light=c.isLightingReady(),available=c.isAvailable();
                census.merge(c.getGenerationState()+":light="+light+":available="+available,1,Integer::sum);
                if(!(complete&&light)){
                    // In actual loadQueuedChunks(true) the join flag only changes request coalescing.
                    // Both values go through requestView, never the headless requestToState COMPLETE.
                    level.prepareChunkLightingForSend(x,z,firstFlag.add(k));
                    continue;
                }
                if(!available)continue;ready++;if((x==0&&Math.abs(z)<=1)||(z==0&&Math.abs(x)<=1))cross++;
            }
            long seconds=(System.nanoTime()-begin)/1000000000L;lastCounts="elapsed="+seconds+" getChunkAsyncCallbacks="+callbacks.size()+" visible="+visible.size()+" ready="+ready+" readyOriginCross="+cross+"/5 states="+census;
            if(seconds>=nextReport){nextReport=seconds+20;getLogger().info("ORDINARY_VIEW_PROGRESS "+lastCounts+" originDiagnostic="+level.getChunkGenerationDiagnostic(0,0));}
            // This measures real prerequisites, not the Player.sentChunks network counter.
            boolean all=cross==5&&ready==30&&visible.size()==30;
            if(seconds>=420 && (!all || seconds>420) && !deadlineMarked){deadlineMarked=true;
                getLogger().warning("ORDINARY_VIEW_DEADLINE_MISSED "+lastCounts+" extraObservationSeconds="+observe);}
            if(all && seconds<=420){boolean refs=releaseOwners();if(!refs)throw new IllegalStateException("lease mismatch");finished=true;getLogger().info("ORDINARY_VIEW_PASS "+lastCounts+" returnedLeases=true actualNetworkPackets=0");}
            else if(all && seconds>420 && observe>0){boolean refs=releaseOwners();finished=true;getLogger().warning("ORDINARY_VIEW_LATE "+lastCounts+" returnedLeases="+refs+" actualNetworkPackets=0");}
            else if(seconds>=420+observe){boolean refs=releaseOwners();finished=true;getLogger().error("ORDINARY_VIEW_TIMEOUT "+lastCounts+" returnedLeases="+refs+" actualNetworkPackets=0");}
        }catch(Throwable e){failure(e);}
    }
    boolean releaseOwners()throws Exception{
        if(level==null)return true;
        boolean shared=true;for(int i=0;i<owners.size();i++){
            var held=owners.get(i);for(long k:new ArrayList<>(held)){release.invoke(level,k);held.remove(k);}
            if(i==0 && owners.size()>1)for(long k:owners.get(1))shared&=level.isChunkViewRetained(k);
        }
        for(long k:union)shared&=(level.isChunkViewRetained(k)==baseline.contains(k));
        return shared;
    }
    void failure(Throwable t){finished=true;try{releaseOwners();}catch(Exception extra){t.addSuppressed(extra);}
        getLogger().error("ORDINARY_VIEW_FAILED "+lastCounts,t);}
    @Override public void onDisable(){try{releaseOwners();}catch(Exception e){getLogger().error("ORDINARY_VIEW_RELEASE_FAILED",e);}}
}
