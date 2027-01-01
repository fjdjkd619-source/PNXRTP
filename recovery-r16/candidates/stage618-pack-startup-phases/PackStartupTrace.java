package org.powernukkitx.terra;

import java.lang.management.ManagementFactory;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Diagnostic only. Timings use monotonic wall and owner CPU clocks. Optional
 * owner snapshots (25 ms) are restricted to startup, bounded, and never used
 * for admission, generation, attestation, or a cache. No phase is skipped.
 */
final class PackStartupTrace implements AutoCloseable {
    private static final boolean TIMING = Boolean.getBoolean("pnxterra.fixture.packStartupTiming");
    private static final boolean SAMPLING = Boolean.getBoolean("pnxterra.fixture.packStartupSampling");
    private static final int LIMIT = 1024, FRAME_LIMIT = 40;
    private static final long SAMPLE_MS = 25L;
    private record Row(String phase, long wallNs, long cpuNs) {}
    private record StackKey(String phase, String stack) {}
    private final String scope;
    private final Thread owner;
    private final boolean instrumented, sample;
    private final List<Row> rows = new ArrayList<>();
    private final Map<StackKey, Integer> stacks = new HashMap<>();
    private volatile String phase;
    private volatile boolean stopping;
    private Thread sampler;
    private long started, cpuStarted;
    private int captured, discarded;
    private volatile String samplingError = "none";

    PackStartupTrace(String scope, boolean withSampling) {
        this.scope = scope;
        this.instrumented = TIMING;
        this.sample = instrumented && withSampling && SAMPLING;
        this.owner = Thread.currentThread();
        if (sample) {
            try {
                sampler = new Thread(this::sampleOwner, "PNX-Pack-Startup-Observation");
                sampler.setDaemon(true);
                sampler.start();
            } catch (RuntimeException ex) {
                samplingError = ex.getClass().getName();
                sampler = null;
            }
        }
    }

    private static long cpu() {
        try {
            var bean = ManagementFactory.getThreadMXBean();
            if (bean.isThreadCpuTimeSupported() && bean.isThreadCpuTimeEnabled())
                return bean.getCurrentThreadCpuTime();
        } catch (RuntimeException unavailable) {
            // CPU timing unavailable on this VM, wall clock remains valid.
        }
        return -1L;
    }

    void mark(String next) {
        if (!instrumented) return;
        String old = phase;
        phase = null;
        long now = System.nanoTime(), onCpu = cpu();
        if (old != null)
            rows.add(new Row(old, now - started, cpuStarted < 0 || onCpu < 0 ? -1 : onCpu - cpuStarted));
        created(next);
    }
    private void created(String next) {
        started = System.nanoTime();
        cpuStarted = cpu();
        phase = next;
    }

    private void sampleOwner() {
        try {
            while (!stopping && captured + discarded < LIMIT) {
                try { Thread.sleep(SAMPLE_MS); }
                catch (InterruptedException stopped) { break; }
                String label = phase;
                if (stopping) break;
                if (label == null) { discarded++; continue; }
                StackTraceElement[] snapshot = owner.getStackTrace();
                if (phase != label || stopping || snapshot.length == 0) { discarded++; continue; }
                StringBuilder key = new StringBuilder();
                for (int i = 0; i < Math.min(FRAME_LIMIT, snapshot.length); i++) {
                    if (i > 0) key.append('>');
                    StackTraceElement frame = snapshot[i];
                    key.append(frame.getClassName()).append('#').append(frame.getMethodName());
                }
                stacks.merge(new StackKey(label, key.toString()), 1, Integer::sum);
                captured++;
            }
        } catch (RuntimeException ex) {
            samplingError = ex.getClass().getName();
        }
    }

    private static void emit(String line) {
        // A single write per complete line prevents interleaved diagnostic rows.
        byte[] record = (line + '\n').getBytes(StandardCharsets.UTF_8);
        System.err.write(record, 0, record.length);
    }

    @Override public void close() {
        if (!instrumented) return;
        // Never allow a diagnostic failure to alter platform load behaviour.
        try {
            mark(null);
            stopping = true;
            if (sampler != null) {
                sampler.interrupt();
                try { sampler.join(500L); }
                catch (InterruptedException interrupted) {
                    Thread.currentThread().interrupt();
                    samplingError = "owner-interrupted";
                }
            }
            boolean finished = sampler == null || !sampler.isAlive();
            for (Row row : rows)
                emit("P121_PACK_BOOT_PHASE scope=" + scope + " phase=" + row.phase()
                        + " wallNs=" + row.wallNs() + " cpuNs=" + row.cpuNs());
            if (!finished) samplingError = "sampler-did-not-stop";
            if (finished && sample) {
                // All samples are bounded by LIMIT; emit exact grouped stacks
                // sorted by phase, descending count, then lexicographic stack.
                stacks.entrySet().stream().sorted((a,b) -> {
                    int order = a.getKey().phase().compareTo(b.getKey().phase());
                    if (order != 0) return order;
                    order = Integer.compare(b.getValue(), a.getValue());
                    return order != 0 ? order : a.getKey().stack().compareTo(b.getKey().stack());
                }).forEach(entry -> emit("P121_PACK_BOOT_STACK scope=" + scope + " phase="
                        + entry.getKey().phase() + " count=" + entry.getValue() + " stack=" + entry.getKey().stack()));
            }
            emit("P121_PACK_BOOT_SAMPLER scope=" + scope + " enabled=" + sample + " captured="
                    + (finished ? captured : -1) + " discarded=" + (finished ? discarded : -1)
                    + " error=" + samplingError);
        } catch (RuntimeException error) {
            emit("P121_PACK_BOOT_TRACE_ERROR scope=" + scope + " kind=" + error.getClass().getName());
        }
    }
}
