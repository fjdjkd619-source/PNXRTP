import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.*;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator.Prepared;
import sun.misc.Unsafe;
/** Native method ownership contracts only, inert shell; no fabricated native persistence/ACK. */
public final class Ownership696 {
 static final ChunkPos TARGET=new ChunkPos(7,-7);
 static final Field U;
 static {try{U=Unsafe.class.getDeclaredField("theUnsafe");U.setAccessible(true);}catch(Exception e){throw new ExceptionInInitializerError(e);}}
 static final Class<?> C=PnxGenerationJournalRuntime.class;
 static void req(boolean b,String s){if(!b)throw new IllegalStateException(s);}
 static void put(Object o,String n,Object v)throws Exception{var f=C.getDeclaredField(n);f.setAccessible(true);f.set(o,v);}
 static Object invoke(Object o,String n,Class<?>[] p,Object... a)throws Exception{var m=C.getDeclaredMethod(n,p);m.setAccessible(true);return m.invoke(o,a);}
 static final class Shell {
  final PnxGenerationJournalRuntime runtime;
  final ConcurrentHashMap<ChunkPos,Prepared<?>> pending=new ConcurrentHashMap<>();
  final ConcurrentHashMap<ChunkPos,CompletableFuture<Void>> active=new ConcurrentHashMap<>();
  final Set<ChunkPos> scheduled=new HashSet<>(),persisting=new HashSet<>();
  final Prepared<?> prepared;
  Shell()throws Exception{
   runtime=(PnxGenerationJournalRuntime)((Unsafe)U.get(null)).allocateInstance(C);
   var p=Prepared.class.getDeclaredConstructors();req(p.length==1,"prepared constructor");p[0].setAccessible(true);
   prepared=(Prepared<?>)p[0].newInstance("inert-contract",TARGET,"no-native-proof",null,false,List.of());
   put(runtime,"pendingFinalizations",pending);put(runtime,"activeTargetFinalizations",active);put(runtime,"scheduledTargetPersistence",scheduled);
   put(runtime,"persistingTargets",persisting);put(runtime,"preparedGroupTargets",new HashSet<>());put(runtime,"preparedBoundaryTargets",new HashSet<>());put(runtime,"fixtureGroupTargets",new HashSet<>());
   pending.put(TARGET,prepared);active.put(TARGET,new CompletableFuture<>());
  }
  boolean schedule(){return runtime.scheduleTargetPersistence(TARGET);}
  boolean defer()throws Exception{return (boolean)invoke(runtime,"deferPreparedTargetDuringClose",new Class<?>[]{ChunkPos.class,Prepared.class,String.class},TARGET,prepared,"fixture contract defer");}
  boolean persist()throws Exception{return (boolean)invoke(runtime,"persistPreparedTargetDuringClose",new Class<?>[]{ChunkPos.class,Prepared.class},TARGET,prepared);}
  void retained(){req(pending.get(TARGET)==prepared&&active.containsKey(TARGET),"exact handle lost");}
 }
 public static void main(String[] args)throws Exception{
  boolean on=Boolean.parseBoolean(args[0]);
  var a=new Shell();req(a.schedule(),"first queued owner claim");req(!a.schedule(),"duplicate queued claim");
  boolean removed=a.defer();req(removed!=on,"close defer displaced queued owner");
  if(on){a.retained();req(a.scheduled.contains(TARGET),"queued reservation lost");req(!a.persist(),"close sync stole scheduled owner");
   a.retained();req(a.persisting.isEmpty()&&a.scheduled.contains(TARGET),"competing persistence owner created");
   a.runtime.clearScheduledTargetPersistence(TARGET);req(a.defer(),"enqueue rejected release not reclaimable");
   req(a.pending.isEmpty()&&a.active.isEmpty()&&a.scheduled.isEmpty(),"fallback ownership not cleared");
  }else req(a.pending.isEmpty()&&a.active.isEmpty()&&a.scheduled.isEmpty(),"old duplicate defer not reproducible");
  var b=new Shell();b.persisting.add(TARGET);req(b.schedule()!=on,"late callback can claim close persistence owner");
  b.retained();req(!b.defer(),"active persistence displaced");
  var c=new Shell();req(c.defer(),"unscheduled fallback remains valid");req(!c.schedule(),"no prepared callback claimed");
  if(on){var d=new Shell();req(d.schedule(),"late callback claimed after close scan");req(!d.defer()&&!d.persist(),"monitor recheck missed late claim");d.retained();}
  System.out.println("P121_STAGE696_NATIVE_OWNERSHIP_CONTRACT mode="+on+" expectedOldRace="+!on+" exactOwnership=true rejectedEnqueueFallback="+on);
 }
}
