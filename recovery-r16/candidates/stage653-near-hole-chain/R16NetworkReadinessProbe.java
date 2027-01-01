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
 private final Map<String,Player> fixtures=new LinkedHashMap<>();private final Set<String> seeded=new HashSet<>();
 private int samples;
 private int chainSamples;
 private static final int CHAIN_CAP=512;
 private final Set<Level> budgetSeen=Collections.newSetFromMap(new IdentityHashMap<Level,Boolean>());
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
 @EventHandler public void login(PlayerLoginEvent e){var p=e.getPlayer();if(Set.of("R16FixtureA","R16FixtureB").contains(p.getName())){fixtures.put(p.getName(),p);System.out.printf("P121_LOCAL_IDENTITY name=%s uuid=%s%n",p.getName(),p.getUniqueId());}}
 private void sample(){
  long now=System.nanoTime();
  if(lastSampleNanos!=0){
   double interval=(now-lastSampleNanos)/1e6;
   System.out.printf(Locale.ROOT,"P121_TICK_SAMPLE intervalMs=%.2f tps=%.2f compute=%d active=%d queued=%d%n",interval,getServer().getTicksPerSecondAverage(),getServer().getComputeThreadPool().getParallelism(),getServer().getComputeThreadPool().getActiveThreadCount(),getServer().getComputeThreadPool().getQueuedSubmissionCount());
  }
  lastSampleNanos=now;
  long connected=fixtures.values().stream().filter(Player::isConnected).count();long distinct=fixtures.values().stream().filter(Player::isConnected).map(Player::getUniqueId).distinct().count();
  System.out.printf("P121_LOCAL_DUAL connected=%d distinct=%d online=%d%n",connected,distinct,getServer().getOnlinePlayers().size());
  var sampledLevels=Collections.newSetFromMap(new IdentityHashMap<Level,Boolean>());
  for(var p:fixtures.values())if(p.isConnected()){
   if(p.getLevel()!=null && sampledLevels.add(p.getLevel()))sampleLevelCadence(p.getLevel());
   var indexed=getServer().lookupName(p.getName());
   if(indexed.isPresent())System.out.printf("P121_LOCAL_NAME_INDEX name=%s uuid=%s matched=%s%n",p.getName(),indexed.get(),indexed.get().equals(p.getUniqueId()));
   if(p.spawned){
    if(java.nio.file.Files.isRegularFile(java.nio.file.Path.of(".fixture-write-inventory"))&&seeded.add(p.getName())){
     boolean a=p.getName().endsWith("A");p.getInventory().setItem(0,org.powernukkitx.item.Item.get(a?"minecraft:apple":"minecraft:bread",0,a?3:5));
     System.out.printf("P121_LOCAL_INVENTORY_SEEDED name=%s%n",p.getName());
    }
    var item=p.getInventory().getItem(0);System.out.printf("P121_LOCAL_INVENTORY name=%s id=%s count=%d%n",p.getName(),item.getId(),item.getCount());
   }
   samplePlayer(p);
  }
 }
 private void sampleLevelCadence(Level level){
  try{
   var setting=getServer().getSettings().levelSettings();
   var scheduler=level.getScheduler();
   int lastHeartbeat=(int)value(scheduler,scheduler.getClass(),"currentTick");
   System.out.printf(Locale.ROOT,"P121_ACTUAL_LEVEL_CADENCE auto=%s threaded=%s base=%d limit=%d serverTick=%d schedulerTick=%d rate=%d counter=%d lastMs=%.3f levelTps=%.3f%n",
       setting.autoTickRate(),setting.levelThread(),setting.baseTickRate(),setting.autoTickRateLimit(),getServer().getTick(),lastHeartbeat,level.getTickRate(),level.tickRateCounter,level.tickRateTimeNanos/1e6,level.getMeasuredTps());
  }catch(ReflectiveOperationException|RuntimeException failure){getLogger().warning("P121_ACTUAL_LEVEL_CADENCE_FAILED "+failure.getClass().getName());}
 }
 /** Bounded read-only owner tick snapshot. Queue reads protected by the same
  * player monitor used for onLevelChunkSent; native chunk flags sampled separately
  * because generation state may advance concurrently. No loading, request, or dispatch. */
 private static boolean heapContains(it.unimi.dsi.fastutil.longs.LongHeapPriorityQueue queue,long key)throws ReflectiveOperationException{
  long[] heap=(long[])value(queue,it.unimi.dsi.fastutil.longs.LongHeapPriorityQueue.class,"heap");
  int size=queue.size();
  if(size<0||size>heap.length||size>4096)throw new IllegalStateException("near queue cap");
  for(int i=0;i<size;i++)if(heap[i]==key)return true;
  return false;
 }
 private static int bit(boolean b){return b?1:0;}
 private void sampleNearChain(Player p){
  if(chainSamples>=CHAIN_CAP){if(chainSamples++==CHAIN_CAP)System.out.println("P121_NEAR_CHAIN_CAPPED");return;}
  int sample=++chainSamples,cx=p.getChunkX(),cz=p.getChunkZ();long begin=System.currentTimeMillis();
  try{
   var pm=p.getPlayerChunkManager();var level=p.getLevel();
   if(getServer().getSettings().levelSettings().levelThread())throw new IllegalStateException("wrong owner thread fixture");
   StringBuilder rows=new StringBuilder(800);
   for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
    int x=cx+dx,z=cz+dz;long key=Level.chunkHash(x,z);
    boolean sent,view,radius,flight,loading,sendQ,readyQ,pending,live;
    Chunk ref=null;
    synchronized(pm){
     var v=(LongOpenHashSet)value(pm,PlayerChunkManager.class,"serverViewChunks");
     var r=(LongOpenHashSet)value(pm,PlayerChunkManager.class,"inRadiusChunks");
     var in=(LongOpenHashSet)value(pm,PlayerChunkManager.class,"inFlightChunks");
     var load=(it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap<?>)value(pm,PlayerChunkManager.class,"chunkLoadingQueue");
     var pen=(it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap<?>)value(pm,PlayerChunkManager.class,"pendingChunks");
     var sq=(it.unimi.dsi.fastutil.longs.LongHeapPriorityQueue)value(pm,PlayerChunkManager.class,"chunkSendQueue");
     var rq=(it.unimi.dsi.fastutil.longs.LongHeapPriorityQueue)value(pm,PlayerChunkManager.class,"chunkReadyToSend");
     sent=pm.getUsedChunks().contains(key);view=v.contains(key);radius=r.contains(key);flight=in.contains(key);loading=load.containsKey(key);
     sendQ=heapContains(sq,key);readyQ=heapContains(rq,key);pending=pen.containsKey(key);
     Object weak=pen.get(key);if(weak!=null){Object item=((java.lang.ref.WeakReference<?>)weak).get();if(item!=null)ref=(Chunk)item;}live=ref!=null;
    }
    var raw=level.getPhysicalChunkIfLoaded(x,z);boolean same=live&&raw==ref;
    // Exact resolvePendingChunk uses getChunkIfLoaded, not the physical accessor.
    boolean resolve=live&&!ref.isDiscarded()&&level.getChunkIfLoaded(x,z)==ref;
    boolean demand=level.hasCompleteChunkGenerationDemand(x,z),retained=level.isChunkViewRetained(key);
    String state="null";boolean complete=false,light=false,avail=false,pub=false,discard=false;
    if(raw instanceof Chunk ch){state=ch.getGenerationState().name();complete=ch.isGenerationComplete();light=ch.isLightingReady();avail=ch.isAvailable();pub=ch.isGenerationPublicationPending();discard=ch.isDiscarded();}
    // Fixed bit strings: native complete/light/available/publication/discarded/demand/retained;
    // player sent/view/radius/inFlight/loading/sendQ/readyQ/pending/live/samePhysical/resolveIdentity.
    if(!rows.isEmpty())rows.append(';');
    rows.append(x).append(',').append(z).append(':').append(state).append(':')
      .append(bit(complete)).append(bit(light)).append(bit(avail)).append(bit(pub)).append(bit(discard)).append(bit(demand)).append(bit(retained)).append(':')
      .append(bit(sent)).append(bit(view)).append(bit(radius)).append(bit(flight)).append(bit(loading)).append(bit(sendQ)).append(bit(readyQ)).append(bit(pending)).append(bit(live)).append(bit(same)).append(bit(resolve));
   }
   long end=System.currentTimeMillis();
   System.out.printf(Locale.ROOT,"P121_NEAR_CHAIN n=%d name=%s center=%d,%d beginMs=%d endMs=%d x=%.3f z=%.3f flying=%s rows=%s%n",
     sample,p.getName(),cx,cz,begin,end,p.getX(),p.getZ(),p.getAdventureSettings().get(org.powernukkitx.AdventureSettings.Type.FLYING),rows);
  }catch(ReflectiveOperationException|RuntimeException failure){getLogger().warning("P121_NEAR_CHAIN_FAILED "+failure.getClass().getName()+": "+failure.getMessage());}
 }

 private void samplePlayer(Player p){
  System.out.printf(Locale.ROOT,"R16_MOTION_POS name=%s x=%.3f y=%.3f z=%.3f flying=%s%n",p.getName(),p.getX(),p.getY(),p.getZ(),p.getAdventureSettings().get(org.powernukkitx.AdventureSettings.Type.FLYING));
  try {
   var pm=p.getPlayerChunkManager();var level=p.getLevel();int cx=p.getChunkX(),cz=p.getChunkZ();
   if(!budgetSeen.contains(level)){
    try{
     var mgr=(org.powernukkitx.level.generator.ChunkGenerationManager)value(level,Level.class,"chunkGenerationManager");
     int configured=level.getServer().getSettings().chunkSettings().generationQueueSize();
     int low=(int)value(mgr,mgr.getClass(),"refillLowWater");
     System.out.println("P121_TASK_SUBMIT_BUDGET configured="+configured+" low="+low+" high="+mgr.getMaxInFlight()+" workers="+getServer().getComputeThreadPool().getParallelism());
     budgetSeen.add(level);
    }catch(ReflectiveOperationException e){getLogger().warning("P121_TASK_SUBMIT_BUDGET_FAILED "+e.getClass().getName());}
   }
   var used=pm.getUsedChunks();int nearReady=0,nearSent=0,nearDemand=0;var holes=new ArrayList<String>();
   for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
    int x=cx+dx,z=cz+dz;long key=Level.chunkHash(x,z);var c=level.getPhysicalChunkIfLoaded(x,z);
    boolean sent=used.contains(key),demand=level.hasCompleteChunkGenerationDemand(x,z);if(sent)nearSent++;if(demand)nearDemand++;
    boolean ready=c instanceof Chunk ch&&ch.isGenerationComplete()&&ch.isAvailable()&&ch.isLightingReady()&&!ch.isGenerationPublicationPending();
    if(ready)nearReady++;if(!sent||!ready){var d=level.getChunkGenerationDiagnostic(x,z);holes.add(dx+","+dz+":"+(c==null?"null":c.getGenerationState().name())+"/r"+level.getChunkViewProgressCeiling(key)+"/d"+(demand?1:0)+"/s"+(sent?1:0)+"/q"+d.requestState()+"/queued"+d.queued()+"/drive"+d.drivenCeiling()+"/wait"+d.dependency()+"/age"+d.ageMillis());}
   }
   System.out.printf(Locale.ROOT,"P121_NEAR_SAMPLE center=%d,%d ready=%d sent=%d demand=%d holes=%s%n",cx,cz,nearReady,nearSent,nearDemand,holes);
  }catch(RuntimeException error){getLogger().warning("P121_NEAR_SAMPLE_FAILED "+error.getClass().getName());}
  if(p.spawned)sampleNearChain(p);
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
