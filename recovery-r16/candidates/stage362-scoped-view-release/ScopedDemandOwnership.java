package org.powernukkitx.level.generator;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.function.Supplier;
import org.powernukkitx.level.format.IChunk;

/** Isolated receipt-pinned ownership experiment. The ordinary API remains
 * uncancellable. Scope relinquishes ONLY a native demand exclusively claimed
 * by this exact view admission; pre-existing/new ordinary owners are protected.
 * No active generation stage, WAL or storage publication is cancelled. */
final class ScopedDemandOwnership {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.explicit.view.release");
 static final java.util.concurrent.atomic.AtomicLong IDS=new java.util.concurrent.atomic.AtomicLong();
 static final class Scope {final long key,id=IDS.incrementAndGet();volatile Object demand;volatile boolean ready;Scope(long key){this.key=key;}}
 private record Claim(boolean ordinary,long scopeId){}
 private static final WeakHashMap<Object,Claim> CLAIMS=new WeakHashMap<>();
 private static final ThreadLocal<Scope> CURRENT=new ThreadLocal<>();
 private static final Class<?> DEMAND;
 private static final Field HASH,MAP,COMPLETE,TERRAIN,STATES;
 private static final Method RELEASE;
 static {
  if(!ENABLED){DEMAND=null;HASH=null;MAP=null;COMPLETE=null;TERRAIN=null;STATES=null;RELEASE=null;}else try{
   DEMAND=Class.forName("org.powernukkitx.level.generator.ChunkGenerationManager$GenerationDemand");
   HASH=field(DEMAND,"chunkHash");MAP=field(ChunkGenerationManager.class,"demands");COMPLETE=field(DEMAND,"completionFuture");TERRAIN=field(DEMAND,"terrainFuture");STATES=field(DEMAND,"stateFutures");
   RELEASE=ChunkGenerationManager.class.getDeclaredMethod("releaseDriven",DEMAND);
   if(!RELEASE.trySetAccessible())throw new IllegalStateException("native release authority unavailable");
  }catch(ReflectiveOperationException e){throw new ExceptionInInitializerError(e);}
 }
 static Field field(Class<?> c,String n)throws ReflectiveOperationException{
  var f=c.getDeclaredField(n);if(!f.trySetAccessible())throw new IllegalAccessException(n);return f;
 }
 static CompletableFuture<IChunk> request(Scope scope,Supplier<CompletableFuture<IChunk>> action){
  if(!ENABLED){try{return action.get();}finally{scope.ready=true;}}
  if(CURRENT.get()!=null)throw new IllegalStateException("nested scoped generation admission");
  CURRENT.set(scope);
  try{return action.get();}
  finally{CURRENT.remove();scope.ready=true;}
 }
 /** Injected in native demand-map compute lambda before returning the exact value.
  * Both ordinary claims and detach execute under the same per-coordinate map lock. */
 public static void claim(Object demand){
  if(!ENABLED)return;
  try{
   long key=HASH.getLong(demand);Scope scope=CURRENT.get();
   boolean scoped=scope!=null&&scope.key==key&&scope.demand==null;
   if(scoped){scope.demand=demand;CURRENT.remove();}
   synchronized(CLAIMS){Claim old=CLAIMS.get(demand);CLAIMS.put(demand,new Claim(!scoped||(old!=null&&old.ordinary()),scoped?scope.id:old==null?0:old.scopeId()));}
  }catch(IllegalAccessException e){throw new IllegalStateException("native claim",e);}
 }
 private static boolean solelyScoped(Object demand,Scope scope){
  synchronized(CLAIMS){Claim claim=CLAIMS.get(demand);return claim!=null&&!claim.ordinary()&&claim.scopeId()==scope.id;}
 }
 static Object detach(ConcurrentHashMap<Long,Object> demands,Scope scope){
  if(!scope.ready||scope.demand==null)return null;
  final Object[] detached={null};
  demands.computeIfPresent(scope.key,(key,actual)->{
   if(actual!=scope.demand||!solelyScoped(actual,scope))return actual;
   try{
    if(((CompletableFuture<?>)COMPLETE.get(actual)).isDone())return actual;
   }catch(IllegalAccessException e){throw new IllegalStateException(e);}
   detached[0]=actual;return null;
  });
  return detached[0];
 }
 @SuppressWarnings("unchecked") static boolean relinquish(ChunkGenerationManager manager,Scope scope){
  try{
   var demands=(ConcurrentHashMap<Long,Object>)MAP.get(manager);Object dropped=detach(demands,scope);
   if(dropped==null)return false;
   // Ordinary native demand cleanup, outside the map lock. Do not call
   // failDemandsDriving: other independent owners of the same chunks stay live.
   RELEASE.invoke(manager,dropped);
   var err=new CancellationException("Scoped player view no longer retained");
   ((CompletableFuture<?>)TERRAIN.get(dropped)).completeExceptionally(err);
   ((CompletableFuture<?>)COMPLETE.get(dropped)).completeExceptionally(err);
   for(var f:((Map<?,CompletableFuture<?>>)STATES.get(dropped)).values())f.completeExceptionally(err);
   return true;
  }catch(ReflectiveOperationException e){throw new IllegalStateException("native scoped relinquish refused",e);}
 }
}
