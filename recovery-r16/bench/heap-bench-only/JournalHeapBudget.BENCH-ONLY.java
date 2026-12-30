package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.lang.management.ManagementFactory;
import java.lang.management.MemoryUsage;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * JVM-wide weighted admission for temporary journal heap pressure.
 *
 * The budget is derived from the effective JVM maximum heap and, when exposed by the runtime,
 * the Linux cgroup memory limit/current usage. A configurable non-journal free-memory floor is
 * retained for PNX/Terra live-set growth, native/direct memory, thread stacks and GC headroom.
 * This is process-local admission, not a substitute for target-JDK profiling.
 */
final class JournalHeapBudget {
    private static final long MIB = 1024L * 1024L;
    private static final long DEFAULT_MINIMUM_FLOOR = 256L * MIB;
    private static final String FLOOR_PROPERTY = "pnxterra.journal.heap.nonJournalFloorBytes";
    private static final String TEST_HEAP_ONLY_PROPERTY = "pnxterra.journal.heap.testOnlyAllowHeapOnly";
    private static final Object MONITOR = new Object();
    private static final Object RECLAIM_MONITOR = new Object();
    private static long activeReservations;

    private JournalHeapBudget() { }

    static Lease reserve(long estimatedBytes) throws IOException {
        if (estimatedBytes < 0L)
            throw new IOException("Journal heap reservation must be non-negative");
        IOException firstDenial;
        synchronized (MONITOR) {
            Lease admitted = tryReserveUnsafe(estimatedBytes);
            if (admitted != null) return admitted;
            long available = availableBeforeReservations();
            long remaining = Math.max(0L, available - activeReservations);
            firstDenial = admissionDenied(estimatedBytes, remaining);
        }

        // Allocation pressure may be transient (for example, during population bursts). A
        // single serialized reclamation attempt keeps the admission floor intact and avoids
        // turning reclaimable garbage into a failed, partially staged generation transaction.
        synchronized (RECLAIM_MONITOR) {
            synchronized (MONITOR) {
                Lease admitted = tryReserveUnsafe(estimatedBytes);
                if (admitted != null) return admitted;
                long available = availableBeforeReservations();
                if (available - activeReservations >= estimatedBytes) {
                    throw admissionDenied(estimatedBytes, Math.max(0L, available - activeReservations));
                }
            }
            System.gc();
            synchronized (MONITOR) {
                Lease admitted = tryReserveUnsafe(estimatedBytes);
                if (admitted != null) return admitted;
                long available = availableBeforeReservations();
                throw admissionDenied(estimatedBytes, Math.max(0L, available - activeReservations), firstDenial);
            }
        }
    }

    private static Lease tryReserveUnsafe(long estimatedBytes) throws IOException {
        long available = availableBeforeReservations();
        if (activeReservations > available || estimatedBytes > available - activeReservations) return null;
        try {
            activeReservations = Math.addExact(activeReservations, estimatedBytes);
        } catch (ArithmeticException overflow) {
            throw new IOException("Journal heap reservation accounting overflow", overflow);
        }
        return new Lease(estimatedBytes);
    }

    private static IOException admissionDenied(long requested, long available) {
        return new IOException("Process-wide journal heap admission denied (requested="
                + requested + ", available=" + available + ")");
    }

    private static IOException admissionDenied(long requested, long available, IOException previous) {
        IOException failure = admissionDenied(requested, available);
        failure.addSuppressed(previous);
        return failure;
    }

    static long estimateWeight(long encodedBytes, long expansionMultiplier, long fixedOverhead)
            throws IOException {
        if (encodedBytes < 0L || expansionMultiplier < 1L || fixedOverhead < 0L)
            throw new IOException("Invalid journal heap weight inputs");
        try {
            return Math.addExact(Math.multiplyExact(encodedBytes, expansionMultiplier), fixedOverhead);
        } catch (ArithmeticException overflow) {
            throw new IOException("Journal heap weight estimate overflow", overflow);
        }
    }

    static long availableBytesForTest() throws IOException {
        synchronized (MONITOR) {
            long available = availableBeforeReservations();
            return Math.max(0L, available - activeReservations);
        }
    }

    static long reservedBytesForTest() {
        synchronized (MONITOR) {
            return activeReservations;
        }
    }

    private static long availableBeforeReservations() throws IOException {
        Runtime runtime = Runtime.getRuntime();
        MemoryUsage heapUsage = ManagementFactory.getMemoryMXBean().getHeapMemoryUsage();
        long maximumHeap = heapUsage.getMax() > 0L ? heapUsage.getMax() : runtime.maxMemory();
        long usedHeap = heapUsage.getUsed();
        if (maximumHeap <= 0L || usedHeap < 0L)
            throw new IOException("Effective JVM maximum heap is unavailable");

        long heapAvailable = maximumHeap > usedHeap ? maximumHeap - usedHeap : 0L;
        Long cgroupAvailable = cgroupAvailableBytes();
        long rawAvailable = cgroupAvailable == null
                ? heapAvailable : Math.min(heapAvailable, cgroupAvailable);
        long floor = nonJournalFloor(maximumHeap);
        return rawAvailable > floor ? rawAvailable - floor : 0L;
    }

