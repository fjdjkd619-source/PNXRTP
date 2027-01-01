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
 // Read-only, fixture identity-limited event attribution; no cancellation or grant.
 @EventHandler(priority=org.powernukkitx.event.EventPriority.MONITOR,ignoreCancelled=false)
 public void stage660Damage(org.powernukkitx.event.entity.EntityDamageEvent e){
  if(e.getEntity() instanceof Player p && fixtures.get(p.getName())==p){
   var item=p.getInventory().getItem(0);
   System.out.println(String.format(Locale.ROOT,"P121_STAGE660_DAMAGE name=%s atMs=%d tid=%d cause=%s cancelled=%s amount=%.6f health=%.6f x=%.3f y=%.3f z=%.3f slot=%s count=%d",p.getName(),System.currentTimeMillis(),Thread.currentThread().getId(),e.getCause(),e.isCancelled(),e.getFinalDamage(),p.getHealth(),p.getX(),p.getY(),p.getZ(),item.getId(),item.getCount()));
  }
 }
 @EventHandler(priority=org.powernukkitx.event.EventPriority.MONITOR,ignoreCancelled=false)
 public void stage660Death(org.powernukkitx.event.player.PlayerDeathEvent e){
  var p=e.getEntity();if(fixtures.get(p.getName())!=p)return;
  var item=p.getInventory().getItem(0);int expectedDrops=0;
  String witness=p.getName().endsWith("A")?"minecraft:apple":"minecraft:bread";
  for(var drop:e.getDrops())if(drop!=null&&witness.equals(drop.getId()))expectedDrops+=drop.getCount();
  System.out.println(String.format(Locale.ROOT,"P121_STAGE660_DEATH name=%s atMs=%d tid=%d cancelled=%s keepInventory=%s health=%.6f x=%.3f y=%.3f z=%.3f slot=%s count=%d witnessDrops=%d",p.getName(),System.currentTimeMillis(),Thread.currentThread().getId(),e.isCancelled(),e.getKeepInventory(),p.getHealth(),p.getX(),p.getY(),p.getZ(),item.getId(),item.getCount(),expectedDrops));
 }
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
    System.out.println(String.format(Locale.ROOT,"P121_STAGE660_SLOT name=%s atMs=%d tid=%d slot=%s count=%d health=%.6f x=%.3f y=%.3f z=%.3f",p.getName(),System.currentTimeMillis(),Thread.currentThread().getId(),item.getId(),item.getCount(),p.getHealth(),p.getX(),p.getY(),p.getZ()));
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
  if(p.spawned && java.nio.file.Files.isRegularFile(java.nio.file.Path.of(".fixture-write-inventory"))) sampleGround(p);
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
   System.out.printf(Locale.ROOT,"P121_SURVIVAL_STATE name=%s x=%.3f y=%.3f z=%.3f survival=%s flying=%s grounded=%s sprint=%s nearReady=%d nearUsed=%d atMs=%d%n",p.getName(),p.getX(),p.getY(),p.getZ(),p.isSurvival(),p.getAdventureSettings().get(org.powernukkitx.AdventureSettings.Type.FLYING),p.isOnGround(),p.isSprinting(),nearReady,nearSent,System.currentTimeMillis());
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
 // Read-only route guide: only native already-ready physical chunks, local current-height slice.
 // No generation/acquisition/path requests and no writes to the world.
 private void sampleGround(Player p){
  try{
   var level=p.getLevel(); var b=new StringBuilder();
   b.append(String.format(Locale.ROOT,"%.6f %.6f %.6f %.6f %s %s %s%n",p.getX(),p.getY(),p.getZ(),p.getBaseOffset(),p.isSurvival(),p.getAdventureSettings().get(org.powernukkitx.AdventureSettings.Type.FLYING),p.isOnGround()));
   int cx=p.getFloorX(),cz=p.getFloorZ(),cy=(int)Math.round(p.getY());
   var readyCache=new HashMap<Long,Chunk>();
   for(int x=cx-6;x<=cx+6;x++)for(int z=cz-6;z<=cz+6;z++){
    long k=Level.chunkHash(x>>4,z>>4);
    if(!readyCache.containsKey(k)){
     var ch=level.getPhysicalChunkIfLoaded(x>>4,z>>4);
     readyCache.put(k,ch instanceof Chunk c&&c.isGenerationComplete()&&c.isAvailable()&&c.isLightingReady()&&!c.isGenerationPublicationPending()?c:null);
    }
    Chunk c=readyCache.get(k); if(c==null)continue;
    // Enumerate all safe supported levels, not arbitrary single nearest floor:
    // nearby terraces/caves can overlap in one column. Client must connect them by legal edges.
    for(int y=cy-3;y<=cy+3;y++){
      if(!level.isYInRange(y-1)||!level.isYInRange(y+1))continue;
      var support=c.getBlockState(x&15,y-1,z&15,0).toBlock();
      if(!support.isSolid()||!support.isFullBlock())continue;
      var foot=c.getBlockState(x&15,y,z&15,0).toBlock();var head=c.getBlockState(x&15,y+1,z&15,0).toBlock();
      if(!foot.canPassThrough()||!head.canPassThrough())continue;
      if(foot.getId().contains("water")||foot.getId().contains("lava")||head.getId().contains("water")||head.getId().contains("lava"))continue;
      if(!c.getBlockState(x&15,y,z&15,1).getIdentifier().equals("minecraft:air")||!c.getBlockState(x&15,y+1,z&15,1).getIdentifier().equals("minecraft:air"))continue;
      boolean jumpClear=level.isYInRange(y+2) &&
         c.getBlockState(x&15,y+2,z&15,0).toBlock().canPassThrough() &&
         c.getBlockState(x&15,y+2,z&15,1).getIdentifier().equals("minecraft:air");
      b.append(x).append(' ').append(y).append(' ').append(z).append(' ').append(jumpClear?'1':'0').append('\n');
    }
   }
   var target=java.nio.file.Path.of(".native-ground-"+p.getName());
   var tmp=java.nio.file.Path.of(target+".tmp");java.nio.file.Files.writeString(tmp,b);
   java.nio.file.Files.move(tmp,target,java.nio.file.StandardCopyOption.ATOMIC_MOVE,java.nio.file.StandardCopyOption.REPLACE_EXISTING);
  }catch(Exception e){getLogger().warning("P121_GROUND_SAMPLE_FAILED "+e.getClass().getName()+": "+e.getMessage());}
 }

}
