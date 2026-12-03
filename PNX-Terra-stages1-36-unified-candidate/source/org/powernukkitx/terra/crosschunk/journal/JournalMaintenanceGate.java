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
    private static final Semaphore GATE = new Semaphore(1, true);
    private static volatile Thread owner;

    private JournalMaintenanceGate() { }

    /** Test-only lock admission without a filesystem reservation. Production callers pass a path. */
    static Lease acquire() throws IOException {
        return acquireInternal(null);
    }

    static Lease acquire(Path path) throws IOException {
        return acquireInternal(path);
    }

    private static Lease acquireInternal(Path path) throws IOException {
        try {
            GATE.acquire();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException("Interrupted while waiting for journal maintenance admission", interrupted);
        }
        try {
            owner = Thread.currentThread();
            JournalDiskBudget.Lease diskReservation = path == null
                    ? null : JournalDiskBudget.reserveMaintenance(path, MAINTENANCE_RESERVATION_BYTES);
            return new Lease(diskReservation);
        } catch (IOException | RuntimeException | Error failure) {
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
        try {
            owner = Thread.currentThread();
            JournalDiskBudget.Lease diskReservation = path == null
                    ? null : JournalDiskBudget.reserveMaintenance(path, MAINTENANCE_RESERVATION_BYTES);
            return new Lease(diskReservation);
        } catch (IOException | RuntimeException | Error failure) {
            owner = null;
            GATE.release();
            throw failure;
        }
    }

    static final class Lease implements AutoCloseable {
        private final JournalDiskBudget.Lease diskReservation;
        private boolean closed;

        private Lease(JournalDiskBudget.Lease diskReservation) {
            this.diskReservation = diskReservation;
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
                if (diskReservation != null) diskReservation.close();
            } finally {
                owner = null;
                GATE.release();
            }
        }
    }
}
