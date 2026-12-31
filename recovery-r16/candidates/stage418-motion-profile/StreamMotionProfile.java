import jdk.jfr.consumer.*;
import java.nio.file.*;
import java.time.*;
import java.util.*;
public class StreamMotionProfile {
 static final Set<String> TYPES=Set.of("jdk.ExecutionSample","jdk.NativeMethodSample","jdk.ThreadPark","jdk.JavaMonitorEnter","jdk.FileRead","jdk.FileWrite","jdk.ObjectAllocationSample","jdk.GarbageCollection");
 static final int MAX_KEYS=4096, MAX_GROUPS=256;
 static final Map<String,Map<String,Map<String,Long>>> groups=new TreeMap<>();
 static String category(String s){
  if(s==null)return "unknown";if(s.equals("main"))return s;
  if(s.contains("ComputeThreadPool"))return "compute";if(s.contains("ForkJoin"))return "forkjoin";
  String l=s.toLowerCase(Locale.ROOT);if(l.contains("completion"))return "completion";
  if(s.contains("Netty"))return "netty";if(l.contains("journal")||l.contains("wal"))return "journal";
  if(s.contains("Level"))return "level";return s.replaceAll("[- #]\\d+$","");
 }
 static void add(Map<String,Map<String,Long>> g,String kind,String name,long n){
  var m=g.computeIfAbsent(kind,k->new HashMap<>());if(!m.containsKey(name)&&m.size()>=MAX_KEYS)name="<OTHER_BOUNDED>";
  m.merge(name,n,Long::sum);
 }
 static String name(RecordedFrame f){var m=f.getMethod();return m.getType().getName()+"."+m.getName();}
 static String safe(String s){return s.replace('\t',' ').replace('\n',' ').replace('\r',' ');}
 public static void main(String[] a)throws Exception{
  if(a.length!=4)throw new IllegalArgumentException("file join motion end");
  Instant join=Instant.parse(a[1]),motion=Instant.parse(a[2]),end=Instant.parse(a[3]);
  long total=0,accepted=0;
  try(var file=new RecordingFile(Path.of(a[0]))){
   while(file.hasMoreEvents()){
    RecordedEvent e=file.readEvent();total++;String type=e.getEventType().getName();if(!TYPES.contains(type))continue;
    Instant now=e.getStartTime();if(now.isBefore(join)||now.isAfter(end))continue;
    String phase=now.isBefore(motion)?"join":"motion";String thread="unknown";
    RecordedThread t=e.hasField("sampledThread")?e.getThread("sampledThread"):e.getThread();
    if(t!=null)thread=category(t.getJavaName()!=null?t.getJavaName():t.getOSName());
    String key=phase+"|"+thread+"|"+type;
    if(!groups.containsKey(key)&&groups.size()>=MAX_GROUPS)key=phase+"|<OTHER_BOUNDED>|"+type;
    var g=groups.computeIfAbsent(key,k->new TreeMap<>());
    long weight=type.equals("jdk.ObjectAllocationSample")?e.getLong("weight"):
      type.equals("jdk.ExecutionSample")||type.equals("jdk.NativeMethodSample")?1:e.getDuration().toNanos();
    add(g,"count","events",1);add(g,"weight","total",weight);accepted++;
    RecordedStackTrace stack=e.getStackTrace();if(stack==null||stack.getFrames().isEmpty())continue;
    var frames=stack.getFrames();add(g,"leaf",name(frames.getFirst()),weight);
    var seen=new HashSet<String>();String app=null;var path=new ArrayList<String>();
    for(var f:frames){String n=name(f);if(seen.add(n))add(g,"inclusive",n,weight);
     if(app==null&&(n.startsWith("org.powernukkitx.")||n.startsWith("com.dfsek.terra.")))app=n;
     if(path.size()<10)path.add(n);
    }
    if(app!=null)add(g,"application",app,weight);
    if(type.equals("jdk.ExecutionSample")||type.equals("jdk.NativeMethodSample")||type.equals("jdk.JavaMonitorEnter"))add(g,"path",String.join(" > ",path),weight);
   }
  }
  System.out.println("TOTAL\t"+total+"\t"+accepted);
  for(var entry:groups.entrySet())for(var kind:entry.getValue().entrySet()){
   var rows=new ArrayList<>(kind.getValue().entrySet());rows.sort(Map.Entry.<String,Long>comparingByValue().reversed().thenComparing(Map.Entry.comparingByKey()));
   int n=kind.getKey().equals("path")||kind.getKey().equals("inclusive")?12:20;
   for(var r:rows.subList(0,Math.min(n,rows.size())))System.out.println("ROW\t"+safe(entry.getKey())+"\t"+kind.getKey()+"\t"+safe(r.getKey())+"\t"+r.getValue());
  }
 }
}
