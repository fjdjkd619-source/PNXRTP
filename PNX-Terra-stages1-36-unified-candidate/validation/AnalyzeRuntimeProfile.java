import jdk.jfr.consumer.*;
import java.nio.file.*;
import java.time.*;
import java.util.*;

/** Streaming summary of a diagnostic JFR; sums can overlap across threads. No production settings changed. */
public final class AnalyzeRuntimeProfile {
    private record Row(long count,long nanos,long longest,long bytes){
        Row plus(long duration,long written){return new Row(count+1,nanos+duration,Math.max(longest,duration),bytes+written);}
    }
    private static String owner(RecordedEvent event){
        var trace=event.getStackTrace();if(trace==null)return "no-stack";
        for(var f:trace.getFrames()){
            var m=f.getMethod();if(m==null)continue;String cls=m.getType().getName().replace('/','.');
            if(cls.startsWith("org.powernukkitx.terra.")||cls.startsWith("com.dfsek.terra.")
                    ||cls.startsWith("org.powernukkitx.level.")||cls.startsWith("org.iq80.leveldb."))return cls+"."+m.getName();
        }
        var frames=trace.getFrames();if(frames.isEmpty()||frames.getFirst().getMethod()==null)return "other";
        var m=frames.getFirst().getMethod();return m.getType().getName().replace('/','.')+"."+m.getName();
    }
    private static String pathGroup(RecordedEvent event,String owner){
        String p=event.hasField("path")?event.getString("path"):null;
        if(owner.contains("PlacementJournal.appendFrame"))return "wal";
        if(owner.contains("JournalShardedIndex"))return "derived_index";
        if(owner.contains("JournalEventSpool"))return "history_spool";
        if(p==null)return "unknown";
        if(p.endsWith(".wal"))return "wal";
        if(p.contains(".wal.indexes")||p.endsWith(".idx")||p.contains(".indexes/"))return "derived_index";
        if(p.contains("/worlds/")&&p.contains("/db"))return "leveldb";
        if(p.contains(".wal.scratch"))return "journal_scratch";
        return "other_file";
    }
    public static void main(String[] args)throws Exception {
        if(args.length!=3)throw new IllegalArgumentException("recording.jfr phase_start_utc phase_end_utc");
        Instant from=Instant.parse(args[1]),until=Instant.parse(args[2]);if(!from.isBefore(until))throw new IllegalArgumentException("invalid time range");
        Map<String,Row> rows=new HashMap<>();Map<String,Long> types=new TreeMap<>();Instant first=null,last=null;
        Set<String> timed=Set.of("jdk.FileForce","jdk.FileRead","jdk.FileWrite","jdk.JavaMonitorEnter","jdk.ThreadPark");
        Set<String> samples=Set.of("jdk.ExecutionSample","jdk.NativeMethodSample");
        try(var rf=new RecordingFile(Path.of(args[0]))){
            while(rf.hasMoreEvents()){
                var e=rf.readEvent();var time=e.getStartTime();if(time.isBefore(from)||time.isAfter(until))continue;
                if(first==null||time.isBefore(first))first=time;if(last==null||time.isAfter(last))last=time;
                String type=e.getEventType().getName();types.merge(type,1L,Long::sum);
                if(!timed.contains(type)&&!samples.contains(type))continue;
                String method=owner(e);long duration=timed.contains(type)?e.getDuration().toNanos():0L;
                long bytes=e.hasField("bytesWritten")?e.getLong("bytesWritten"):e.hasField("bytesRead")?e.getLong("bytesRead"):0L;
                String path=type.startsWith("jdk.File")?pathGroup(e,method):"-";
                for(String key:List.of(type+"\t"+path+"\t"+method,type+"\t"+path+"\tTOTAL"))
                    rows.compute(key,(k,v)->(v==null?new Row(0,0,0,0):v).plus(duration,bytes));
            }
        }
        if(first==null)throw new IllegalStateException("No JFR events in requested phase");
        System.out.printf("requested=%s..%s observed=%s..%s%n",from,until,first,last);
        System.out.println("event\tpath_group\tfirst_relevant_stack_frame\tcount\tsum_ms\tmax_ms\tbytes");
        rows.entrySet().stream().sorted(Comparator.<Map.Entry<String,Row>>comparingLong(e->e.getValue().nanos).reversed().thenComparing(e->-e.getValue().count).thenComparing(Map.Entry::getKey)).forEach(e->{Row r=e.getValue();System.out.printf(Locale.ROOT,"%s\t%d\t%.3f\t%.3f\t%d%n",e.getKey(),r.count,r.nanos/1e6,r.longest/1e6,r.bytes);});
        System.out.println("event_counts="+types);System.out.println("NOTE: duration sums overlap across threads; native/CPU samples are counts, not wall-time attribution.");
    }
}
