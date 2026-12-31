package org.powernukkitx.level.generator;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import org.powernukkitx.level.Level;

/** Scoped-anchor retention no longer grants autonomous population for every
 * retained outer halo coordinate. Every real send request uses native bounded
 * COMPLETE demand, which drives its mandatory dependencies normally.
 * No view or dependency is removed; no generation, lighting or publication is fabricated. */
public final class ScopedExplicitViewDemand {
 private static final int ANCHOR=ChunkGenerationState.NEEDS_POPULATION.getNativeId(),PROJECTION=ChunkGenerationState.NEEDS_LIGHTING.getNativeId(),FULL=ChunkGenerationState.COMPLETE.getNativeId();
 private static final int CAP=Math.max(1,Math.min(48,Integer.getInteger("pnxterra.explicit.view.cap",16)));
 private static final boolean PICK=Boolean.getBoolean("pnxterra.explicit.near.pick");
 private static final int RESERVED=Math.max(0,Math.min(CAP-1,Integer.getInteger("pnxterra.explicit.near.reserve",0)));
 private static final Map<Level,Book> books=Collections.synchronizedMap(new WeakHashMap<>());
 private static final AtomicLong skipped=new AtomicLong(),issued=new AtomicLong(),done=new AtomicLong(),failed=new AtomicLong(),nearAdmissions=new AtomicLong(),nearReservedSkips=new AtomicLong();
 static final class Book {
  private final int cap,reserved;private final Set<Long> active=new HashSet<>();private long admitted,lastSweep;
  private final Map<Long,ScopedDemandOwnership.Scope> leases=new HashMap<>();
  Book(int cap){this(cap,0);}
  Book(int cap,int reserved){if(cap<=0||reserved<0||reserved>=cap)throw new IllegalArgumentException();this.cap=cap;this.reserved=reserved;}
  synchronized boolean reserve(long key){return reserve(key,true);}
  synchronized boolean reserve(long key,boolean near){if(active.contains(key)||active.size()>=cap)return false;if(!near&&active.size()>=cap-reserved){long n=nearReservedSkips.incrementAndGet();if(n==1||(n&255L)==0)System.out.printf("P121_NEAR_RESERVED_SKIP n=%d reserved=%d cap=%d%n",n,reserved,cap);return false;}return active.add(key);}
  // No idle reserved slots. One in eight successful admissions keeps
  // ordinary actual-request order; remaining slots pick retained near
  // holes first, rotating players, within the same native active cap.
  synchronized Long choose(long ordinary,boolean ordinaryNear,List<List<Long>> perPlayer){
   if(active.size()>=cap)return null;
   if((admitted&7L)==7L&&reserve(ordinary,ordinaryNear)){admitted++;return ordinary;}
   for(int i=0;i<perPlayer.size();i++){
    int at=(int)Math.floorMod(admitted+i,perPlayer.size());
    for(long k:perPlayer.get(at))if(reserve(k,true)){admitted++;return k;}
   }
   if(reserve(ordinary,ordinaryNear)){admitted++;return ordinary;}
   return null;
  }
  synchronized ScopedDemandOwnership.Scope register(long key){
   if(!active.contains(key)||leases.containsKey(key))throw new IllegalStateException("View admission token mismatch");
   var scope=new ScopedDemandOwnership.Scope(key);leases.put(key,scope);return scope;
  }
  synchronized boolean release(long key,ScopedDemandOwnership.Scope scope){
   if(!leases.remove(key,scope))return false;active.remove(key);return true;
  }
  synchronized void release(long key){active.remove(key);leases.remove(key);}
  synchronized List<ScopedDemandOwnership.Scope> sweep(){
   long now=System.nanoTime();if(now-lastSweep<100_000_000L)return List.of();lastSweep=now;
   return List.copyOf(leases.values());
  }
  synchronized int size(){return active.size();}
 }
 public static boolean grantView(int ceiling,int state){
  if((ceiling==ANCHOR||ceiling==PROJECTION)&&ceiling>state){
   long n=skipped.incrementAndGet();if(n==1||(n&65535L)==0)System.out.printf("P121_LAZY_ANCHOR_VIEW_SKIP n=%d%n",n);
   return false;
  }
  return ceiling>state;
 }
 // Only player scoped geometry: keep the entire native simulation square full.
 // Outer visible roots retain physical anchor role and request real COMPLETE on send.
 public static int playerCeiling(int original,int dx,int dz,int view,int tick){
  if(original!=FULL||view<0||view>12||tick<0||tick>12)return original;
  long x=Math.abs((long)dx),z=Math.abs((long)dz);
  if(x<=tick&&z<=tick)return original;
  if(x<=2&&z<=2)return original;
  return ANCHOR;
 }
 static boolean isNear(int x,int z,int cx,int cz){return Math.max(Math.abs((long)x-cx),Math.abs((long)z-cz))<=2;}
 private static boolean nearActualPlayer(Level level,int x,int z){
  for(var player:level.getPlayers().values())if(player.isConnected()&&isNear(x,z,player.getChunkX(),player.getChunkZ()))return true;
  return false;
 }
 private record Hole(long key,int distance,int state){}
 private static List<List<Long>> liveNearHoles(Level level){
  var centers=new TreeSet<Long>();
  for(var player:level.getPlayers().values())if(player.isConnected())centers.add(Level.chunkHash(player.getChunkX(),player.getChunkZ()));
  var groups=new ArrayList<List<Long>>();
  for(long center:centers){
   if(groups.size()>=2)break;var holes=new ArrayList<Hole>();int cx=(int)(center>>32),cz=(int)center;
   for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
    long xx=(long)cx+dx,zz=(long)cz+dz;if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
    long key=Level.chunkHash((int)xx,(int)zz);
    if(!level.isChunkViewRetained(key)||level.getChunkViewProgressCeiling(key)!=FULL)continue;
    var loaded=level.getPhysicalChunkIfLoaded((int)xx,(int)zz);
    if(!(loaded instanceof org.powernukkitx.level.format.Chunk chunk)||chunk.isDiscarded())continue;
    if(chunk.isGenerationComplete()&&chunk.isLightingReady()&&chunk.isAvailable()&&!chunk.isGenerationPublicationPending())continue;
    holes.add(new Hole(key,Math.max(Math.abs(dx),Math.abs(dz)),chunk.getGenerationState().getNativeId()));
   }
   holes.sort(Comparator.comparingInt(Hole::distance).thenComparing(Comparator.comparingInt(Hole::state).reversed()).thenComparingLong(Hole::key));
   groups.add(holes.stream().map(Hole::key).toList());
  }
  return groups;
 }
 private static final AtomicLong actualPicks=new AtomicLong(),staleRelease=new AtomicLong(),nativeDetach=new AtomicLong();
 public static void note(ChunkGenerationManager manager,Level level,int x,int z){
  if(level.isClosing()||!level.usesScopedPlayerViewStages())return;
  long key=Level.chunkHash(x,z);
  int role=level.getChunkViewProgressCeiling(key);
  if(role!=FULL&&role!=PROJECTION&&role!=ANCHOR)return;
  Book book;
  synchronized(books){book=books.computeIfAbsent(level,k->new Book(CAP,RESERVED));}
  if(ScopedDemandOwnership.ENABLED){
   // Only coordinates that no view/ticking area/prewarm retains. Never
   // cancel an in-view root. Book callback removal is exact-token guarded.
   for(var stale:book.sweep()){
    if(!stale.ready||level.isChunkViewRetained(stale.key))continue;
    boolean dropped=ScopedDemandOwnership.relinquish(manager,stale);
    boolean bookOnly=book.release(stale.key,stale);
    if(dropped||bookOnly){
     long n=staleRelease.incrementAndGet();if(dropped)nativeDetach.incrementAndGet();
     if(n<=64||(n&31L)==0)System.out.printf("P121_EXPLICIT_VIEW_STALE_RELEASE n=%d nativeDetached=%d target=%d,%d%n",n,nativeDetach.get(),(int)(stale.key>>32),(int)stale.key);
    }
   }
  }
  boolean near=RESERVED==0||nearActualPlayer(level,x,z);
  if(PICK&&RESERVED==0){
   // Avoid scanning players/chunks on saturated callsites.
   if(book.size()>=CAP)return;
   Long picked=book.choose(key,near,liveNearHoles(level));if(picked==null)return;
   if(picked!=key){long count=actualPicks.incrementAndGet();if(count==1||(count&63L)==0)System.out.printf("P121_NEAR_ACTUAL_PICK n=%d old=%d,%d selected=%d,%d%n",count,x,z,(int)(picked>>32),(int)(long)picked);}
   key=picked;x=(int)(key>>32);z=(int)key;
  }else if(!book.reserve(key,near))return;
  final long activeKey=key;
  final ScopedDemandOwnership.Scope scope=book.register(activeKey);
  if(RESERVED>0&&near){long n=nearAdmissions.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_NEAR_ADMISSION n=%d reserved=%d active=%d%n",n,RESERVED,book.size());}
  try{
   var future=ScopedDemandOwnership.request(scope,()->level.requestChunkGenerationToState((int)(activeKey>>32),(int)activeKey,ChunkGenerationState.COMPLETE));
   long n=issued.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_EXPLICIT_VIEW_DEMAND issued=%d cap=%d active=%d target=%d,%d%n",n,CAP,book.size(),x,z);
   future.whenComplete((chunk,err)->{
    book.release(activeKey,scope);
    if(err==null){long completed=done.incrementAndGet();if(completed==1||(completed&63L)==0)System.out.printf("P121_EXPLICIT_VIEW_COMPLETE n=%d active=%d%n",completed,book.size());}
    else if(!(err instanceof java.util.concurrent.CancellationException)){long failures=failed.incrementAndGet();if(failures==1||(failures&31L)==0)System.out.printf("P121_EXPLICIT_VIEW_FAILURE n=%d type=%s%n",failures,err.getClass().getName());}
   });
  }catch(RuntimeException|Error e){
   book.release(activeKey,scope);throw e; // original native fail-closed behavior
  }
 }
}
