package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.FileStore;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;

/**
 * Process-local reservations for transient journal disk writes.
 *
 * Store keys intentionally use FileStore name/type so alternate paths to the same mounted
 * store share a reservation bucket. Distinct stores with identical names/types may be
 * conservatively combined; this can reduce utilization but cannot create extra capacity.
 * This is not cross-process coordination or a committed-journal quota.
 */
final class JournalDiskBudget {
    private static final long GIB = 1024L * 1024L * 1024L;
    private static final long MINIMUM_SAFETY_RESERVE = 2L * GIB;
    private static final Object MONITOR = new Object();
    private static final Map<StoreKey, Long> RESERVED_BYTES = new HashMap<>();

    private JournalDiskBudget() { }

    static Lease reserve(Path path, long bytes) throws IOException {
        Objects.requireNonNull(path, "path");
        if (bytes < 0) throw new IOException("Journal disk reservation must be non-negative");

        FileStore store = findFileStore(path, Files::getFileStore);
        long capacity = store.getTotalSpace();
        long usable = store.getUsableSpace();
        if (capacity <= 0 || usable < 0)
            throw new IOException("Journal FileStore capacity/usable-space query is unavailable");

        long safetyReserve = Math.max(MINIMUM_SAFETY_RESERVE, capacity / 5L);
        if (usable < safetyReserve)
            throw new IOException("Journal FileStore safety reserve is already exhausted");

        StoreKey key = new StoreKey(String.valueOf(store.name()), String.valueOf(store.type()));
        synchronized (MONITOR) {
            long active = RESERVED_BYTES.getOrDefault(key, 0L);
            long available = usable - safetyReserve;
            if (active > available || bytes > available - active)
                throw new IOException("Journal FileStore transient disk reservation denied");
            final long updated;
            try {
                updated = Math.addExact(active, bytes);
            } catch (ArithmeticException overflow) {
                throw new IOException("Journal FileStore reservation accounting overflow", overflow);
            }
            RESERVED_BYTES.put(key, updated);
        }
        return new Lease(key, bytes);
    }


    /**
     * Resolves the FileStore for a path that may not yet exist. Only a positively identified
     * missing path permits walking to its parent; access/provider/I/O uncertainty fails closed.
     */
    static FileStore findFileStore(Path path, FileStoreLookup lookup) throws IOException {
        Objects.requireNonNull(path, "path");
        Objects.requireNonNull(lookup, "lookup");
        Path candidate = path.toAbsolutePath().normalize();
        while (candidate != null) {
            try {
                return lookup.get(candidate);
            } catch (java.nio.file.NoSuchFileException missing) {
                candidate = candidate.getParent();
            }
        }
        throw new IOException("Cannot resolve an existing path for journal FileStore admission");
    }

    @FunctionalInterface
    interface FileStoreLookup {
        FileStore get(Path path) throws IOException;
    }

    static long reservedBytesForTest(Path path) throws IOException {
        FileStore store = Files.getFileStore(path);
        StoreKey key = new StoreKey(String.valueOf(store.name()), String.valueOf(store.type()));
        synchronized (MONITOR) {
            return RESERVED_BYTES.getOrDefault(key, 0L);
        }
    }

    private record StoreKey(String name, String type) { }

    static final class Lease implements AutoCloseable {
        private final StoreKey key;
        private final long bytes;
        private boolean closed;
        private boolean retained;

        private Lease(StoreKey key, long bytes) {
            this.key = key;
            this.bytes = bytes;
        }

        /** Keeps a failed-cleanup reservation charged until verified deletion or JVM exit. */
        void retain() {
            if (!closed) retained = true;
        }

        /** Releases a retained reservation only after the caller has verified file deletion. */
        void releaseRetained() {
            if (closed || !retained) return;
            retained = false;
            closed = true;
            releaseBytes();
        }

        @Override
        public void close() {
            if (closed || retained) return;
            closed = true;
            releaseBytes();
        }

        private void releaseBytes() {
            synchronized (MONITOR) {
                long active = RESERVED_BYTES.getOrDefault(key, 0L);
                long remaining = active - bytes;
                if (remaining <= 0) RESERVED_BYTES.remove(key);
                else RESERVED_BYTES.put(key, remaining);
            }
        }
    }
}