    private static long nonJournalFloor(long maximumHeap) throws IOException {
        String configured = System.getProperty(FLOOR_PROPERTY);
        if (configured == null || configured.isBlank())
            return Math.max(DEFAULT_MINIMUM_FLOOR, maximumHeap / 3L);
        try {
            long floor = Long.parseLong(configured.trim());
            if (floor < 0L)
                throw new IOException("Configured non-journal heap floor must be non-negative");
            return floor;
        } catch (NumberFormatException invalid) {
            throw new IOException("Invalid " + FLOOR_PROPERTY + " value", invalid);
        }
    }

    // procfs reports zero and sysfs often reports a page for a few bytes of text.
    // Read through EOF on every admission, including short reads. No quota is cached.
    private static String readControl(Path path) throws IOException {
        byte[] bytes = new byte[128];
        int used = 0;
        try (var input = Files.newInputStream(path)) {
            while (true) {
                if (used == bytes.length) {
                    if (used >= 65536) throw new IOException("Oversized cgroup control: " + path);
                    bytes = java.util.Arrays.copyOf(bytes, used * 2);
                }
                int n = input.read(bytes, used, bytes.length - used);
                if (n < 0) break;
                if (n == 0) throw new IOException("Stalled cgroup read: " + path);
                used += n;
            }
        }
        return StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes, 0, used)).toString();
    }

    /**
     * Returns null when no cgroup memory limit is exposed. A partially readable cgroup
     * interface is an error, not permission to assume unlimited container memory.
     */
    private static Long cgroupAvailableBytes() throws IOException {
        // ISOLATED BENCH BUILD ONLY: this worker exposes no memory accounting.
        // No production source or jar is changed; explicit test flag required.
        if (Boolean.getBoolean(TEST_HEAP_ONLY_PROPERTY)) return null;
        Path root = Path.of("/sys/fs/cgroup");
        if (Files.exists(root.resolve("cgroup.controllers"))) {
            for (String line : readControl(Path.of("/proc/self/cgroup")).split("\n")) {
                if (line.startsWith("0::/")) return v2AvailableBytes(root, line.substring(4));
            }
            throw new IOException("Missing cgroup v2 process membership");
        }

        Path v1Limit = Path.of("/sys/fs/cgroup/memory/memory.limit_in_bytes");
        Path v1Current = Path.of("/sys/fs/cgroup/memory/memory.usage_in_bytes");
        boolean v1Present = Files.exists(v1Limit) || Files.exists(v1Current);
        if (v1Present) {
            if (!Files.isRegularFile(v1Limit) || !Files.isRegularFile(v1Current))
                throw new IOException("cgroup v1 memory limit/current pair is incomplete");
            long limit = parseCgroupBytes(readControl(v1Limit), "cgroup v1 limit");
            long current = parseCgroupBytes(readControl(v1Current), "cgroup v1 current");
            if (limit >= (1L << 60)) return null;
            return limit > current ? limit - current : 0L;
        }
        if (Boolean.getBoolean(TEST_HEAP_ONLY_PROPERTY)) return null;
        throw new IOException("Container cgroup memory limit/current interface is unavailable");
    }

    // A delegated child can have a finite quota while its mount root reports "max".
    // Each ancestor's usage includes siblings, so compare headroom at the same level.
    static Long v2AvailableBytes(Path root, String membership) throws IOException {
        Path group = root.resolve(membership).normalize();
        if (!group.startsWith(root)) throw new IOException("Invalid cgroup v2 membership");
        Long available = null;
        boolean found = false;
        for (; group.startsWith(root); group = group.getParent()) {
            Path limitPath = group.resolve("memory.max");
            Path currentPath = group.resolve("memory.current");
            if (Files.notExists(limitPath) && Files.notExists(currentPath)) continue;
            String limitText = readControl(limitPath).trim();
            long current = parseCgroupBytes(readControl(currentPath), "cgroup v2 current");
            found = true;
            if ("max".equals(limitText)) continue;
            long limit = parseCgroupBytes(limitText, "cgroup v2 limit");
            long remaining = limit > current ? limit - current : 0L;
            if (available == null || available > remaining) available = remaining;
        }
        if (!found) throw new IOException("Missing cgroup v2 memory accounting");
        return available;
    }

    private static long parseCgroupBytes(String value, String label) throws IOException {
        try {
            long parsed = Long.parseLong(value.trim());
            if (parsed < 0L) throw new IOException(label + " is negative");
            return parsed;
        } catch (NumberFormatException invalid) {
            throw new IOException("Invalid " + label + " value", invalid);
        }
    }

    /** Test isolation; production code must never reset live reservations. */
    static void resetForTest() {
        synchronized (MONITOR) {
            activeReservations = 0L;
        }
    }

    static final class Lease implements AutoCloseable {
        private final long bytes;
        private boolean closed;

        private Lease(long bytes) {
            this.bytes = bytes;
        }

        @Override
        public void close() {
            synchronized (MONITOR) {
                if (closed) return;
                closed = true;
                activeReservations = Math.max(0L, activeReservations - bytes);
            }
        }
    }
}
