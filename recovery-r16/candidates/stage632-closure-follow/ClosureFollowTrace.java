package org.powernukkitx.level.generator;

import java.lang.ref.WeakReference;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.function.Supplier;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;

/** Diagnostic only. Existing native physical entities, no scheduling, demands, or readiness writes.
 * A Level-owner sampler observes (rather than fabricating) state changes in the exact object
 * linked by a positive native preferred dispatch. Monotonic nanosecond callback events are
 * emitted only for that same object. */
public final class ClosureFollowTrace {
 public static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.closureFollowTrace");
 private static final int CAP=128;
 private static final long TTL=20_000_000_000L;
 private static final ConcurrentHashMap<Long,Watch> watches=new ConcurrentHashMap<>();
 private static final AtomicLong IDS=new AtomicLong();
 private static volatile WeakReference<Level> levelRef=new WeakReference<>(null);
 private static final ThreadLocal<Tag> tag=new ThreadLocal<>();
 private static final class Watch {
  final long id,added;final int x,z;final WeakReference<Chunk> chunk;
  volatile int last=-2; volatile boolean stopped;
  Watch(long id,Chunk c,long added){this.id=id;x=c.getX();z=c.getZ();chunk=new WeakReference<>(c);this.added=added;}
 }
 public record Tag(long id,int x,int z){}
 private static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
 private static void emit(String line){
  byte[] row=(line+"\n").getBytes(java.nio.charset.StandardCharsets.UTF_8);
  System.out.write(row,0,row.length);
 }
 private static synchronized Watch register(Level level,Chunk c,long now){
  if(levelRef.get()==null)levelRef=new WeakReference<>(level);
  if(levelRef.get()!=level)return null;
  long k=key(c.getX(),c.getZ());Watch old=watches.get(k);
  if(old!=null)return old.chunk.get()==c&&!old.stopped?old:null;
  if(watches.size()>=CAP){emit("P121_CLOSURE_FOLLOW_CAPPED");return null;}
  Watch w=new Watch(IDS.incrementAndGet(),c,now);watches.put(k,w);
  emit("P121_CLOSURE_WATCH id="+w.id+" x="+w.x+" z="+w.z+" ns="+now+" state="+c.getGenerationState().getNativeId());
  return w;
 }
 public static void track(Chunk work,int sx,int sz,int tx,int tz,long submitId){
  if(!ENABLED)return;
  Level level=work.getLevel();if(level==null||level.isClosing())return;
  var raw=level.getPhysicalChunkIfLoaded(tx,tz);
  if(!(raw instanceof Chunk target)||target.isDiscarded()||target.getGenerationState().getNativeId()!=5)return;
  long now=System.nanoTime();int roots=0;
  // Actual adjacent state8 complete-demand roots within 3x3 of a real connected spawned player.
  for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
   if(dx==0&&dz==0)continue;
   long xx=(long)tx+dx,zz=(long)tz+dz;
   if(xx<Integer.MIN_VALUE||xx>Integer.MAX_VALUE||zz<Integer.MIN_VALUE||zz>Integer.MAX_VALUE)continue;
   int x=(int)xx,z=(int)zz;boolean near=false;
   for(var p:level.getPlayers().values())if(p.isConnected()&&p.spawned&&Math.max(Math.abs((long)p.getChunkX()-x),Math.abs((long)p.getChunkZ()-z))<=1){near=true;break;}
   if(!near||!level.hasCompleteChunkGenerationDemand(x,z))continue;
   var q=level.getPhysicalChunkIfLoaded(x,z);
   if(!(q instanceof Chunk root)||root.isDiscarded()||root.getGenerationState().getNativeId()!=8)continue;
   if(target.getGenerationState().getNativeId()!=5||level.getPhysicalChunkIfLoaded(tx,tz)!=target)continue;
   Watch t=register(level,target,now),r=register(level,root,now);
   if(t==null||r==null)continue;
   if(target.getGenerationState().getNativeId()!=5||root.getGenerationState().getNativeId()!=8)continue;
   emit("P121_CLOSURE_LINK submit="+submitId+" target="+t.id+" root="+r.id+" source="+sx+","+sz+" ns="+now+" targetState=5 rootState=8");
   roots++;
  }
 }
 public static void sample(Level level){
  if(!ENABLED||levelRef.get()!=level||level.isClosing())return;
  long now=System.nanoTime();
  for(Watch w:watches.values()){
   if(w.stopped)continue;
   var c=w.chunk.get();
   if(now-w.added>TTL){w.stopped=true;emit("P121_CLOSURE_END id="+w.id+" reason=expired ns="+now);continue;}
   if(c==null||level.getPhysicalChunkIfLoaded(w.x,w.z)!=c||c.isDiscarded()){
    w.stopped=true;emit("P121_CLOSURE_END id="+w.id+" reason=replaced ns="+now);continue;
   }
   int state=c.getGenerationState().getNativeId();
   int packed=state*8+(c.isAvailable()?1:0)+(c.isLightingReady()?2:0)+(c.isGenerationPublicationPending()?4:0);
   if(w.last!=packed){w.last=packed;emit("P121_CLOSURE_STATE id="+w.id+" ns="+now+" state="+state+" available="+c.isAvailable()+" light="+c.isLightingReady()+" pending="+c.isGenerationPublicationPending());}
   if(c.isAvailable()&&c.isLightingReady()&&!c.isGenerationPublicationPending()&&c.isGenerationComplete())w.stopped=true;
  }
 }
 private static Tag find(Level level,int x,int z){
  if(!ENABLED||levelRef.get()!=level)return null;
  Watch w=watches.get(key(x,z));if(w==null)return null;var c=w.chunk.get();
  if(c==null||level.getPhysicalChunkIfLoaded(x,z)!=c||c.isDiscarded())return null;
  return new Tag(w.id,x,z);
 }
 public static Tag current(){return ENABLED?tag.get():null;}
 public static void mark(Tag t,String phase){
  if(t!=null)emit("P121_CLOSURE_CALLBACK id="+t.id()+" ns="+System.nanoTime()+" phase="+phase);
 }
 public static CompletableFuture<Void> afterLighting(Level level,int x,int z,Supplier<CompletableFuture<Void>> action){
  Tag t=find(level,x,z);
  if(t==null)return action.get();
  mark(t,"enter");
  Tag previous=tag.get();tag.set(t);
  try{
   CompletableFuture<Void> future=action.get();
   mark(t,"return");
   // Attach observer only. The identical original future remains authoritative.
   future.whenComplete((v,e)->mark(t,e==null?"prepared":"failed"));
   return future;
  }finally{if(previous==null)tag.remove();else tag.set(previous);}
 }
}
