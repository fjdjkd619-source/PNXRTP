package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Path;
import java.util.concurrent.Semaphore;

/**
 * Process-wide admission gate for disk-heavy journal maintenance operations.
 *
 * The gate is deliberately JVM-local; it does not claim cross-process coordination.
 * Callers must acquire it before taking a per-journal lock.
 */
final class JournalMaintenanceGate {
    private static final long MAINTENANCE_RESERVATION_BYTES = 1536L * 1024L * 1024L;
    // Source-derived compaction/recovery live-set envelope; exact target-JDK calibration is
    // retained as a Stage 10 runtime acceptance item.
    private static final long MAINTENANCE_HEAP_RESERVATION_BYTES = 1060L * 1024L * 1024L;
    // Opening an empty WAL creates buffers and an empty index, with no records to decode.
    private static final long EMPTY_OPEN_HEAP_BYTES = 16L * 1024L * 1024L;
    private static final Semaphore GATE = new Semaphore(1, true);
    private static volatile Thread owner;

    private JournalMaintenanceGate() { }

    /** Test-only lock admission without a filesystem reservation. Production callers pass a path. */
    static Lease acquire() throws IOException {
        return acquireInternal(null, 0L);
    }

    static Lease acquire(Path path) throws IOException {
        return acquireInternal(path, MAINTENANCE_HEAP_RESERVATION_BYTES);
    }

    static Lease acquireEmptyOpen(Path path) throws IOException {
        return acquireInternal(path, EMPTY_OPEN_HEAP_BYTES);
    }

    private static Lease acquireInternal(Path path, long heapBytes) throws IOException {
        try {
            GATE.acquire();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException("Interrupted while waiting for journal maintenance admission", interrupted);
        }
        JournalDiskBudget.Lease diskReservation = null;
        JournalHeapBudget.Lease heapReservation = null;
        try {
            owner = Thread.currentThread();
            diskReservation = path == null
                    ? null : JournalDiskBudget.reserveMaintenance(path, MAINTENANCE_RESERVATION_BYTES);
            heapReservation = path == null
                    ? null : JournalHeapBudget.reserve(heapBytes);
            return new Lease(diskReservation, heapReservation);
        } catch (IOException | RuntimeException | Error failure) {
            if (heapReservation != null) heapReservation.close();
            if (diskReservation != null) diskReservation.close();
            owner = null;
            GATE.release();
            throw failure;
        }
    }

    static boolean isHeldByCurrentThread() {
        return owner == Thread.currentThread();
    }

    /** Test-only nonblocking lock admission without a filesystem reservation. */
    static Lease tryAcquire() {
        try {
            return tryAcquireInternal(null);
        } catch (IOException impossible) {
            throw new IllegalStateException("Unexpected I/O failure for synchronization-only admission", impossible);
        }
    }

    static Lease tryAcquire(Path path) throws IOException {
        return tryAcquireInternal(path);
    }

    private static Lease tryAcquireInternal(Path path) throws IOException {
        if (!GATE.tryAcquire()) return null;
        JournalDiskBudget.Lease diskReservation = null;
        JournalHeapBudget.Lease heapReservation = null;
        try {
            owner = Thread.currentThread();
            diskReservation = path == null
                    ? null : JournalDiskBudget.reserveMaintenance(path, MAINTENANCE_RESERVATION_BYTES);
            heapReservation = JournalHeapBudget.reserve(MAINTENANCE_HEAP_RESERVATION_BYTES);
            return new Lease(diskReservation, heapReservation);
        } catch (IOException | RuntimeException | Error failure) {
            if (heapReservation != null) heapReservation.close();
            if (diskReservation != null) diskReservation.close();
            owner = null;
            GATE.release();
            throw failure;
        }
    }

    static final class Lease implements AutoCloseable {
        private final JournalDiskBudget.Lease diskReservation;
        private final JournalHeapBudget.Lease heapReservation;
        private boolean closed;

        private Lease(JournalDiskBudget.Lease diskReservation, JournalHeapBudget.Lease heapReservation) {
            this.diskReservation = diskReservation;
            this.heapReservation = heapReservation;
        }

        /** Retain the reserved bytes if a failed operation may have left unaccounted files. */
        void retainDiskReservation() {
            if (diskReservation != null) diskReservation.retain();
        }

        @Override
        public void close() {
            if (closed) return;
            if (owner != Thread.currentThread())
                throw new IllegalMonitorStateException("Journal maintenance lease must be closed by its owner");
            closed = true;
            try {
                if (heapReservation != null) heapReservation.close();
                if (diskReservation != null) diskReservation.close();
            } finally {
                owner = null;
                GATE.release();
            }
        }
    }
}
