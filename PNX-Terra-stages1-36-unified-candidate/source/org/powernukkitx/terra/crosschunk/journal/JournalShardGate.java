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

    private JournalShardGate() { }

    static Lease acquire() throws IOException {
        try {
            LOCK.lockInterruptibly();
            return new Lease();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException("Interrupted while waiting for journal shard admission", interrupted);
        }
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
