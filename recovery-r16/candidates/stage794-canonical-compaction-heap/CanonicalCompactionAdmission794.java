package org.powernukkitx.terra.crosschunk.journal;

import com.sun.management.HotSpotDiagnosticMXBean;
import java.io.IOException;
import java.lang.management.ManagementFactory;
import java.nio.file.Path;

/**
 * Optional bounded heap envelope for the existing verified canonical checkpoint writer only.
 * Never changes the checkpoint format, the CRC/decode/validation path, or disk admission.
 */
final class CanonicalCompactionAdmission794 {
    static final boolean ENABLED = Boolean.getBoolean("pnxterra.stage794.canonicalHeap");
    static final long MIB = 1024L * 1024L;
    static final long ORIGINAL = 1060L * MIB;
    static final long FIXED = 64L * MIB;
    static final long EXPANSION = 64L;
    static final int MAX_FRAME = 64 * 1024 * 1024;
    private static final boolean SMALL_OBJECT_ALIGNMENT = supportedAlignment();

    private CanonicalCompactionAdmission794() {}

    private static boolean supportedAlignment() {
        try {
            var bean = ManagementFactory.getPlatformMXBean(HotSpotDiagnosticMXBean.class);
            if (bean == null) return false;
            int alignment = Integer.parseInt(bean.getVMOption("ObjectAlignmentInBytes").getValue());
            return alignment >= 8 && alignment <= 16;
        } catch (RuntimeException | LinkageError unavailable) {
            return false; // unknown VM layout: preserve the old full envelope
        }
    }

    /** Called only after original payload write, flush, and eventCount update succeeded. */
    static int recordMax(int previous, int length) {
        return ENABLED ? Math.max(previous, length) : previous;
    }

    /** Additional fail-closed check before readNBytes, never replaces CRC or semantic decode. */
    static void requireTrackedFrame(int maximum, int length) throws IOException {
        if (ENABLED && (length <= 0 || maximum <= 0 || maximum > MAX_FRAME || length > maximum))
            throw new IOException("Event spool length exceeds tracked committed-record maximum");
    }

    /**
     * Conservative single-record live-set bound: 64x encoded bytes plus 64 MiB.
     * The fixed component covers malformed count allocations even before EOF detection,
     * encoder/decoder buffers, digest/marker/stream and non-retaining inventory traversal.
     * See README arithmetic. For larger frames/unknown VM geometry keep the prior cap.
     */
    static long canonicalBytes(int maximum, int eventCount) throws IOException {
        if (maximum < 0 || maximum > MAX_FRAME || eventCount < 0
                || ((eventCount == 0) != (maximum == 0)))
            throw new IOException("Canonical checkpoint has no valid tracked record envelope");
        if (!SMALL_OBJECT_ALIGNMENT) return ORIGINAL;
        return Math.min(ORIGINAL, JournalHeapBudget.estimateWeight(maximum, EXPANSION, FIXED));
    }

    // Existing gate acquisitions in default-off mode are exact. Enabled mode owns the
    // same semaphore first, without reserving heap until the original journal predicate is
    // observed under its lock. An already-owned journal lock still takes only tryAcquire.
    static JournalMaintenanceGate.Lease tryAcquire(Path path) throws IOException {
        return ENABLED ? JournalMaintenanceGate.stage794TryAcquireLockOnly(null) : JournalMaintenanceGate.tryAcquire(path);
    }

    static JournalMaintenanceGate.Lease acquire(Path path) throws IOException {
        return ENABLED ? JournalMaintenanceGate.acquireForRecovery() : JournalMaintenanceGate.acquire(path);
    }

    // Existing exclusive-owner reserve method reserves the original 1536 MiB disk
    // maintenance envelope, then the requested heap. On failure it releases disk.
    // The original compact finally releases the gate/lock; resource refusal before
    // any compaction write retains old non-latching semantics. Busy gate is unchanged.
    private static final class PreAdmissionRefused extends IOException {
        private PreAdmissionRefused(IOException cause) { super(cause.getMessage(), cause); }
    }

    private static void reservePreIo(JournalMaintenanceGate.Lease lease, Path path,
                                     long bytes) throws IOException {
        try {
            lease.reserveForRecovery(path, bytes);
        } catch (IOException refusal) {
            // The old gate acquired disk/heap before compact's permanent failure catch.
            // Retain that classification when acquisition moves under the journal lock.
            throw new PreAdmissionRefused(refusal);
        }
    }

    static boolean shouldLatch(boolean automatic, IOException failure) {
        return automatic && !(failure instanceof PreAdmissionRefused);
    }

    static void reserveCanonical(JournalMaintenanceGate.Lease lease, Path path,
                                 int maximum, int eventCount) throws IOException {
        if (!ENABLED) return;
        long bytes = canonicalBytes(maximum, eventCount);
        reservePreIo(lease, path, bytes);
        System.getLogger(CanonicalCompactionAdmission794.class.getName()).log(
                System.Logger.Level.INFO,
                "P121_STAGE794_CANONICAL_ADMITTED events={0} maximum={1} heapBytes={2}",
                eventCount, maximum, bytes);
    }

    static void reserveLegacy(JournalMaintenanceGate.Lease lease, Path path) throws IOException {
        if (!ENABLED) return;
        reservePreIo(lease, path, ORIGINAL);
        System.getLogger(CanonicalCompactionAdmission794.class.getName()).log(
                System.Logger.Level.INFO, "P121_STAGE794_LEGACY_ADMITTED heapBytes={0}", ORIGINAL);
    }
}
