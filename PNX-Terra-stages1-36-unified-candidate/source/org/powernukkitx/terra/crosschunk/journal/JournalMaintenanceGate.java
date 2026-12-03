package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Process-wide admission gate for disk-heavy journal maintenance operations.
 *
 * The gate is deliberately JVM-local; it does not claim cross-process or filesystem-wide
 * reservation semantics. Callers must acquire it before taking a per-journal lock.
 */
final class JournalMaintenanceGate {
    private static final ReentrantLock LOCK = new ReentrantLock(true);

    private JournalMaintenanceGate() { }

    static Lease acquire() throws IOException {
        try {
            LOCK.lockInterruptibly();
            return new Lease();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException("Interrupted while waiting for journal maintenance admission", interrupted);
        }
    }

    static Lease tryAcquire() {
        return LOCK.tryLock() ? new Lease() : null;
    }

    static final class Lease implements AutoCloseable {
        private boolean closed;

        private Lease() { }

        @Override
        public void close() {
            if (closed) return;
            closed = true;
            LOCK.unlock();
        }
    }
}
