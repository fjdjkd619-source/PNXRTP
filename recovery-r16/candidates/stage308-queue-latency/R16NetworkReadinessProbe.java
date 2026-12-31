package org.powernukkitx.terra.probe;
import org.powernukkitx.Player;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.event.Listener;
import org.powernukkitx.event.EventHandler;
import org.powernukkitx.event.player.PlayerLoginEvent;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.PlayerChunkManager;
import org.powernukkitx.level.format.Chunk;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import java.lang.reflect.Field;
import java.util.*;
public final class R16NetworkReadinessProbe extends PluginBase implements Listener {
 private Player fixture;
 private int samples;
 private long lastSampleNanos;
 private int computeBudget;
 private static Field f(Class<?> c,String n)throws ReflectiveOperationException{var f=c.getDeclaredField(n);f.setAccessible(true);return f;}
 private static Object value(Object o,Class<?> c,String n)throws ReflectiveOperationException{return f(c,n).get(o);}
 @Override public void onEnable(){
  computeBudget=Integer.getInteger("pnxterra.fixture.computeWorkers",2);
  if(computeBudget<2||computeBudget>3||Runtime.getRuntime().availableProcessors()!=3)throw new IllegalStateException("fixture compute budget invalid");
  var pool=getServer().getComputeThreadPool();
  int before=pool.getParallelism();pool.setParallelism(computeBudget);
  if(pool.getParallelism()!=computeBudget)throw new IllegalStateException("fixture pool setting refused");
  System.out.println("P121_COMPUTE_BUDGET original="+before+" selected="+pool.getParallelism()+" processors="+Runtime.getRuntime().availableProcessors());
  getServer().getPluginManager().registerEvents(this,this);getServer().getScheduler().scheduleRepeatingTask(this,this::sample,20);
 }
 @EventHandler public void login(PlayerLoginEvent e){if(e.getPlayer().getName().equals("R16Fixture"))fixture=e.getPlayer();}
 private void sample(){
  long now=System.nanoTime();
  if(lastSampleNanos!=0){
   double interval=(now-lastSampleNanos)/1e6;
   System.out.printf(Locale.ROOT,"P121_TICK_SAMPLE intervalMs=%.2f tps=%.2f compute=%d active=%d queued=%d%n",interval,getServer().getTicksPerSecondAverage(),getServer().getComputeThreadPool().getParallelism(),getServer().getComputeThreadPool().getActiveThreadCount(),getServer().getComputeThreadPool().getQueuedSubmissionCount());
  }
  lastSampleNanos=now;
  var p=fixture;if(p==null||!p.isConnected())return;
  try { var manager=(org.powernukkitx.level.generator.ChunkGenerationManager)value(p.getLevel(),Level.class,"chunkGenerationManager"); System.out.printf("P121_GENERATION_QUEUE maxInFlight=%d active=%d queued=%d%n",manager.getMaxInFlight(),manager.getInFlightCount(),manager.getPendingCount()); }catch(Throwable ignored){System.out.println("P121_GENERATION_QUEUE observation failed "+ignored.getClass().getSimpleName());}
  System.out.printf(Locale.ROOT,"R16_MOTION_POS x=%.3f y=%.3f z=%.3f flying=%s%n",p.getX(),p.getY(),p.getZ(),p.getAdventureSettings().get(org.powernukkitx.AdventureSettings.Type.FLYING));
  if(++samples%5!=0)return;
  try {
   var m=p.getPlayerChunkManager();var view=(LongOpenHashSet)value(m,PlayerChunkManager.class,"serverViewChunks");
   var visible=(LongOpenHashSet)value(m,PlayerChunkManager.class,"inRadiusChunks");
   Map<String,Integer> states=new TreeMap<>(),physical=new TreeMap<>();
   int ready=0,complete=0,light=0,publicationPending=0,available=0;
   for(long key:view){var c=p.getLevel().getPhysicalChunkIfLoaded(Level.getHashX(key),Level.getHashZ(key));physical.merge(c==null?"null":c.getGenerationState().name(),1,Integer::sum);}
   for(long key:visible){
    var c=p.getLevel().getPhysicalChunkIfLoaded(Level.getHashX(key),Level.getHashZ(key));states.merge(c==null?"null":c.getGenerationState().name(),1,Integer::sum);
    if(c instanceof Chunk chunk){if(chunk.isGenerationComplete())complete++;if(chunk.isLightingReady())light++;if(chunk.isAvailable())available++;if(chunk.isGenerationPublicationPending())publicationPending++;
       if(chunk.isGenerationComplete()&&chunk.isLightingReady()&&chunk.isAvailable()&&!chunk.isGenerationPublicationPending())ready++;}
   }
   Object sq=value(m,PlayerChunkManager.class,"chunkSendQueue"),rq=value(m,PlayerChunkManager.class,"chunkReadyToSend");
   int sending=((it.unimi.dsi.fastutil.longs.LongHeapPriorityQueue)sq).size(),readyQueue=((it.unimi.dsi.fastutil.longs.LongHeapPriorityQueue)rq).size();
   int loading=((it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap<?>)value(m,PlayerChunkManager.class,"chunkLoadingQueue")).size();
   int flight=((LongOpenHashSet)value(m,PlayerChunkManager.class,"inFlightChunks")).size();
   int sentSet=((LongOpenHashSet)value(m,PlayerChunkManager.class,"sentChunks")).size();
   System.out.printf("R16_NETWORK_READINESS center=%d,%d view=%d visible=%d physical=%d states=%s physicalStates=%s complete=%d light=%d available=%d publicationPending=%d ready=%d sendQueue=%d readyQueue=%d loading=%d inFlight=%d sentSet=%d sent=%d threshold=%s chunkLoadCount=%s respawnReady=%s spawned=%s%n",
     p.getChunkX(),p.getChunkZ(),p.getViewDistance(),visible.size(),view.size(),states,physical,complete,light,available,publicationPending,ready,sending,readyQueue,loading,flight,sentSet,m.getLevelChunksSentSinceStart(),value(p,Player.class,"spawnThreshold"),value(p,Player.class,"chunkLoadCount"),value(p,Player.class,"initialRespawnReady"),value(p,Player.class,"spawned"));
  }catch(Throwable failure){getLogger().error("R16_NETWORK_DIAGNOSTIC_FAILURE",failure);}
 }
}
