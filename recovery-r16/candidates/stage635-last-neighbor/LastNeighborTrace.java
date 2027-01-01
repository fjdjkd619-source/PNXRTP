package org.powernukkitx.level.generator;

import java.lang.ref.WeakReference;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.lighting.InitialLightingManager;

/** Bounded, diagnostic-only actual native state8 dependency observations.
 * No acquisition, generation request, state mutation, or scheduling. */
public final class LastNeighborTrace {
 public static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.lastNeighborTrace");
 static final int CAP=128,FULL=511;
 static final long TTL=20_000_000_000L;
 private static final ConcurrentHashMap<Long,Watch> watches=new ConcurrentHashMap<>();
 private static final AtomicLong ids=new AtomicLong();
 private static volatile WeakReference<Level> levelRef=new WeakReference<>(null);
 private static boolean capped;
 private static volatile boolean faulted;
 private record Near(long ns,java.util.Set<Long> coordinates){}
 private static volatile Near near=new Near(0,java.util.Set.of());
 private static void fault(RuntimeException e){if(!faulted){faulted=true;emit("P121_LAST_NEIGHBOR_FAILED "+e.getClass().getName());}}
 private static final class Watch {
  final long id,added; final int x,z,initialMask;
  final WeakReference<Chunk> chunk;
  long lastBlocked,firstFull,wake,recheck,dispatch,worker,lightEnter,lightExit;
  boolean ended,regressed,failed; volatile boolean invalid;
  Watch(long id,Chunk c,long time,int mask){
   this.id=id;this.added=time;this.x=c.getX();this.z=c.getZ();this.initialMask=mask;this.chunk=new WeakReference<>(c);
  }
 }
 private static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
 private static void emit(String line){byte[] b=(line+"\n").getBytes(StandardCharsets.UTF_8);System.out.write(b,0,b.length);}
 private static void event(Watch w,long now,String kind,String detail){emit("P121_LAST_NEIGHBOR_EVENT id="+w.id+" ns="+now+" kind="+kind+" detail="+detail);}
 private static boolean identity(Level l,Chunk c){return c!=null&&!l.isClosing()&&!c.isDiscarded()&&l.getPhysicalChunkIfLoaded(c.getX(),c.getZ())==c;}
 // Same 3x3 loaded-neighborhood predicate as native state8 task. This is
 // a pointwise observation only; actual native boolean is separately logged.
 static int mask(Level l,Chunk c){
  int result=0,bit=0;
  for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++,bit++){
   long x=(long)c.getX()+dx,z=(long)c.getZ()+dz;
   if(x<Integer.MIN_VALUE||x>Integer.MAX_VALUE||z<Integer.MIN_VALUE||z>Integer.MAX_VALUE)continue;
   if(l.getPhysicalChunkIfLoaded((int)x,(int)z) instanceof Chunk n&&!n.isDiscarded()&&n.getGenerationState().getNativeId()>=8)result|=1<<bit;
  }
  return result;
 }
 private static boolean nearUnsent(Level l,Chunk c){
  Near n=near;long age=System.nanoTime()-n.ns();
  return levelRef.get()==l&&age>=0&&age<=250_000_000L&&n.coordinates().contains(key(c.getX(),c.getZ()))&&l.hasCompleteChunkGenerationDemand(c.getX(),c.getZ());
 }
 private static synchronized Watch register(Level l,Chunk c,int observed,String origin,long now){
  if(levelRef.get()==null)levelRef=new WeakReference<>(l);
  if(levelRef.get()!=l||!identity(l,c)||c.getGenerationState().getNativeId()!=8||c.isLightingReady()||!nearUnsent(l,c))return null;
  long k=key(c.getX(),c.getZ());Watch old=watches.get(k);
  if(old!=null)return old.chunk.get()==c&&!old.invalid?old:null;
  if(watches.size()>=CAP){if(!capped){capped=true;emit("P121_LAST_NEIGHBOR_CAPPED");}return null;}
  Watch w=new Watch(ids.incrementAndGet(),c,now,observed);
  if(observed==FULL)w.firstFull=now;else w.lastBlocked=now;
  emit("P121_LAST_NEIGHBOR_WATCH id="+w.id+" x="+w.x+" z="+w.z+" ns="+now+" mask="+observed+" origin="+origin);
  watches.put(k,w);
  return w;
 }
 private static Watch find(Chunk c){
  if(!ENABLED||faulted||c==null)return null;
  Level l=c.getLevel();
  if(l==null||levelRef.get()!=l||!identity(l,c))return null;
  Watch w=watches.get(key(c.getX(),c.getZ()));
  return w!=null&&w.chunk.get()==c&&!w.invalid?w:null;
 }
 private static void observe(Watch w,long now,int observed,String source){
  if(observed==FULL){
   if(w.firstFull==0){w.firstFull=now;event(w,now,"full",source+":"+w.lastBlocked);}
  }else if(w.firstFull==0){
   w.lastBlocked=now;
  }else if(!w.regressed){
   w.regressed=true;event(w,now,"regressed",source+":"+observed);
  }
 }
 public static void sample(Level l){try{sample0(l);}catch(RuntimeException e){fault(e);}}
 private static void sample0(Level l){
  if(!ENABLED||faulted||l.isClosing())return;
  if(levelRef.get()==null)levelRef=new WeakReference<>(l);
  if(levelRef.get()!=l)return;
  var coordinates=new java.util.HashSet<Long>();
  int players=0;
  for(var p:l.getPlayers().values())if(p.isConnected()&&p.spawned){
   if(++players>2)break;
   for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
    long x=(long)p.getChunkX()+dx,z=(long)p.getChunkZ()+dz;
    if(x<Integer.MIN_VALUE||x>Integer.MAX_VALUE||z<Integer.MIN_VALUE||z>Integer.MAX_VALUE)continue;
    if(!p.getPlayerChunkManager().getUsedChunks().contains(Level.chunkHash((int)x,(int)z)))
      coordinates.add(key((int)x,(int)z));
   }
  }
  near=new Near(System.nanoTime(),java.util.Set.copyOf(coordinates));
  for(long k:coordinates){
   if(watches.containsKey(k))continue;
   if(l.getPhysicalChunkIfLoaded((int)(k>>32),(int)k) instanceof Chunk c&&c.getGenerationState().getNativeId()==8&&!c.isLightingReady()&&nearUnsent(l,c))
    register(l,c,mask(l,c),"sample",System.nanoTime());
  }
  if(levelRef.get()!=l)return;
  for(Watch w:watches.values())synchronized(w){
   if(w.ended||w.invalid||w.dispatch!=0)continue;
   long now=System.nanoTime();Chunk c=w.chunk.get();
   if(now-w.added>TTL||!identity(l,c)){
    w.invalid=true;event(w,now,"invalid","expired-or-replaced");continue;
   }
   if(c.getGenerationState().getNativeId()==8)observe(w,now,mask(l,c),"sample");
  }
 }
 // This is invoked immediately before actual native schedule() at the
 // reevaluateAround dirty-center handoff, not a surrogate request.
 public static void wake(Level l,int x,int z){try{wake0(l,x,z);}catch(RuntimeException e){fault(e);}}
 private static void wake0(Level l,int x,int z){
  if(!ENABLED||faulted||levelRef.get()!=l||l.isClosing())return;
  for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
   long rx=(long)x+dx,rz=(long)z+dz;
   if(rx<Integer.MIN_VALUE||rx>Integer.MAX_VALUE||rz<Integer.MIN_VALUE||rz>Integer.MAX_VALUE)continue;
   Watch w=watches.get(key((int)rx,(int)rz));if(w==null)continue;
   synchronized(w){
    if(w.invalid||w.ended||w.dispatch!=0)continue;
    Chunk c=w.chunk.get();if(!identity(l,c)||c.getGenerationState().getNativeId()!=8)continue;
    long now=System.nanoTime();int m=mask(l,c);observe(w,now,m,"wake");
    if(m==FULL&&w.wake==0){w.wake=now;event(w,now,"wake",x+","+z);}
   }
  }
 }
 // Actual native dependenciesSatisfied return. A true state8 result is
 // authoritative for that invocation; no extra comparison is substituted.
 public static void recheck(boolean result,Chunk c,ChunkGenerationState state){try{recheck0(result,c,state);}catch(RuntimeException e){fault(e);}}
 private static void recheck0(boolean result,Chunk c,ChunkGenerationState state){
  if(!ENABLED||faulted||state.getNativeId()!=8||c.getLevel()==null)return;
  Level l=c.getLevel();Watch w=find(c);long now=System.nanoTime();
  if(w==null&&result&&identity(l,c)&&c.getGenerationState().getNativeId()==8&&nearUnsent(l,c))
   w=register(l,c,FULL,"native-true",now);
  if(w==null)return;
  synchronized(w){
   if(w.invalid||w.ended||w.dispatch!=0)return;
   now=System.nanoTime();
   if(result){observe(w,now,FULL,"native-true");if(w.recheck==0){w.recheck=now;event(w,now,"recheck","true");}}
   else if(w.firstFull==0){w.lastBlocked=now;}
   else if(!w.regressed){w.regressed=true;event(w,now,"regressed","native-false");}
  }
 }
 public static void dispatch(Chunk c,ChunkGenerationTask task){try{dispatch0(c,task);}catch(RuntimeException e){fault(e);}}
 private static void dispatch0(Chunk c,ChunkGenerationTask task){
  if(!ENABLED||faulted||task.stableState().getNativeId()!=8||c.getGenerationState().getNativeId()!=9)return;
  Watch w=find(c);if(w==null)return;synchronized(w){
   if(w.dispatch==0&&!w.invalid&&!w.ended){w.dispatch=System.nanoTime();event(w,w.dispatch,"dispatch","post-cas");}
  }
 }
 public static void worker(Chunk c,ChunkGenerationTask task){try{worker0(c,task);}catch(RuntimeException e){fault(e);}}
 private static void worker0(Chunk c,ChunkGenerationTask task){
  if(!ENABLED||faulted||task.stableState().getNativeId()!=8)return;
  Watch w=find(c);if(w==null)return;synchronized(w){
   if(w.worker==0&&!w.invalid&&!w.ended){w.worker=System.nanoTime();event(w,w.worker,"worker","entry");}
  }
 }
 /** Original process invocation exactly once with unchanged return/throw. */
 public static boolean lighting(InitialLightingManager manager,Chunk c){
  Watch w=null;
  try{w=find(c);
  if(w!=null)synchronized(w){
   if(w.lightEnter==0&&!w.invalid&&!w.ended){w.lightEnter=System.nanoTime();event(w,w.lightEnter,"lighting-enter","native");}
  }
  }catch(RuntimeException e){fault(e);}
  boolean result=manager.process(c);
  try{if(w!=null)synchronized(w){
   if(w.lightExit==0&&!w.invalid&&!w.ended){
    w.lightExit=System.nanoTime();boolean ready=c.isLightingReady();
    w.failed=!result||!ready;w.ended=true;
    event(w,w.lightExit,"lighting-exit",result+":"+ready);
   }
  }
  }catch(RuntimeException e){fault(e);}
  return result;
 }
}
