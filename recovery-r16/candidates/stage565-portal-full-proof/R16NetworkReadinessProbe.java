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
 private boolean targetRequested;
 private volatile boolean portalDone;
 private volatile Throwable portalError;
 private Level portalLevel;
 private boolean portalPrinted;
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
  boolean fresh=Boolean.getBoolean("pnxterra.fixture.projectionBoundaryFresh");
  if(!targetRequested&&connected==2&&(fresh?java.nio.file.Files.isRegularFile(java.nio.file.Path.of(".fixture-partial-target")):Boolean.getBoolean("pnxterra.fixture.projectionTargetRequest"))){
   var owner=fixtures.get("R16FixtureA");
   if(owner!=null&&owner.spawned&&owner.getLevel()!=null){
    targetRequested=true;portalLevel=owner.getLevel();
    var first=portalLevel.requestChunkGenerationToState(16,4,org.powernukkitx.level.generator.ChunkGenerationState.COMPLETE);
    var second=portalLevel.requestChunkGenerationToState(17,4,org.powernukkitx.level.generator.ChunkGenerationState.COMPLETE);
    java.util.concurrent.CompletableFuture.allOf(first,second).whenComplete((ignored,error)->{portalError=error;portalDone=true;});
   }
  }
  if(portalDone&&!portalPrinted){
   portalPrinted=true;
   if(portalError!=null)System.out.printf("P121_PORTAL_FULL_PROOF phase=%s pass=false failure=%s%n",fresh?"fresh":"cold",portalError);
   else try{verifyPortal(portalLevel,fresh?"fresh":"cold");}
   catch(Exception e){System.out.printf("P121_PORTAL_FULL_PROOF phase=%s pass=false failure=%s%n",fresh?"fresh":"cold",e);}
  }
  for(var p:fixtures.values())if(p.isConnected()){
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
 private static Object record(Object object,String name)throws Exception{var m=object.getClass().getDeclaredMethod(name);m.setAccessible(true);return m.invoke(object);}
 private static void verifyPortal(Level level,String phase)throws Exception{
  var generator=level.getGenerator();
  var access=(org.powernukkitx.level.generator.NativeTerrainAccess)generator;
  var method=org.powernukkitx.level.generator.populator.generic.PopulatorRuinedPortal.class.getDeclaredMethod("plan",Level.class,org.powernukkitx.level.generator.Generator.class,org.powernukkitx.level.generator.NativeTerrainAccess.class,int.class,int.class);method.setAccessible(true);
  var plan=((Optional<?>)method.invoke(null,level,generator,access,16,4)).orElseThrow();
  var rows=new TreeMap<String,String>();int stable=0,misses=0,chests=0,items=0,conflictExact=0;
  var chunks=new HashMap<Long,Chunk>();
  for(int cx=16;cx<=17;cx++){
   var raw=level.getPhysicalChunkIfLoaded(cx,4);
   if(!(raw instanceof Chunk c)||!c.isGenerationComplete()||!c.isLightingReady()||!c.isAvailable()||c.isGenerationPublicationPending())throw new IllegalStateException("portal chunk not published "+cx);
   chunks.put(Level.chunkHash(cx,4),c);
  }
  Set<String> solid=Set.of("minecraft:netherrack","minecraft:obsidian","minecraft:crying_obsidian","minecraft:gold_block","minecraft:stone_bricks","minecraft:cracked_stone_bricks","minecraft:chiseled_stone_bricks","minecraft:mossy_stone_bricks");
  for(Object write:(List<?>)record(plan,"writes")){
   int x=(Integer)record(write,"x"),y=(Integer)record(write,"y"),z=(Integer)record(write,"z");String pos=x+","+y+","+z;
   var state=(org.powernukkitx.block.BlockState)record(write,"primary");
   Chunk c=chunks.get(Level.chunkHash(x>>4,z>>4));if(c==null)throw new IllegalStateException("unexpected target extent "+pos);
   var actual=c.getBlockState(x&15,y,z&15,0);
   if(state!=null&&solid.contains(state.getIdentifier())){
    stable++;if(!state.equals(actual))misses++;
    rows.put("block:"+pos,actual.getIdentifier()+":"+actual.blockStateHash());
   }
   if(x==272&&y==59&&(z==72||z==75)&&actual.getIdentifier().equals("minecraft:netherrack"))conflictExact++;
   if((Boolean)record(write,"chest")){
    chests++;
    var b=level.getBlock(x,y,z);
    if(!(b instanceof org.powernukkitx.block.BlockChest chest)||chest.getBlockEntity()==null)throw new IllegalStateException("native portal chest absent "+pos);
    for(var row:new TreeMap<>(chest.getBlockEntity().getInventory().getContents()).entrySet()){
     var item=row.getValue();if(item.getCount()<=0||item.getId().equals("minecraft:air"))continue;
     items++;byte[] tags=item.getNbtBytes();
     rows.put("loot:"+pos+":"+row.getKey(),item.getId()+":"+item.getCount()+":"+item.getDamage()+":"+java.util.HexFormat.of().formatHex(tags==null?new byte[0]:tags));
    }
   }
  }
  var digest=java.security.MessageDigest.getInstance("SHA-256");
  for(var entry:rows.entrySet()){digest.update(entry.getKey().getBytes(java.nio.charset.StandardCharsets.UTF_8));digest.update((byte)0);digest.update(entry.getValue().getBytes(java.nio.charset.StandardCharsets.UTF_8));digest.update((byte)0);}
  boolean pass=stable>0&&misses==0&&chests>0&&items>0&&conflictExact==2;
  System.out.printf("P121_PORTAL_FULL_PROOF phase=%s pass=%b stable=%d misses=%d chests=%d items=%d conflictExact=%d sha=%s%n",phase,pass,stable,misses,chests,items,conflictExact,HexFormat.of().formatHex(digest.digest()));
 }
 private void samplePlayer(Player p){
  System.out.printf(Locale.ROOT,"R16_MOTION_POS name=%s x=%.3f y=%.3f z=%.3f flying=%s%n",p.getName(),p.getX(),p.getY(),p.getZ(),p.getAdventureSettings().get(org.powernukkitx.AdventureSettings.Type.FLYING));
  try {
   var pm=p.getPlayerChunkManager();var level=p.getLevel();int cx=p.getChunkX(),cz=p.getChunkZ();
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
