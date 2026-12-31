import jdk.jfr.consumer.*;
import java.nio.file.*;
import java.util.*;
public class ProfileOrigins {
 static void add(Map<String,Long> m,String k,long v){m.merge(k,v,Long::sum);}
 static void top(String title,Map<String,Long> m,int limit){System.out.println(title);m.entrySet().stream().sorted(Map.Entry.<String,Long>comparingByValue().reversed()).limit(limit).forEach(e->System.out.println(e.getValue()+" | "+e.getKey()));}
 static String name(RecordedThread t){if(t==null)return "?";String n=t.getJavaName();if(n==null)n=t.getOSName();if(n==null)return "?";return n.startsWith("ComputeThreadPool")?"compute":n;}
 static List<String> frames(RecordedEvent e){var result=new ArrayList<String>();var t=e.getStackTrace();if(t!=null)for(var f:t.getFrames()){var m=f.getMethod();result.add(m==null?"?":m.getType().getName()+"."+m.getName());}return result;}
 static String join(List<String> f,int limit){return String.join(" <- ",f.subList(0,Math.min(limit,f.size())));}
 static boolean app(String f){return f.startsWith("org.powernukkitx.")||f.startsWith("com.dfsek.")||f.startsWith("org.iq80.")||f.startsWith("org.cloudburst.")||f.startsWith("com.github.benmanes.");}
 public static void main(String[] args)throws Exception{
  Map<String,Long> events=new HashMap<>(),exec=new HashMap<>(),incl=new HashMap<>(),alloc=new HashMap<>(),classes=new HashMap<>(),wait=new HashMap<>(),threads=new HashMap<>();
  try(var input=new RecordingFile(Path.of(args[0]))){while(input.hasMoreEvents()){
   var e=input.readEvent();String t=e.getEventType().getName();add(events,t,1);
   if(t.equals("jdk.ExecutionSample")){
    String n=name(e.getThread("sampledThread"));add(threads,n,1);if(!n.equals("compute")&&!n.equals("main"))continue;
    var f=frames(e);if(!f.isEmpty())add(exec,n+" "+f.getFirst(),1);for(String x:new HashSet<>(f))add(incl,n+" "+x,1);
   }else if(t.equals("jdk.ObjectAllocationSample")){
    var c=e.getClass("objectClass");String cl=c==null?"?":c.getName(),n=name(e.getThread());long weight=e.getLong("weight");
    var f=frames(e);String pathway=join(f,6);int i=0;while(i<f.size()&&!app(f.get(i)))i++;
    if(i>=6&&i<f.size())pathway+=" <- "+join(f.subList(i,f.size()),4);
    add(classes,n+" "+cl,weight);add(alloc,n+" "+cl+" | "+pathway,weight);
   }else if(t.equals("jdk.ThreadPark")||t.equals("jdk.JavaMonitorEnter")){
    String n=name(e.getThread());if(n.equals("compute")||n.equals("main"))add(wait,n+" "+t+" "+join(frames(e),12),e.getDuration().toNanos());
   }
  }}
  if(threads.getOrDefault("compute",0L)==0||alloc.isEmpty()||wait.isEmpty())throw new AssertionError("missing real profile");
  top("P121_STREAM_PROFILE_EXEC_THREADS",threads,20);top("P121_STREAM_PROFILE_EXEC_LEAF",exec,35);top("P121_STREAM_PROFILE_EXEC_INCLUSIVE",incl,60);
  top("P121_STREAM_PROFILE_ALLOC_THREAD_CLASS_WEIGHT_NOT_RSS",classes,35);top("P121_STREAM_PROFILE_ALLOC_ORIGIN_WEIGHT_NOT_RSS",alloc,50);
  top("P121_STREAM_PROFILE_WAIT_NANOSECONDS",wait,35);top("P121_STREAM_PROFILE_EVENTS",events,25);
 }
}
