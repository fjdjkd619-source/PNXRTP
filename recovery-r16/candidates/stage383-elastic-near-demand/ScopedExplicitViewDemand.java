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
 private static final int EXTRA=Math.max(0,Math.min(4,Integer.getInteger("pnxterra.explicit.near.elastic",0)));
 private static final int RESERVED=Math.max(0,Math.min(CAP-1,Integer.getInteger("pnxterra.explicit.near.reserve",0)));
 private static final Map<Level,Book> books=Collections.synchronizedMap(new WeakHashMap<>());
 private static final AtomicLong skipped=new AtomicLong(),issued=new AtomicLong(),done=new AtomicLong(),failed=new AtomicLong(),nearAdmissions=new AtomicLong(),nearReservedSkips=new AtomicLong();
 static final class Book {
  private final int cap,reserved,extra;private final Set<Long> active=new HashSet<>();private long extraAdmissions,lastElasticScan;
  Book(int cap){this(cap,0);}
  Book(int cap,int reserved){this(cap,reserved,0);}
  Book(int cap,int reserved,int extra){if(cap<=0||reserved<0||reserved>=cap||extra<0||extra>4)throw new IllegalArgumentException();this.cap=cap;this.reserved=reserved;this.extra=extra;}
  synchronized boolean reserve(long key){return reserve(key,true);}
  synchronized boolean reserve(long key,boolean near){if(active.contains(key)||active.size()>=cap)return false;if(!near&&active.size()>=cap-reserved){long n=nearReservedSkips.incrementAndGet();if(n==1||(n&255L)==0)System.out.printf("P121_NEAR_RESERVED_SKIP n=%d reserved=%d cap=%d%n",n,reserved,cap);return false;}return active.add(key);}
  // Ordinary capacity remains unchanged; at saturation only genuine retained near
  // roots may borrow a separately bounded extra slot. Never evict an active owner.
  synchronized boolean scanExtra(long now){
   if(extra==0||reserved!=0||active.size()<cap||active.size()>=cap+extra||(lastElasticScan!=0&&now-lastElasticScan<50_000_000L))return false;
   lastElasticScan=now;return true;
  }
  synchronized Long chooseExtra(List<List<Long>> perPlayer){
   if(extra==0||reserved!=0||active.size()<cap||active.size()>=cap+extra)return null;
   for(int i=0;i<perPlayer.size();i++){
    int at=(int)Math.floorMod(extraAdmissions+i,perPlayer.size());
    for(long k:perPlayer.get(at))if(active.add(k)){extraAdmissions++;return k;}
   }return null;
  }
  synchronized void release(long key){active.remove(key);}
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
 private static final AtomicLong elasticPicks=new AtomicLong();
 public static void note(Level level,int x,int z){
  if(level.isClosing()||!level.usesScopedPlayerViewStages())return;
  long key=Level.chunkHash(x,z);
  int role=level.getChunkViewProgressCeiling(key);
  if(role!=FULL&&role!=PROJECTION&&role!=ANCHOR)return;
  Book book;
  synchronized(books){book=books.computeIfAbsent(level,k->new Book(CAP,RESERVED,EXTRA));}
  boolean near=RESERVED==0||nearActualPlayer(level,x,z);
  if(!book.reserve(key,near)){
   if(!book.scanExtra(System.nanoTime()))return;
   Long picked=book.chooseExtra(liveNearHoles(level));if(picked==null)return;
   key=picked;x=(int)(key>>32);z=(int)key;
   long count=elasticPicks.incrementAndGet();System.out.printf("P121_ELASTIC_NEAR n=%d base=%d extra=%d active=%d target=%d,%d%n",count,CAP,EXTRA,book.size(),x,z);
  }
  final long activeKey=key;
  if(RESERVED>0&&near){long n=nearAdmissions.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_NEAR_ADMISSION n=%d reserved=%d active=%d%n",n,RESERVED,book.size());}
  try{
   var future=level.requestChunkGenerationToState(x,z,ChunkGenerationState.COMPLETE);
   long n=issued.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_EXPLICIT_VIEW_DEMAND issued=%d cap=%d active=%d target=%d,%d%n",n,CAP,book.size(),x,z);
   future.whenComplete((chunk,err)->{
    book.release(activeKey);
    if(err==null){long completed=done.incrementAndGet();if(completed==1||(completed&63L)==0)System.out.printf("P121_EXPLICIT_VIEW_COMPLETE n=%d active=%d%n",completed,book.size());}
    else{long failures=failed.incrementAndGet();if(failures==1||(failures&31L)==0)System.out.printf("P121_EXPLICIT_VIEW_FAILURE n=%d type=%s%n",failures,err.getClass().getName());}
   });
  }catch(RuntimeException|Error e){
   book.release(activeKey);throw e; // original native fail-closed behavior
  }
 }
}
