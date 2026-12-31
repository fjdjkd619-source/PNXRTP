package org.powernukkitx.terra;
import java.lang.management.ManagementFactory;
import java.lang.management.ThreadMXBean;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.LongAdder;

/** Fixture-only observational timings, never changes stages or readiness. */
final class StageTiming {
    private static final ThreadMXBean THREAD=ManagementFactory.getThreadMXBean();
    private static final boolean CPU=THREAD.isCurrentThreadCpuTimeSupported()&&THREAD.isThreadCpuTimeEnabled();
    record Stamp(long wall,long cpu){}
    static Stamp start(){return new Stamp(System.nanoTime(),CPU?THREAD.getCurrentThreadCpuTime():0);}
    private static final class Stats {
        final LongAdder runs=new LongAdder(),wall=new LongAdder(),cpu=new LongAdder();
    }
    private static final ConcurrentHashMap<String,Stats> STATS=new ConcurrentHashMap<>();
    static void end(String key,Stamp start){
        long wall=System.nanoTime()-start.wall(),cpu=CPU?THREAD.getCurrentThreadCpuTime()-start.cpu():0;
        var s=STATS.computeIfAbsent(key,k->new Stats());
        s.wall.add(wall);s.cpu.add(cpu);s.runs.increment();long count=s.runs.sum();
        if(count==1||(count&127L)==0){
            System.out.printf(java.util.Locale.ROOT,"P121_STAGE_TIMING key=%s n=%d wallMs=%.3f cpuMs=%.3f cpuSupported=%s%n",key,count,s.wall.sum()/1e6/count,s.cpu.sum()/1e6/count,CPU);
        }
    }
}
