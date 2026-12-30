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
    private static final Map<Path, java.util.Set<Lease>> RETAINED = new HashMap<>();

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
        StoreKey key = StoreKey.of(path);
        return JournalCommittedDiskUsage.withSnapshotForAdmission(path, inventory -> {
            Space space = querySpace(path);
            long capacity = space.capacity();
            long usable = space.usable();
            if (capacity <= 0 || usable < 0)
                throw new IOException("Journal FileStore capacity/usable-space query is unavailable");
            long safetyReserve = Math.max(MINIMUM_SAFETY_RESERVE, capacity / 5L);
            long committed = inventory.bytesByStore().getOrDefault(key.deviceId(), 0L);
            long maximumCommitted = calculateMaximumCommittedBytes(
                    capacity, usable, committed, safetyReserve, MAINTENANCE_HEADROOM);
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
                ensureCommittedCapacity(capacity, committed, bytes, projectedCommitted, maximumCommitted);
                ensurePhysicalCapacity(usable, safetyReserve, activePhysical, bytes);
                RESERVED.put(key, active.withCommitted(addExact(active.committed(), bytes)));
            }
            return new Lease(key, bytes, ReservationKind.COMMITTED, scope(path));
        });
    }

    /** Distinguish an exhausted durable quota from competing in-flight reservations.
     * When committed bytes alone already occupy/exceed the admissible ceiling, retrying
     * generation cannot make progress without free-space recovery or maintenance. Fail
     * closed through the existing capacity latch, while preserving retryable pressure
     * if some quota still remains and concurrent reservations may be released.
     */
    static void ensureCommittedCapacity(long capacity, long committed, long bytes,
                                        long projected, long maximum) throws IOException {
        if (projected <= maximum) return;
        String message = "Journal FileStore committed J quota denied (projected=" + projected
                + ", maximum=" + maximum + ")";
        if (committed >= maximum || bytes > capacity / 5L - committed) {
            throw new JournalCapacityException(message + "; durable quota exhausted; free space/maintenance and reopen required");
        }
        throw new IOException(message);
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
        Space space = querySpace(path);
        long capacity = space.capacity();
        long usable = space.usable();
        if (capacity <= 0 || usable < 0)
            throw new IOException("Journal FileStore capacity/usable-space query is unavailable");
        long safetyReserve = Math.max(MINIMUM_SAFETY_RESERVE, capacity / 5L);
        StoreKey key = StoreKey.of(path);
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
        return new Lease(key, bytes, kind, scope(path));
    }

    /** Release reservations only after the caller has verified the scoped files are reconciled. */
    static void releaseRetainedFor(Path path) {
        releaseRetainedMatching(scope(path), false);
    }

    /** Release retained scratch/index reservations only after the complete owned tree was cleaned. */
    static void releaseRetainedUnder(Path directory) {
        releaseRetainedMatching(scope(directory), true);
    }

    private static Path scope(Path path) {
        return Objects.requireNonNull(path, "path").toAbsolutePath().normalize();
    }

    private static void releaseRetainedMatching(Path path, boolean descendants) {
        java.util.List<Lease> release = new java.util.ArrayList<>();
        synchronized (MONITOR) {
            for (Map.Entry<Path, java.util.Set<Lease>> entry : RETAINED.entrySet()) {
                boolean matches = descendants ? entry.getKey().startsWith(path) : entry.getKey().equals(path);
                if (matches) release.addAll(entry.getValue());
            }
        }
        for (Lease lease : release) lease.releaseRetained();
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

    record Space(long capacity, long usable) {}

    // On the default Linux filesystem File queries statvfs directly. Resolving a
    // FileStore on every lease also parses the mount table. Never cache free space.
    // Zero is ambiguous (missing, inaccessible or full): let NIO distinguish them.
    static Space querySpace(Path path) throws IOException {
        if (path.getFileSystem() == java.nio.file.FileSystems.getDefault()
                && "Linux".equals(System.getProperty("os.name"))) {
            var file = path.toAbsolutePath().normalize().toFile();
            long capacity = file.getTotalSpace();
            long usable = file.getUsableSpace();
            if (capacity > 0 && usable > 0) return new Space(capacity, usable);
        }
        FileStore store = findFileStore(path, Files::getFileStore);
        return new Space(store.getTotalSpace(), store.getUsableSpace());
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
        Reservations reservations = reservedForTest(StoreKey.of(path));
        try {
            return Math.addExact(Math.addExact(reservations.transientBytes(),
                    reservations.maintenance()), reservations.committed());
        } catch (ArithmeticException overflow) {
            throw new IOException("Journal test reservation accounting overflow", overflow);
        }
    }

    static long committedReservedBytesForTest(Path path) throws IOException {
        return reservedForTest(StoreKey.of(path)).committed();
    }

    static long retainedBytesForTest(Path path, boolean descendants) throws IOException {
        Path expected = scope(path);
        synchronized (MONITOR) {
            long total = 0L;
            for (Map.Entry<Path, java.util.Set<Lease>> entry : RETAINED.entrySet()) {
                boolean matches = descendants ? entry.getKey().startsWith(expected)
                        : entry.getKey().equals(expected);
                if (matches) {
                    for (Lease lease : entry.getValue()) total = Math.addExact(total, lease.bytes);
                }
            }
            return total;
        }
    }

    private static Reservations reservedForTest(StoreKey key) {
        synchronized (MONITOR) {
            return RESERVED.getOrDefault(key, Reservations.ZERO);
        }
    }

    private enum ReservationKind { TRANSIENT, MAINTENANCE, COMMITTED }

    private record StoreKey(String deviceId) {
        static StoreKey of(Path path) throws IOException {
            return new StoreKey(JournalCommittedDiskUsage.storeKey(path));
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
        private final Path scope;
        private boolean closed;
        private boolean retained;

        private Lease(StoreKey key, long bytes, ReservationKind kind, Path scope) {
            this.key = key;
            this.bytes = bytes;
            this.kind = kind;
            this.scope = scope;
        }

        /** Keeps a failed-cleanup reservation charged until verified deletion or JVM exit. */
        void retain() {
            synchronized (MONITOR) {
                if (!closed && !retained) {
                    retained = true;
                    RETAINED.computeIfAbsent(scope, ignored -> new java.util.HashSet<>()).add(this);
                }
            }
        }

        /** Releases a retained reservation only after the caller has verified file deletion. */
        void releaseRetained() {
            synchronized (MONITOR) {
                if (closed || !retained) return;
                retained = false;
                removeRetained();
                closed = true;
                releaseBytes();
            }
        }

        @Override
        public void close() {
            synchronized (MONITOR) {
                if (closed || retained) return;
                closed = true;
                releaseBytes();
            }
        }

        private void removeRetained() {
            java.util.Set<Lease> leases = RETAINED.get(scope);
            if (leases == null) return;
            leases.remove(this);
            if (leases.isEmpty()) RETAINED.remove(scope);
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
