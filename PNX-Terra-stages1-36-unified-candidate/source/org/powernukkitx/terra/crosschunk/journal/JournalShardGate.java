package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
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
    private static final long MINIMUM_SHARD_HEAP_RESERVATION_BYTES = 1024L * 1024L;

    private JournalShardGate() { }

    static Lease acquire() throws IOException {
        return acquire(SHARD_HEAP_RESERVATION_BYTES);
    }

    /** Reserve according to the encoded shard's current size while holding the process-wide gate. */
    static Lease acquire(Path shardPath) throws IOException {
        return acquire(shardPath, 0L);
    }

    static Lease acquire(Path shardPath, long incomingEncodedBytes) throws IOException {
        try {
            LOCK.lockInterruptibly();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException("Interrupted while waiting for journal shard admission", interrupted);
        }
        JournalHeapBudget.Lease heapReservation = null;
        try {
            if (LOCK.getHoldCount() == 1) {
                long encodedBytes = JournalFileSystem.exists(shardPath) ? Files.size(shardPath) : 0L;
                heapReservation = JournalHeapBudget.reserve(
                        heapReservationBytes(encodedBytes, incomingEncodedBytes));
            }
            return new Lease(heapReservation);
        } catch (IOException | RuntimeException | Error failure) {
            if (heapReservation != null) heapReservation.close();
            LOCK.unlock();
            throw failure;
        }
    }

    static Lease acquireForBatch(Map<Path, Long> incomingBytesByShard) throws IOException {
        try {
            LOCK.lockInterruptibly();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException("Interrupted while waiting for journal shard admission", interrupted);
        }
        JournalHeapBudget.Lease heapReservation = null;
        try {
            if (LOCK.getHoldCount() == 1) {
                long largestProjectedShard = 0L;
                for (Map.Entry<Path, Long> entry : incomingBytesByShard.entrySet()) {
                    long currentBytes = JournalFileSystem.exists(entry.getKey())
                            ? Files.size(entry.getKey()) : 0L;
                    try {
                        largestProjectedShard = Math.max(largestProjectedShard,
                                Math.addExact(currentBytes, entry.getValue()));
                    } catch (ArithmeticException overflow) {
                        throw new IOException("Projected journal shard size overflow", overflow);
                    }
                }
                heapReservation = JournalHeapBudget.reserve(heapReservationBytes(largestProjectedShard, 0L));
            }
            return new Lease(heapReservation);
        } catch (IOException | RuntimeException | Error failure) {
            if (heapReservation != null) heapReservation.close();
            LOCK.unlock();
            throw failure;
        }
    }

    static long heapReservationBytes(long encodedBytes) throws IOException {
        return heapReservationBytes(encodedBytes, 0L);
    }

    static long heapReservationBytes(long encodedBytes, long incomingEncodedBytes) throws IOException {
        if (encodedBytes < 0L || incomingEncodedBytes < 0L)
            throw new IOException("Encoded shard sizes must be non-negative");
        long totalEncodedBytes;
        try {
            totalEncodedBytes = Math.addExact(encodedBytes, incomingEncodedBytes);
        } catch (ArithmeticException overflow) {
            throw new IOException("Encoded shard size estimate overflow", overflow);
        }
        long estimated = JournalHeapBudget.estimateWeight(totalEncodedBytes, 4L, 0L);
        return Math.min(SHARD_HEAP_RESERVATION_BYTES,
                Math.max(MINIMUM_SHARD_HEAP_RESERVATION_BYTES, estimated));
    }

    private static Lease acquire(long reservationBytes) throws IOException {
        try {
            LOCK.lockInterruptibly();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException("Interrupted while waiting for journal shard admission", interrupted);
        }
        JournalHeapBudget.Lease heapReservation = null;
        try {
            if (LOCK.getHoldCount() == 1)
                heapReservation = JournalHeapBudget.reserve(reservationBytes);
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
