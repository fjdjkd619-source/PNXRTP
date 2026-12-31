import jdk.jfr.consumer.*;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;
class Profile {
 static final String[] watched={"ExpressionFunction.getNoiseRaw","ExpressionNormalizer.normalize","ExpressionScratch","SeedContext","JournalHeapBudget","PlacementJournal","CowNativeIndex","P121SparseReach","CrossChunkDependencyScheduler"};
 static long ns(Instant i){return Math.addExact(Math.multiplyExact(i.getEpochSecond(),1_000_000_000L),i.getNano());}
 static String method(RecordedFrame f){var m=f.getMethod();return m==null?"unknown":m.getType().getName()+"."+m.getName();}
 static String thread(RecordedEvent e){
  RecordedThread t=e.hasField("sampledThread")?e.getThread("sampledThread"):e.getThread();
  return t==null||t.getJavaName()==null?"unknown":t.getJavaName();
 }
 static void inc(Map<String,Long> m,String k,long n){m.merge(k,n,Long::sum);}
 public static void main(String[] args)throws Exception{
  long join=Long.parseLong(args[1]),motion=Long.parseLong(args[2]),end=Long.parseLong(args[3]);var total=new TreeMap<String,Long>();var data=new TreeMap<String,Map<String,Long>>();long read=0;
  try(var f=new RecordingFile(Path.of(args[0]))){while(f.hasMoreEvents()){
   var e=f.readEvent();read++;long at=ns(e.getStartTime());if(at<join||at>=end)continue;
   String name=e.getEventType().getName(),phase=at<motion?"join":"motion";
   long n;String kind;
   switch(name){
    case "jdk.ObjectAllocationSample" -> {kind="alloc_estimated_bytes";n=e.getLong("weight");}
    case "jdk.ExecutionSample" -> {kind="cpu_samples";n=1;}
    case "jdk.ThreadPark" -> {kind="park_ns";n=e.getDuration().toNanos();}
    case "jdk.JavaMonitorEnter" -> {kind="monitor_ns";n=e.getDuration().toNanos();}
    default -> {continue;}
   }
   String th=thread(e);String group=th.contains("ComputeThreadPool")?"compute":th.equals("main")?"main":"other";
   String key=phase+"/"+group+"/"+kind;inc(total,key,n);
   var m=data.computeIfAbsent(key,k->new HashMap<>());var st=e.getStackTrace();if(st==null||st.getFrames().isEmpty()){inc(m,"top: unknown",n);continue;}
   var frames=st.getFrames();inc(m,"top: "+method(frames.get(0)),n);
   var found=new HashSet<String>();
   for(var fr:frames){String k=method(fr);for(String v:watched)if(k.contains(v)&&found.add(v))inc(m,"stack: "+v,n);}
   if(name.equals("jdk.ObjectAllocationSample")&&e.hasField("objectClass")){var c=e.getClass("objectClass");if(c!=null)inc(m,"object: "+c.getName(),n);}
  }}
  System.out.println("JFR total events "+read+" join seconds "+(motion-join)/1e9+" motion seconds "+(end-motion)/1e9);
  for(var e:total.entrySet()){
   System.out.println(e.getKey()+" total "+e.getValue());var m=data.get(e.getKey());
   m.entrySet().stream().filter(x->x.getKey().startsWith("stack:")||x.getKey().startsWith("object: [D")).sorted(Map.Entry.comparingByKey()).forEach(x->System.out.println("  "+x.getKey()+" "+x.getValue()));
   m.entrySet().stream().filter(x->!x.getKey().startsWith("stack:")).sorted(Map.Entry.<String,Long>comparingByValue().reversed()).limit(15).forEach(x->System.out.println("  "+x.getKey()+" "+x.getValue()));
  }
 }
}
