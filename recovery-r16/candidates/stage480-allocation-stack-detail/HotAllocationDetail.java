import jdk.jfr.consumer.*;
import java.nio.file.*;import java.util.*;import java.time.*;
class HotAllocationDetail {
 static long ns(Instant i){return Math.addExact(Math.multiplyExact(i.getEpochSecond(),1_000_000_000L),i.getNano());}
 static String method(RecordedFrame f){var m=f.getMethod();return m==null?"unknown":m.getType().getName()+"."+m.getName();}
 static String thread(RecordedEvent e){var t=e.getThread();return t==null?"unknown":t.getJavaName();}
 public static void main(String[] a)throws Exception{
  long start=Long.parseLong(a[1]),end=Long.parseLong(a[2]);var groups=new TreeMap<String,Map<String,Long>>();var total=new TreeMap<String,Long>();long events=0;
  try(var in=new RecordingFile(Path.of(a[0]))){while(in.hasMoreEvents()){
   var e=in.readEvent();if(!e.getEventType().getName().equals("jdk.ObjectAllocationSample"))continue;long time=ns(e.getStartTime());if(time<start||time>=end)continue;
   var st=e.getStackTrace();if(st==null||st.getFrames().isEmpty())continue;
   String th=thread(e);if(!th.contains("ComputeThreadPool")&&!th.equals("main"))continue;
   var f=st.getFrames();String top=method(f.getFirst());String obj=e.hasField("objectClass")?e.getClass("objectClass").getName():"unknown";
   String category=null;
   if(top.contains("Throwable.fillInStackTrace")||obj.endsWith("Exception")||obj.endsWith("Error"))category="exception";
   else if(top.contains("DirectMethodHandle.allocateInstance"))category="lambda";
   else if(top.contains("ExpressionFunction.getNoiseRaw")||obj.contains("SeedContext"))category="expression";
   else if(top.contains("BiomeChunkImpl")||obj.contains("BiomeChunkImpl"))category="biome";
   if(category==null)continue;events++;long weight=e.getLong("weight");
   String group=(th.equals("main")?"main":"compute")+"/"+category;total.merge(group,weight,Long::sum);
   List<String> stack=new ArrayList<>();for(int i=0;i<Math.min(14,f.size());i++)stack.add(method(f.get(i)));
   String key=obj+" | "+String.join(" > ",stack);groups.computeIfAbsent(group,k->new HashMap<>()).merge(key,weight,Long::sum);
  }}
  System.out.println("HOT_ALLOCATION_DETAIL events="+events);
  for(var g:groups.entrySet()){
   System.out.println("GROUP "+g.getKey()+" estimatedBytes="+total.get(g.getKey()));
   g.getValue().entrySet().stream().sorted(Map.Entry.<String,Long>comparingByValue().reversed()).limit(12).forEach(x->System.out.println(x.getValue()+" "+x.getKey()));
  }
 }
}
