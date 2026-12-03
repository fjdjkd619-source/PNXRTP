package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Process-wide admission gate for shard reads, materialization and publication.
 *
 * This serializes the largest per-index heap operations across journal instances.
 * It is deliberately separate from JournalMaintenanceGate to preserve lock ordering:
 * shard operations may be called while a PlacementJournal lock is already held.
 */
final class JournalShardGate {
    private static final ReentrantLock LOCK = new ReentrantLock(true);
    // Covers the 80-MiB encoded shard cap plus decoded map/value copies and tree overhead.
    private static final long SHARD_HEAP_RESERVATION_BYTES = 320L * 1024L * 1024L;

    private JournalShardGate() { }

    static Lease acquire() throws IOException {
        try {
            LOCK.lockInterruptibly();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException("Interrupted while waiting for journal shard admission", interrupted);
        }
        JournalHeapBudget.Lease heapReservation = null;
        try {
            if (LOCK.getHoldCount() == 1)
                heapReservation = JournalHeapBudget.reserve(SHARD_HEAP_RESERVATION_BYTES);
            return new Lease(heapReservation);
        } catch (IOException | RuntimeException | Error failure) {
            if (heapReservation != null) heapReservation.close();
            LOCK.unlock();
            throw failure;
        }
    }

    static final class Lease implements AutoCloseable {
        private final JournalHeapBudget.Lease heapReservation;
        private boolean closed;

        private Lease(JournalHeapBudget.Lease heapReservation) {
            this.heapReservation = heapReservation;
        }

        @Override
        public void close() {
            if (closed) return;
            closed = true;
            try {
                if (heapReservation != null) heapReservation.close();
            } finally {
                LOCK.unlock();
            }
        }
    }
}
