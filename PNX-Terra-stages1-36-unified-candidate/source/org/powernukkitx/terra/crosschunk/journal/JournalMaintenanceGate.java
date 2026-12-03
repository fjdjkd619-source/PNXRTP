package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Path;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Process-wide admission gate for disk-heavy journal maintenance operations.
 *
 * The gate is deliberately JVM-local; it does not claim cross-process coordination.
 * Callers must acquire it before taking a per-journal lock.
 */
final class JournalMaintenanceGate {
    private static final long MAINTENANCE_RESERVATION_BYTES = 1536L * 1024L * 1024L;
    private static final ReentrantLock LOCK = new ReentrantLock(true);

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
            LOCK.lockInterruptibly();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException("Interrupted while waiting for journal maintenance admission", interrupted);
        }
        try {
            JournalDiskBudget.Lease diskReservation = path == null
                    ? null : JournalDiskBudget.reserve(path, MAINTENANCE_RESERVATION_BYTES);
            return new Lease(diskReservation);
        } catch (IOException | RuntimeException | Error failure) {
            LOCK.unlock();
            throw failure;
        }
    }

    static boolean isHeldByCurrentThread() {
        return LOCK.isHeldByCurrentThread();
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
        if (!LOCK.tryLock()) return null;
        try {
            JournalDiskBudget.Lease diskReservation = path == null
                    ? null : JournalDiskBudget.reserve(path, MAINTENANCE_RESERVATION_BYTES);
            return new Lease(diskReservation);
        } catch (IOException | RuntimeException | Error failure) {
            LOCK.unlock();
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
            closed = true;
            try {
                if (diskReservation != null) diskReservation.close();
            } finally {
                LOCK.unlock();
            }
        }
    }
}
