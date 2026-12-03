package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.FileStore;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;

/**
 * Process-local FileStore admission for committed journal growth and transient disk writes.
 *
 * The committed J ceiling is derived from the complete registered journal-root inventory.
 * Transient and maintenance reservations protect physical free space independently. This is
 * JVM-local coordination; it is not cross-process locking.
 */
final class JournalDiskBudget {
    private static final long GIB = 1024L * 1024L * 1024L;
    private static final long MINIMUM_SAFETY_RESERVE = 2L * GIB;
    private static final long MAINTENANCE_HEADROOM = 1536L * 1024L * 1024L;
    private static final Object MONITOR = new Object();
    private static final Map<StoreKey, Reservations> RESERVED = new HashMap<>();

    private JournalDiskBudget() { }

    /** Compatibility entry point for transient scratch/publication writes. */
    static Lease reserve(Path path, long bytes) throws IOException {
        return reserveTransient(path, bytes);
    }

    static Lease reserveTransient(Path path, long bytes) throws IOException {
        return reserveInternal(path, bytes, ReservationKind.TRANSIENT);
    }

    static Lease reserveMaintenance(Path path, long bytes) throws IOException {
        return reserveInternal(path, bytes, ReservationKind.MAINTENANCE);
    }

    /**
     * Reserves new authoritative bytes against the global J ceiling and physical free-space
     * reserve. The latest full-root snapshot is updated by durable size deltas; uncertain state
     * invalidates that snapshot and fails closed until a full reconciliation succeeds.
     */
    static Lease reserveCommitted(Path path, long bytes) throws IOException {
        Objects.requireNonNull(path, "path");
        if (bytes < 0) throw new IOException("Journal committed reservation must be non-negative");
        JournalCommittedDiskUsage.Snapshot inventory =
                JournalCommittedDiskUsage.reconcileForPath(path);
        FileStore store = findFileStore(path, Files::getFileStore);
        long capacity = store.getTotalSpace();
        long usable = store.getUsableSpace();
        if (capacity <= 0 || usable < 0)
            throw new IOException("Journal FileStore capacity/usable-space query is unavailable");
        long safetyReserve = Math.max(MINIMUM_SAFETY_RESERVE, capacity / 5L);
        long committed = inventory.bytesByStore().getOrDefault(JournalCommittedDiskUsage.storeKey(store), 0L);
        long maximumCommitted = calculateMaximumCommittedBytes(
                capacity, usable, committed, safetyReserve, MAINTENANCE_HEADROOM);
        StoreKey key = StoreKey.of(store);
        synchronized (MONITOR) {
            Reservations active = RESERVED.getOrDefault(key, Reservations.ZERO);
            long projectedCommitted;
            long activePhysical;
            try {
                projectedCommitted = Math.addExact(
                        Math.addExact(committed, active.committed()), bytes);
                activePhysical = Math.addExact(
                        Math.addExact(active.transientBytes(), active.maintenance()),
                        active.committed());
            } catch (ArithmeticException overflow) {
                throw new IOException("Journal disk admission accounting overflow", overflow);
            }
            if (projectedCommitted > maximumCommitted)
                throw new IOException("Journal FileStore committed J quota denied (projected="
                        + projectedCommitted + ", maximum=" + maximumCommitted + ")");
            ensurePhysicalCapacity(usable, safetyReserve, activePhysical, bytes);
            RESERVED.put(key, active.withCommitted(addExact(active.committed(), bytes)));
        }
        return new Lease(key, bytes, ReservationKind.COMMITTED);
    }

    static long calculateMaximumCommittedBytes(long capacity, long usable, long committed,
                                               long safetyReserve, long maintenanceHeadroom)
            throws IOException {
        if (capacity <= 0 || usable < 0 || committed < 0
                || safetyReserve < 0 || maintenanceHeadroom < 0)
            throw new IOException("Invalid FileStore values for committed journal quota");
        final long freePlusCommitted;
        final long protectedSpace;
        try {
            freePlusCommitted = Math.addExact(usable, committed);
            protectedSpace = Math.addExact(safetyReserve, maintenanceHeadroom);
        } catch (ArithmeticException overflow) {
            throw new IOException("Journal committed quota calculation overflow", overflow);
        }
        long spaceBound = freePlusCommitted > protectedSpace
                ? freePlusCommitted - protectedSpace : 0L;
        return Math.min(capacity / 5L, spaceBound);
    }

