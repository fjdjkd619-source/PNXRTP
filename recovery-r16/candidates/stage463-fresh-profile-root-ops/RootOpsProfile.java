import jdk.jfr.consumer.*;
import java.nio.file.*;import java.time.*;import java.util.*;
class RootOpsProfile{
 static long ns(Instant i){return Math.addExact(Math.multiplyExact(i.getEpochSecond(),1_000_000_000L),i.getNano());}
 static String method(RecordedFrame f){var m=f.getMethod();return m==null?"unknown":m.getType().getName()+"."+m.getName();}
 static String thread(RecordedEvent e){RecordedThread t=e.hasField("sampledThread")?e.getThread("sampledThread"):e.getThread();return t==null||t.getJavaName()==null?"unknown":t.getJavaName();}
 static void add(Map<String,Long> m,String k,long n){m.merge(k,n,Long::sum);}
 static final String[] classes={"PlacementJournal","JournalShardedIndex","JournalHeapBudget","JournalMaintenanceGate","CowNativeIndex","JournalDiskBudget","PackedCowObjects","P121SparseReach","CrossChunkDependencyScheduler","ExpressionFunction","ExpressionScratch","ChunkGenerationManager","ChunkFinalizationCoordinator"};
 public static void main(String[] a)throws Exception{
  long join=Long.parseLong(a[1]),motion=Long.parseLong(a[2]),end=Long.parseLong(a[3]);var total=new TreeMap<String,Long>();var data=new TreeMap<String,Map<String,Long>>();long read=0;
  try(var f=new RecordingFile(Path.of(a[0]))){while(f.hasMoreEvents()){
   var e=f.readEvent();read++;long at=ns(e.getStartTime());if(at<join||at>=end)continue;
   long n;String kind;switch(e.getEventType().getName()){
    case "jdk.ObjectAllocationSample" -> {kind="alloc_est_bytes";n=e.getLong("weight");}
    case "jdk.ExecutionSample" -> {kind="cpu_samples";n=1;}
    case "jdk.ThreadPark" -> {kind="park_ns";n=e.getDuration().toNanos();}
    case "jdk.JavaMonitorEnter" -> {kind="monitor_ns";n=e.getDuration().toNanos();}
    default -> {continue;}
   }
   String th=thread(e),group=th.contains("ComputeThreadPool")?"compute":th.equals("main")?"main":"other";
   String key=(at<motion?"join":"motion")+"/"+group+"/"+kind;add(total,key,n);var m=data.computeIfAbsent(key,k->new HashMap<>());
   var st=e.getStackTrace();if(st==null||st.getFrames().isEmpty())continue;var frames=st.getFrames();
   add(m,"top "+method(frames.get(0)),n);
   var seen=new HashSet<String>();
   for(var frame:frames){String meth=method(frame);
    for(String cl:classes)if(meth.contains("."+cl+".")&&seen.add(cl))add(m,"nearest "+cl+" "+meth.substring(meth.lastIndexOf('.'+cl+".")+1),n);
   }
   String first=null;for(var frame:frames){String meth=method(frame);if(meth.contains(".PlacementJournal.")){first=meth.substring(meth.indexOf(".PlacementJournal.")+1);break;}}
   if(first!=null)add(m,"journal-exact "+first,n);
   if(e.getEventType().getName().equals("jdk.ObjectAllocationSample")&&e.hasField("objectClass")){var c=e.getClass("objectClass");if(c!=null)add(m,"object "+c.getName(),n);}
  }}
  System.out.printf(Locale.ROOT,"ROOT_PROFILE events=%d joinSeconds=%.4f motionSeconds=%.4f%n",read,(motion-join)/1e9,(end-motion)/1e9);
  for(var en:total.entrySet()){
   System.out.println(en.getKey()+" total "+en.getValue());var m=data.get(en.getKey());
   if(en.getKey().startsWith("motion/compute/")||en.getKey().startsWith("motion/main/")){
    for(String prefix:List.of("top ","journal-exact ","nearest ","object "))m.entrySet().stream().filter(x->x.getKey().startsWith(prefix)).sorted(Map.Entry.<String,Long>comparingByValue().reversed()).limit(prefix.equals("nearest ")?25:12).forEach(x->System.out.println("  "+x.getKey()+" "+x.getValue()));
   }
  }
 }
}
