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
 private final Set<Level> budgetSeen=Collections.newSetFromMap(new IdentityHashMap<Level,Boolean>());
 private long lastSampleNanos;
 private int computeBudget;
 private final boolean profileTickPhase=Boolean.getBoolean("pnxterra.fixture.levelPhaseProfile");
 private final Set<Level> scheduledPhaseLevels=Collections.newSetFromMap(new IdentityHashMap<Level,Boolean>());
 private final boolean heartbeatStackProfile=Boolean.getBoolean("pnxterra.fixture.heartbeatStackProfile");
 private volatile Thread heartbeatOwner;
 private volatile boolean heartbeatSamplingStopped;
 private boolean heartbeatSamplerStarted;
 private Thread heartbeatSampler;
 private static final int STACK_POLLS_CAP=16384;
 private static final int STACK_SAMPLE_CAP=4096;
 private static void traceRecord(String row){
  byte[] bytes=(row+"\n").getBytes(java.nio.charset.StandardCharsets.UTF_8);
  System.out.write(bytes,0,bytes.length);
 }
 private static String wire(String v){
  return Base64.getUrlEncoder().withoutPadding().encodeToString(v.getBytes(java.nio.charset.StandardCharsets.UTF_8));
 }
 // Called only by the already verified actual Level scheduler owner callback.
 private void captureHeartbeatOwner(Thread owner){
  if(heartbeatSamplingStopped)return;
  heartbeatOwner=owner;
  if(heartbeatSamplerStarted)return;
  heartbeatSamplerStarted=true;
  traceRecord("P121_HEARTBEAT_STACK_ARM enabled="+heartbeatStackProfile+" owner="+owner.threadId());
  if(!heartbeatStackProfile)return;
  heartbeatSampler=new Thread(this::sampleHeartbeatStacks,"R16-fixture-heartbeat-observer");
  heartbeatSampler.setDaemon(true);
  heartbeatSampler.start();
 }
 private void sampleHeartbeatStacks(){
  final java.lang.management.ThreadMXBean mx=java.lang.management.ManagementFactory.getThreadMXBean();
  final int[] intervals={29,31,37,33,23};
  long polls=0,withInfo=0,inside=0;
  try{
   while(!heartbeatSamplingStopped&&polls<STACK_POLLS_CAP){
    Thread.sleep(intervals[(int)(polls%intervals.length)]);
    if(heartbeatSamplingStopped)break;
    Thread owner=heartbeatOwner;polls++;
    if(owner==null)continue;
    long id=owner.threadId();
    java.lang.management.ThreadInfo info=mx.getThreadInfo(id,96);
    if(info==null||heartbeatOwner!=owner)continue;
    withInfo++;
    StackTraceElement[] frames=info.getStackTrace();
    int hb=-1,level=-1;
    for(int i=0;i<frames.length;i++){
     StackTraceElement f=frames[i];
     if(hb<0&&f.getClassName().equals("org.powernukkitx.scheduler.ServerScheduler")&&f.getMethodName().equals("mainThreadHeartbeat"))hb=i;
     if(hb>=0&&i>hb&&f.getClassName().equals("org.powernukkitx.level.Level")&&f.getMethodName().equals("doTick")){level=i;break;}
    }
    if(level>=0){
     if(++inside>STACK_SAMPLE_CAP){traceRecord("P121_HEARTBEAT_STACK_CAPPED");return;}
     StringJoiner chain=new StringJoiner("|");
     for(int i=0;i<=level;i++)chain.add(frames[i].getClassName()+"#"+frames[i].getMethodName());
     String lock=info.getLockInfo()==null?"-":info.getLockInfo().getClassName();
     traceRecord("P121_HEARTBEAT_STACK_SAMPLE poll="+polls+" n="+inside+" owner="+id+" state="+info.getThreadState()+" lock="+wire(lock)+" hb="+hb+" level="+level+" stack="+wire(chain.toString()));
    }
    if(polls%64==0)traceRecord("P121_HEARTBEAT_STACK_POLL polls="+polls+" info="+withInfo+" inside="+inside);
   }
   if(!heartbeatSamplingStopped&&polls>=STACK_POLLS_CAP)traceRecord("P121_HEARTBEAT_STACK_CAPPED");
  }catch(InterruptedException stopped){
   if(!heartbeatSamplingStopped)traceRecord("P121_HEARTBEAT_STACK_FAILED "+stopped.getClass().getName());
   Thread.currentThread().interrupt();
  }catch(RuntimeException failure){
   traceRecord("P121_HEARTBEAT_STACK_FAILED "+failure.getClass().getName());
  }
 }
 @Override public void onDisable(){
  heartbeatSamplingStopped=true;
  heartbeatOwner=null;
  Thread observer=heartbeatSampler;
  if(observer!=null)observer.interrupt();
 }
 private static final String[] PHASES={"heartbeat","blockLight","timeWeather","mobSpawn","blockUpdates","entities","blockEntities","tickChunks","netSync","cleanup"};
 // The level scheduler callback executes inside actual Level.doTick heartbeat.
 // Reset diagnostics only on the owning tick thread, after prior ticks completed.
 private void scheduleLevelPhaseProbe(Level level) {
  if(!scheduledPhaseLevels.add(level))return;
  level.getScheduler().scheduleRepeatingTask(this,new Runnable(){
   boolean armed, failed;
   java.lang.reflect.Field nField, ownerField, schedulerTick;
   java.lang.reflect.Method enabled, set, avg, max;
   long lastTick;
   @Override public void run(){
    if(failed)return;
    try{
     if(!armed){
      nField=f(Level.class,"tickPhaseSampleCount");
      ownerField=f(Level.class,"tickingThread");
      schedulerTick=f(level.getScheduler().getClass(),"currentTick");
      enabled=Level.class.getMethod("isTickPhaseProfiling");
      set=Level.class.getMethod("setTickPhaseProfiling",boolean.class);
      avg=Level.class.getMethod("snapshotTickPhaseAvgNanos",boolean.class);
      max=Level.class.getMethod("snapshotTickPhaseMaxNanos",boolean.class);
      if(!Arrays.equals(PHASES,(String[])Level.class.getField("TICK_PHASE_NAMES").get(null)))throw new IllegalStateException("phase schema mismatch");
     }
     if(ownerField.get(level)!=Thread.currentThread())throw new IllegalStateException("not native level owner");
     captureHeartbeatOwner(Thread.currentThread());
     long tick=schedulerTick.getInt(level.getScheduler());
     if(!armed){
      if((boolean)enabled.invoke(level)||nField.getLong(level)!=0)throw new IllegalStateException("preexisting profiler state");
      if(profileTickPhase)set.invoke(level,true);
      armed=true;
      lastTick=tick;
      System.out.println("P121_LEVEL_PHASE_ARM enabled="+profileTickPhase+" tick="+tick+" owner=true");
      return;
     }
     if((boolean)enabled.invoke(level)!=profileTickPhase)throw new IllegalStateException("unexpected profiler mode");
     long count=nField.getLong(level);
     long[] av=(long[])avg.invoke(level,true);
     long[] mx=(long[])max.invoke(level,true);
     if(av.length!=PHASES.length||mx.length!=PHASES.length||count<0||nField.getLong(level)!=0||tick<lastTick)throw new IllegalStateException("native phase snapshot mismatch");
     for(int i=0;i<av.length;i++)if(av[i]<0||mx[i]<av[i]||(!profileTickPhase&&(av[i]!=0||mx[i]!=0)))throw new IllegalStateException("phase snapshot invalid");
     if(!profileTickPhase&&count!=0)throw new IllegalStateException("control took phase samples");
     System.out.println("P121_LEVEL_PHASE_WINDOW enabled="+profileTickPhase+" start="+lastTick+" end="+tick+" count="+count+" avg="+csv(av)+" max="+csv(mx)+" owner=true");
     lastTick=tick;
    }catch(ReflectiveOperationException|RuntimeException failure){
     failed=true;
     System.out.println("P121_LEVEL_PHASE_FAILED "+failure.getClass().getName()+":"+failure.getMessage());
     // A broken diagnostic must not risk the world. The verifier rejects this arm.
     if(armed&&profileTickPhase)try{set.invoke(level,false);}catch(ReflectiveOperationException ignored){}
    }
   }
  },20);
 }
 private static String csv(long[] values){
  StringJoiner joined=new StringJoiner(",");
  for(long v:values)joined.add(Long.toString(v));
  return joined.toString();
 }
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
   if(p.getLevel()!=null && sampledLevels.add(p.getLevel())){sampleLevelCadence(p.getLevel());scheduleLevelPhaseProbe(p.getLevel());}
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
