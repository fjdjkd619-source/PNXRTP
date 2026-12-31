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
 private static final boolean FORWARD=Boolean.getBoolean("pnxterra.explicit.realForward");
 private static final int ORDINARY_FORWARD_CAP=Math.max(2,Math.min(4,Integer.getInteger("pnxterra.explicit.ordinaryForwardCap",2)));
 private static final boolean FAIR_ZERO_DEMAND=Boolean.getBoolean("pnxterra.explicit.fairZeroDemand");
 private static final boolean ORDINARY_NEAR_FIRST=Boolean.getBoolean("pnxterra.explicit.ordinaryNearFirst");
 private static final int RESERVED=Math.max(0,Math.min(CAP-1,Integer.getInteger("pnxterra.explicit.near.reserve",0)));
 private static final Map<Level,Book> books=Collections.synchronizedMap(new WeakHashMap<>());
 private static final AtomicLong skipped=new AtomicLong(),issued=new AtomicLong(),done=new AtomicLong(),failed=new AtomicLong(),nearAdmissions=new AtomicLong(),nearReservedSkips=new AtomicLong();
 static final class Book {
  private final int cap,reserved,extra;private final Set<Long> active=new HashSet<>(),forwardActive=new HashSet<>();private long extraAdmissions,lastElasticScan,nearAdmissionsFair,lastNearScan;private int nearStreak,fairStreak;private long lastFairScan,fairAdmissions;
  private final IdentityHashMap<Object,Motion> movement=new IdentityHashMap<>();
  private Set<Long> travelHints=Set.of();private long travelUntil;
  Book(int cap){this(cap,0);}
  Book(int cap,int reserved){this(cap,reserved,0);}
  Book(int cap,int reserved,int extra){if(cap<=0||reserved<0||reserved>=cap||extra<0||extra>4)throw new IllegalArgumentException();this.cap=cap;this.reserved=reserved;this.extra=extra;}
  synchronized boolean reserve(long key){return reserve(key,true);}
  synchronized boolean reserve(long key,boolean near){if(active.contains(key)||active.size()>=cap)return false;if(!near&&active.size()>=cap-reserved){long n=nearReservedSkips.incrementAndGet();if(n==1||(n&255L)==0)System.out.printf("P121_NEAR_RESERVED_SKIP n=%d reserved=%d cap=%d%n",n,reserved,cap);return false;}boolean added=active.add(key);if(added){nearStreak=0;fairStreak=0;}return added;}
  // Ordinary capacity remains unchanged; at saturation only genuine retained near
  // roots may borrow a separately bounded extra slot. Never evict an active owner.
  synchronized boolean scanFair(long now){
   if(active.size()>=cap||fairStreak>=3||(lastFairScan!=0&&now-lastFairScan<25_000_000L))return false;
   lastFairScan=now;return true;
  }
  private int outstanding(FairGroup g){
   int n=0;for(long key:g.holes())if(active.contains(key)||g.nativeDemand().contains(key))n++;return n;
  }
  synchronized FairPick chooseStarved(List<FairGroup> groups){
   if(groups.size()!=2||active.size()>=cap||fairStreak>=3)return null;
   int a=outstanding(groups.get(0)),b=outstanding(groups.get(1));
   if(a>0&&b>0)return null;
   for(int i=0;i<2;i++){
    int at=(int)((fairAdmissions+i)&1L);if((at==0?a:b)!=0)continue;
    FairGroup g=groups.get(at);
    for(long k:g.holes())if(!g.nativeDemand().contains(k)&&active.add(k)){
     fairAdmissions=at+1L;fairStreak++;return new FairPick(k,at,a,b);
    }
   }
   return null;
  }
  synchronized boolean scanNearOrdinary(long now){
   if(active.size()>=cap||nearStreak>=3||(lastNearScan!=0&&now-lastNearScan<25_000_000L))return false;
   lastNearScan=now;return true;
  }
  synchronized Long chooseNearOrdinary(List<List<Long>> groups){
   if(active.size()>=cap||nearStreak>=3||groups.isEmpty())return null;
   for(int i=0;i<groups.size();i++){
    int at=(int)Math.floorMod(nearAdmissionsFair+i,groups.size());
    for(long k:groups.get(at))if(active.add(k)){nearAdmissionsFair++;nearStreak++;return k;}
   }
   return null;
  }
  synchronized Long chooseForwardOrdinary(List<List<Long>> groups){
   if(active.size()>=cap-reserved||nearStreak>=3||forwardActive.size()>=ORDINARY_FORWARD_CAP||groups.isEmpty())return null;
   for(int i=0;i<groups.size();i++){
    int at=(int)Math.floorMod(nearAdmissionsFair+i,groups.size());
    for(long k:groups.get(at))if(active.add(k)){forwardActive.add(k);nearAdmissionsFair++;nearStreak++;return k;}
   }
   return null;
  }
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
  synchronized Motion sample(Object player,double x,double z,long now){var m=observe(movement.get(player),x,z,now);movement.put(player,m);return m;}
  synchronized void pruneMotion(Set<Object> live){movement.keySet().removeIf(p->!live.contains(p));}
  synchronized Long chooseForward(List<List<Long>> groups){
   if(extra==0||reserved!=0||active.size()<cap||active.size()>=cap+extra||forwardActive.size()>=Math.min(2,extra))return null;
   for(int i=0;i<groups.size();i++){
    int at=(int)Math.floorMod(extraAdmissions+i,groups.size());
    for(long k:groups.get(at))if(active.add(k)){forwardActive.add(k);extraAdmissions++;return k;}
   }return null;
  }
  synchronized void release(long key){active.remove(key);forwardActive.remove(key);}
  synchronized int size(){return active.size();}
  synchronized int forwardSize(){return forwardActive.size();}
  synchronized Set<Long> activeForwardSnapshot(){return Set.copyOf(forwardActive);}
  synchronized Motion recentMotion(Object player){return movement.get(player);}
  synchronized void publishHints(Set<Long> hints,long now){if(hints.size()>24)throw new IllegalArgumentException("travel hints cap");travelHints=Set.copyOf(hints);travelUntil=now+2_500_000_000L;}
  synchronized void clearHints(){travelHints=Set.of();travelUntil=0;}
  synchronized Set<Long> hints(long now){if(now>travelUntil||travelUntil==0){clearHints();return Set.of();}return travelHints;}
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
 record Motion(double x,double z,long sampled,long changed,int dx,int dz){}
 static Motion observe(Motion old,double x,double z,long now){
  if(old==null||!Double.isFinite(x)||!Double.isFinite(z)||now<old.sampled())return new Motion(x,z,now,now,0,0);
  double dx=x-old.x(),dz=z-old.z();long elapsed=now-old.sampled();
  if(!Double.isFinite(dx)||!Double.isFinite(dz)||Math.max(Math.abs(dx),Math.abs(dz))>12||elapsed>3_000_000_000L)return new Motion(x,z,now,now,0,0);
  if(dx*dx+dz*dz>=.04&&elapsed>0){
   double peak=Math.max(Math.abs(dx),Math.abs(dz));
   return new Motion(x,z,now,now,Math.abs(dx)>=peak*.35?(dx>0?1:-1):0,Math.abs(dz)>=peak*.35?(dz>0?1:-1):0);
  }
  return now-old.changed()>3_000_000_000L?new Motion(x,z,now,old.changed(),0,0):new Motion(x,z,now,old.changed(),old.dx(),old.dz());
 }
 static List<Long> forwardKeys(int cx,int cz,Motion m,java.util.function.LongPredicate actual){
  if(m.dx()==0&&m.dz()==0)return List.of();var keys=new ArrayList<Long>();
  for(int ahead=2;ahead<=4;ahead++)for(int side=-1;side<=1;side++){
   long x=(long)cx+ahead*m.dx()-side*m.dz(),z=(long)cz+ahead*m.dz()+side*m.dx();
   if(x<Integer.MIN_VALUE||x>Integer.MAX_VALUE||z<Integer.MIN_VALUE||z>Integer.MAX_VALUE)continue;
   long key=Level.chunkHash((int)x,(int)z);if(actual.test(key))keys.add(key);
  }
  return List.copyOf(keys);
 }
 private record Hole(long key,int distance,int state){}
 record FairGroup(List<Long> holes,Set<Long> nativeDemand){}
 record FairPick(long key,int group,int firstOutstanding,int secondOutstanding){}
 private static boolean actualUnfinishedFull(Level level,long key){
  if(!level.isChunkViewRetained(key)||level.getChunkViewProgressCeiling(key)!=FULL)return false;
  var loaded=level.getPhysicalChunkIfLoaded((int)(key>>32),(int)key);
  return loaded instanceof org.powernukkitx.level.format.Chunk c&&!c.isDiscarded()&&(!c.isGenerationComplete()||!c.isLightingReady()||!c.isAvailable()||c.isGenerationPublicationPending());
 }
 // Only existing forward admissions, actual native COMPLETE demand and the
 // currently observable direction. No mutation/sampling of planner history.
 static Set<Long> liveForwardDebt(Level level){
  Book book;synchronized(books){book=books.get(level);}if(book==null)return Set.of();
  Set<Long> active=book.activeForwardSnapshot();if(active.isEmpty())return Set.of();
  var result=new HashSet<Long>();long now=System.nanoTime();int players=0;var live=Collections.newSetFromMap(new IdentityHashMap<Object,Boolean>());
  for(var p:level.getPlayers().values())if(p.isConnected()&&p.spawned){
   if(players++>=2)break;live.add(p);Motion m=book.sample(p,p.getX(),p.getZ(),now);
   if(m==null||now<m.changed()||now-m.changed()>3_000_000_000L)continue;
   result.addAll(forwardKeys(p.getChunkX(),p.getChunkZ(),m,k->active.contains(k)&&actualUnfinishedFull(level,k)
      &&level.hasCompleteChunkGenerationDemand((int)(k>>32),(int)k)));
  }
  return Set.copyOf(result);
 }
 private static final AtomicLong TRAVEL_HINTS=new AtomicLong(),TRAVEL_SELECTED=new AtomicLong(),TRAVEL_COMPLETED=new AtomicLong(),TRAVEL_FAILED=new AtomicLong();
 /** Plugin supplies ordered-only actual motion coordinates, no native request,
  * no extra capacity, no movement/physics mutation. Expire within 2.5 seconds. */
 public static int publishTravelHints(Level level,long[] proposed){
  if(level==null||level.isClosing()||!level.usesScopedPlayerViewStages()||proposed==null||proposed.length>24)return 0;
  Book book;synchronized(books){book=books.get(level);}if(book==null)return 0;
  var eligible=new HashSet<Long>();var candidates=new HashSet<Long>();for(long k:proposed)candidates.add(k);
  long now=System.nanoTime();int players=0;var live=Collections.newSetFromMap(new IdentityHashMap<Object,Boolean>());
  for(var p:level.getPlayers().values())if(p.isConnected()&&p.spawned){
   if(players++>=2)break;live.add(p);Motion m=book.sample(p,p.getX(),p.getZ(),now);
   if(m==null||now<m.changed()||now-m.changed()>3_000_000_000L)continue;
   eligible.addAll(forwardKeys(p.getChunkX(),p.getChunkZ(),m,k->candidates.contains(k)&&actualUnfinishedFull(level,k)
      &&!level.hasCompleteChunkGenerationDemand((int)(k>>32),(int)k)));
  }
  book.pruneMotion(live);book.publishHints(eligible,now);
  if(!eligible.isEmpty()){long n=TRAVEL_HINTS.incrementAndGet();if(n<=8||(n&127)==0)System.out.printf("P121_TRAVEL_HINT_PUBLISHED n=%d size=%d active=%d%n",n,eligible.size(),book.size());}
  return eligible.size();
 }
 public static void clearTravelHints(Level level){Book book;synchronized(books){book=books.get(level);}if(book!=null)book.clearHints();}
 static List<Long> prioritizeHints(List<Long> actual,Set<Long> hints){
  if(hints.isEmpty())return actual;var ordered=new ArrayList<Long>(actual.size());
  for(long k:actual)if(hints.contains(k))ordered.add(k);
  for(long k:actual)if(!hints.contains(k))ordered.add(k);
  return List.copyOf(ordered);
 }
 private static List<List<Long>> liveForwardHoles(Level level,Book book){
  var live=Collections.newSetFromMap(new IdentityHashMap<Object,Boolean>());var groups=new ArrayList<List<Long>>();long now=System.nanoTime();
  for(var p:level.getPlayers().values())if(p.isConnected()&&p.spawned){
   if(groups.size()>=2)break;live.add(p);var m=book.sample(p,p.getX(),p.getZ(),now);
   groups.add(prioritizeHints(forwardKeys(p.getChunkX(),p.getChunkZ(),m,k->actualUnfinishedFull(level,k)),book.hints(now)));
  }
  book.pruneMotion(live);return groups;
 }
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
 private static List<FairGroup> liveFairGroups(Level level){
  var groups=liveNearHoles(level);if(groups.size()!=2)return List.of();
  var out=new ArrayList<FairGroup>(2);
  for(var holes:groups){var demand=new HashSet<Long>();for(long k:holes)if(level.hasCompleteChunkGenerationDemand((int)(k>>32),(int)k))demand.add(k);out.add(new FairGroup(holes,Set.copyOf(demand)));}
  return List.copyOf(out);
 }
 private static final AtomicLong fairZeroPicks=new AtomicLong();
 private static final AtomicLong elasticPicks=new AtomicLong(),forwardPicks=new AtomicLong(),ordinaryNearPicks=new AtomicLong(),ordinaryForwardPicks=new AtomicLong();
 public static void note(Level level,int x,int z){
  if(level.isClosing()||!level.usesScopedPlayerViewStages())return;
  long key=Level.chunkHash(x,z);
  int role=level.getChunkViewProgressCeiling(key);
  if(role!=FULL&&role!=PROJECTION&&role!=ANCHOR)return;
  Book book;
  synchronized(books){book=books.computeIfAbsent(level,k->new Book(CAP,RESERVED,EXTRA));}
  boolean actualNear=nearActualPlayer(level,x,z);
  boolean near=RESERVED==0||actualNear,ordinaryPicked=false,travelHintPick=false;
  // A real far send request may lend an ordinary free slot to a physically
  // retained incomplete near FULL chunk, up to three admissions in a row.
  // The original far request remains in its native retry queue. A following
  // ordinary successful admission resets the streak; no active owner evicted.
  // A fully retained second real player's near ring can have no actual
  // COMPLETE demand while the first fills the cap. On an ordinary free slot,
  // prefer the starving ring even if the triggering request itself is near.
  // Shared coordinates count for both; existing active jobs are never evicted.
  if(FAIR_ZERO_DEMAND&&book.scanFair(System.nanoTime())){
   FairPick fair=book.chooseStarved(liveFairGroups(level));
   if(fair!=null){
    key=fair.key();x=(int)(key>>32);z=(int)key;near=true;ordinaryPicked=true;
    long n=fairZeroPicks.incrementAndGet();if(n<=16||(n&127)==0)System.out.printf("P121_FAIR_ZERO_PICK n=%d group=%d prior=%d,%d active=%d target=%d,%d%n",n,fair.group(),fair.firstOutstanding(),fair.secondOutstanding(),book.size(),x,z);
   }
  }
  if(!ordinaryPicked&&ORDINARY_NEAR_FIRST&&!actualNear&&book.scanNearOrdinary(System.nanoTime())){
   // Sample actual player positions even when immediate near holes win.
   // Only real retained FULL unfinished forward targets may be admitted.
   var forward=FORWARD?liveForwardHoles(level,book):List.<List<Long>>of();
   Long picked=book.chooseNearOrdinary(liveNearHoles(level));boolean ahead=false;
   if(picked==null&&FORWARD){picked=book.chooseForwardOrdinary(forward);ahead=picked!=null;}
   if(picked!=null){
    key=picked;x=(int)(key>>32);z=(int)key;near=!ahead;ordinaryPicked=true;
    if(ahead){travelHintPick=book.hints(System.nanoTime()).contains(key);long n=ordinaryForwardPicks.incrementAndGet();if(n<=8||(n&127)==0)System.out.printf("P121_ORDINARY_FORWARD_PICK n=%d active=%d target=%d,%d%n",n,book.size(),x,z);System.out.printf("P121_ORDINARY_FORWARD_CAP selected=%d activeForward=%d activeTotal=%d%n",ORDINARY_FORWARD_CAP,book.forwardSize(),book.size());}
    else{long n=ordinaryNearPicks.incrementAndGet();if(n<=8||(n&127)==0)System.out.printf("P121_ORDINARY_NEAR_PICK n=%d active=%d target=%d,%d%n",n,book.size(),x,z);}
   }
  }
  if(!ordinaryPicked&&!book.reserve(key,near)){
   if(!book.scanExtra(System.nanoTime()))return;
   var forward=FORWARD?liveForwardHoles(level,book):List.<List<Long>>of();
   Long picked=book.chooseExtra(liveNearHoles(level));boolean ahead=false;
   if(picked==null&&FORWARD){picked=book.chooseForward(forward);ahead=picked!=null;}
   if(picked==null)return;
   key=picked;x=(int)(key>>32);z=(int)key;
   if(ahead)System.out.printf("P121_ELASTIC_FORWARD n=%d active=%d target=%d,%d%n",forwardPicks.incrementAndGet(),book.size(),x,z);
   long count=elasticPicks.incrementAndGet();System.out.printf("P121_ELASTIC_NEAR n=%d base=%d extra=%d active=%d target=%d,%d%n",count,CAP,EXTRA,book.size(),x,z);
  }
  final long activeKey=key;
  final boolean hinted=travelHintPick;
  if(hinted){long n=TRAVEL_SELECTED.incrementAndGet();System.out.printf("P121_TRAVEL_HINT_SELECTED n=%d target=%d,%d active=%d forward=%d cap=%d%n",n,x,z,book.size(),book.forwardSize(),CAP);}
  if(RESERVED>0&&near){long n=nearAdmissions.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_NEAR_ADMISSION n=%d reserved=%d active=%d%n",n,RESERVED,book.size());}
  try{
   var future=level.requestChunkGenerationToState(x,z,ChunkGenerationState.COMPLETE);
   long n=issued.incrementAndGet();if(n==1||(n&63L)==0)System.out.printf("P121_EXPLICIT_VIEW_DEMAND issued=%d cap=%d active=%d target=%d,%d%n",n,CAP,book.size(),x,z);
   future.whenComplete((chunk,err)->{
    book.release(activeKey);
    if(hinted){if(err==null&&chunk instanceof org.powernukkitx.level.format.Chunk c&&!c.isDiscarded()&&c.isGenerationComplete()&&c.isLightingReady()&&c.isAvailable()&&!c.isGenerationPublicationPending()){long hintCompletedCount=TRAVEL_COMPLETED.incrementAndGet();System.out.printf("P121_TRAVEL_HINT_COMPLETE n=%d target=%d,%d%n",hintCompletedCount,(int)(activeKey>>32),(int)activeKey);}else{long hintFailedCount=TRAVEL_FAILED.incrementAndGet();System.out.printf("P121_TRAVEL_HINT_FAILURE n=%d type=%s%n",hintFailedCount,err==null?"unready-native-result":err.getClass().getName());}}
    if(err==null){long completed=done.incrementAndGet();if(completed==1||(completed&63L)==0)System.out.printf("P121_EXPLICIT_VIEW_COMPLETE n=%d active=%d%n",completed,book.size());}
    else{long failures=failed.incrementAndGet();if(failures==1||(failures&31L)==0)System.out.printf("P121_EXPLICIT_VIEW_FAILURE n=%d type=%s%n",failures,err.getClass().getName());}
   });
  }catch(RuntimeException|Error e){
   book.release(activeKey);throw e; // original native fail-closed behavior
  }
 }
}
