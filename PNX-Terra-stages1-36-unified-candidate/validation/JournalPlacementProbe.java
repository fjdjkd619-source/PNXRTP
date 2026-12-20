import org.powernukkitx.terra.crosschunk.journal.*;
import java.util.*;
import java.nio.file.*;
import java.lang.management.ManagementFactory;

/** Single-source microbenchmark. Run in an empty directory on the journal filesystem. */
public class JournalPlacementProbe {
    public static void main(String[] args) throws Exception {
        Path wal = Files.createDirectory(Path.of(args[0])).resolve("probe.wal");
        var cpu = ManagementFactory.getPlatformMXBean(com.sun.management.OperatingSystemMXBean.class);
        var threads = ManagementFactory.getPlatformMXBean(com.sun.management.ThreadMXBean.class);
        var pos = new ChunkPos(0,0);
        try (var journal = new PlacementJournal(wal)) {
            journal.appendAnchorStarted("world", pos);
            long start = System.nanoTime(), cpuStart = cpu.getProcessCpuTime();
            long allocated = threads.getCurrentThreadAllocatedBytes();
            for (int i=0; i<256; i++) {
                int x=i%16, z=i/16;
                var key = new PlacementKey("world",1234L,pos,"floor","stone",x,64,z,0,0);
                var record = new PlacementRecord(key,List.of(new BlockWrite(x,64,z,0,new byte[]{1,2,3})));
                if (journal.appendPlacement(record)!=i+2) throw new AssertionError(i);
            }
            System.out.printf("256 placements wallMs=%d cpuMs=%d allocatedBytes=%d walBytes=%d%n",
                    (System.nanoTime()-start)/1000000, (cpu.getProcessCpuTime()-cpuStart)/1000000,
                    threads.getCurrentThreadAllocatedBytes()-allocated, Files.size(wal));
        }
        System.out.println(Files.readAllLines(Path.of("/proc/self/status")).stream().filter(line -> line.startsWith("VmHWM:")).findFirst().orElse(""));
    }
}