    private static Lease reserveInternal(Path path, long bytes, ReservationKind kind)
            throws IOException {
        Objects.requireNonNull(path, "path");
        if (bytes < 0) throw new IOException("Journal disk reservation must be non-negative");
        FileStore store = findFileStore(path, Files::getFileStore);
        long capacity = store.getTotalSpace();
        long usable = store.getUsableSpace();
        if (capacity <= 0 || usable < 0)
            throw new IOException("Journal FileStore capacity/usable-space query is unavailable");
        long safetyReserve = Math.max(MINIMUM_SAFETY_RESERVE, capacity / 5L);
        StoreKey key = StoreKey.of(store);
        synchronized (MONITOR) {
            Reservations active = RESERVED.getOrDefault(key, Reservations.ZERO);
            long activePhysical;
            try {
                activePhysical = Math.addExact(
                        Math.addExact(active.transientBytes(), active.maintenance()),
                        active.committed());
            } catch (ArithmeticException overflow) {
                throw new IOException("Journal disk reservation accounting overflow", overflow);
            }
            long unreservedMaintenance = kind == ReservationKind.TRANSIENT
                    ? Math.max(0L, MAINTENANCE_HEADROOM - active.maintenance()) : 0L;
            long protectedSpace = addExact(safetyReserve, unreservedMaintenance);
            ensurePhysicalCapacity(usable, protectedSpace, activePhysical, bytes);
            Reservations updated = switch (kind) {
                case TRANSIENT -> active.withTransient(addExact(active.transientBytes(), bytes));
                case MAINTENANCE -> active.withMaintenance(addExact(active.maintenance(), bytes));
                case COMMITTED -> throw new IllegalArgumentException("Use reserveCommitted for J admission");
            };
            RESERVED.put(key, updated);
        }
        return new Lease(key, bytes, kind);
    }

    private static long addExact(long left, long right) throws IOException {
        try {
            return Math.addExact(left, right);
        } catch (ArithmeticException overflow) {
            throw new IOException("Journal disk reservation accounting overflow", overflow);
        }
    }

    private static void ensurePhysicalCapacity(long usable, long safetyReserve,
                                               long active, long requested) throws IOException {
        if (usable < safetyReserve)
            throw new IOException("Journal FileStore safety reserve is already exhausted");
        long available = usable - safetyReserve;
        if (active > available || requested > available - active)
            throw new IOException("Journal FileStore physical disk reservation denied");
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
        Reservations reservations = reservedForTest(StoreKey.of(store));
        try {
            return Math.addExact(Math.addExact(reservations.transientBytes(),
                    reservations.maintenance()), reservations.committed());
        } catch (ArithmeticException overflow) {
            throw new IOException("Journal test reservation accounting overflow", overflow);
        }
    }

    static long committedReservedBytesForTest(Path path) throws IOException {
        return reservedForTest(StoreKey.of(Files.getFileStore(path))).committed();
    }

    private static Reservations reservedForTest(StoreKey key) {
        synchronized (MONITOR) {
            return RESERVED.getOrDefault(key, Reservations.ZERO);
        }
    }

    private enum ReservationKind { TRANSIENT, MAINTENANCE, COMMITTED }

    private record StoreKey(String name, String type) {
        static StoreKey of(FileStore store) {
            return new StoreKey(String.valueOf(store.name()), String.valueOf(store.type()));
        }
    }

    private record Reservations(long transientBytes, long maintenance, long committed) {
        private static final Reservations ZERO = new Reservations(0L, 0L, 0L);
        Reservations withTransient(long value) { return new Reservations(value, maintenance, committed); }
        Reservations withMaintenance(long value) { return new Reservations(transientBytes, value, committed); }
        Reservations withCommitted(long value) { return new Reservations(transientBytes, maintenance, value); }
    }

    static final class Lease implements AutoCloseable {
        private final StoreKey key;
        private final long bytes;
        private final ReservationKind kind;
        private boolean closed;
        private boolean retained;

        private Lease(StoreKey key, long bytes, ReservationKind kind) {
            this.key = key;
            this.bytes = bytes;
            this.kind = kind;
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
                Reservations active = RESERVED.getOrDefault(key, Reservations.ZERO);
                long remaining = switch (kind) {
                    case TRANSIENT -> active.transientBytes() - bytes;
                    case MAINTENANCE -> active.maintenance() - bytes;
                    case COMMITTED -> active.committed() - bytes;
                };
                if (remaining <= 0L) {
                    remaining = 0L;
                }
                Reservations updated = switch (kind) {
                    case TRANSIENT -> active.withTransient(remaining);
                    case MAINTENANCE -> active.withMaintenance(remaining);
                    case COMMITTED -> active.withCommitted(remaining);
                };
                if (updated.equals(Reservations.ZERO)) RESERVED.remove(key);
                else RESERVED.put(key, updated);
            }
        }
    }
}
