import jdk.jfr.FlightRecorder;
import jdk.jfr.Recording;
import jdk.jfr.RecordingState;
import java.io.IOException;
import java.nio.file.*;
import java.time.Instant;
import java.util.concurrent.*;

/** Test-only in-process JFR snapshot. Does not modify server or generation state. */
public final class RuntimeProfileSnapshotAgent {
    private static long lastDump = Long.MIN_VALUE;
    public static void premain(String output) {
        Path directory = Path.of(output).toAbsolutePath().normalize();
        if (!Files.isDirectory(directory)) throw new IllegalArgumentException("profile output must exist");
        ScheduledExecutorService executor = Executors.newSingleThreadScheduledExecutor(r -> {
            Thread t = new Thread(r,"pnx-test-jfr-snapshot"); t.setDaemon(true); return t;
        });
        executor.scheduleWithFixedDelay(() -> snapshot(directory), 10, 1, TimeUnit.SECONDS);
    }
    private static void snapshot(Path directory) {
        Path request=directory.resolve("profile.request"), tmp=directory.resolve("profile-snapshot.tmp.jfr"), target=directory.resolve("before-stop.jfr");
        long now=System.nanoTime();
        boolean requested=Files.exists(request);
        if (!requested && lastDump!=Long.MIN_VALUE && now-lastDump<TimeUnit.SECONDS.toNanos(60)) return;
        try {
            Recording recording=FlightRecorder.getFlightRecorder().getRecordings().stream()
                .filter(r->r.getState()==RecordingState.RUNNING).findFirst().orElse(null);
            if(recording==null)return;
            Files.deleteIfExists(tmp);
            recording.dump(tmp);
            if(Files.size(tmp)<=0)throw new IOException("empty recording snapshot");
            Files.move(tmp,target,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
            lastDump=now;
            Files.writeString(directory.resolve("profile-in-process.log"),Instant.now()+" bytes="+Files.size(target)+" request="+requested+"\n",StandardOpenOption.CREATE,StandardOpenOption.APPEND);
            if(requested)Files.deleteIfExists(request);
        } catch (Exception ex) {
            try {
                Files.writeString(directory.resolve("profile-in-process.log"),Instant.now()+" FAILED: "+ex+"\n",StandardOpenOption.CREATE,StandardOpenOption.APPEND);
            } catch(IOException ignored) { System.err.println("JFR snapshot failed: "+ex); }
            // Avoid retry-log floods if a disk error prevents snapshots.
            lastDump=now;
            try{Files.deleteIfExists(request);}catch(IOException ignored){}
        }
    }
}
