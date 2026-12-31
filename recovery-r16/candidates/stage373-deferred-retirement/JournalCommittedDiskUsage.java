package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.attribute.BasicFileAttributes;
import java.nio.file.FileVisitResult;
import java.nio.file.SimpleFileVisitor;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Objects;
import java.util.Locale;
import java.util.Set;

/**
 * Process-wide inventory of every file beneath the single dedicated journal root.
 *
 * The root is shared by all worlds/dimensions in this JVM. A second distinct root is rejected:
 * silently accepting it would make unopened-world inventory incomplete. The inventory is
 * accounting input for admission, not cross-process coordination.
 */
final class JournalCommittedDiskUsage {
    private static final Object MONITOR = new Object();
    private static final java.util.concurrent.locks.ReentrantLock INVENTORY_TRAVERSAL=new java.util.concurrent.locks.ReentrantLock(true);
    @FunctionalInterface interface DerivedCleanup<T>{T run()throws IOException;}
    /** Exact derived deletion is excluded from a full filesystem traversal, but
     * does not block admission using the current conservative inventory. The
     * caller must not acquire MONITOR or alter inventory inside this fence. */
    static <T> T withoutInventoryTraversal(DerivedCleanup<T> action)throws IOException{
        INVENTORY_TRAVERSAL.lock();try{return action.run();}finally{INVENTORY_TRAVERSAL.unlock();}
    }
    private static Path registeredRoot;
    private static final Set<Path> ACTIVE_SCRATCH_ROOTS = new HashSet<>();
    private static Snapshot rootSnapshot = new Snapshot(0L, Map.of());
    private static boolean hasSnapshot;
    private static TornTailEvidenceSummary rootEvidenceSummary = new TornTailEvidenceSummary(0L, 0L, 0L);

    private JournalCommittedDiskUsage() { }

    static void registerRoot(Path root) throws IOException {
        Objects.requireNonNull(root, "root");
        Path absolute = root.toAbsolutePath().normalize();
        BasicFileAttributes attributes = Files.readAttributes(
                absolute, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS);
        if (attributes.isSymbolicLink() || !attributes.isDirectory())
            throw new IOException("Journal root must be a real, dedicated directory: " + absolute);
        Path canonical = absolute.toRealPath();
        synchronized (MONITOR) {
            if (registeredRoot != null && !registeredRoot.equals(canonical))
                throw new IOException("All worlds/dimensions must use one process-wide journal root; registered="
                        + registeredRoot + ", requested=" + canonical);
            registeredRoot = canonical;
        }
    }

    static Snapshot reconcile(Path wal, Path checkpoint, Path marker,
                              Path scratchDirectory, Path indexDirectory) throws IOException {
        Objects.requireNonNull(wal, "wal");
        Objects.requireNonNull(checkpoint, "checkpoint");
        Objects.requireNonNull(marker, "marker");
        Objects.requireNonNull(scratchDirectory, "scratchDirectory");
        Objects.requireNonNull(indexDirectory, "indexDirectory");
        Path parent = wal.toAbsolutePath().normalize().getParent();
        if (parent == null) throw new IOException("Journal WAL has no parent for disk reconciliation");
        registerRoot(parent);
        Path root = root();
        for (Path owned : new Path[]{checkpoint, marker, scratchDirectory, indexDirectory}) {
            if (!owned.toAbsolutePath().normalize().startsWith(root))
                throw new IOException("Journal-owned path escapes the registered root: " + owned);
        }
        return reconcileRoot();
    }

    static void registerActiveScratch(Path scratchRoot) throws IOException {
        Objects.requireNonNull(scratchRoot, "scratchRoot");
        Path root = root();
        Path absolute = scratchRoot.toAbsolutePath().normalize();
        if (!absolute.startsWith(root))
            throw new IOException("Active journal scratch path escapes the registered root: " + absolute);
        BasicFileAttributes attributes = Files.readAttributes(
                absolute, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS);
        if (attributes.isSymbolicLink() || !attributes.isDirectory())
            throw new IOException("Active journal scratch root is not a real directory: " + absolute);
        Path canonical = absolute.toRealPath();
        synchronized (MONITOR) {
            if (registeredRoot == null || !canonical.startsWith(registeredRoot))
                throw new IOException("Active scratch root is outside the registered journal root: " + canonical);
            ACTIVE_SCRATCH_ROOTS.add(canonical);
            hasSnapshot = false;
        }
    }

    static void unregisterActiveScratch(Path scratchRoot) {
        if (scratchRoot == null) return;
        Path absolute = scratchRoot.toAbsolutePath().normalize();
        try {
            absolute = absolute.toRealPath();
        } catch (IOException ignored) {
            // The normalized registration key is still removable if cleanup deleted the directory.
        }
        synchronized (MONITOR) {
            if (ACTIVE_SCRATCH_ROOTS.remove(absolute)) hasSnapshot = false;
        }
    }

    /** Reconcile the complete dedicated root, including WALs for worlds not currently open. */
    static Snapshot reconcileRoot() throws IOException {
        synchronized (MONITOR) {
            if (registeredRoot == null)
                throw new IOException("Journal root has not been registered; global inventory is unavailable");
            // Any failed scan invalidates the previous snapshot; stale bytes must never authorize admission.
            hasSnapshot = false;
            INVENTORY_TRAVERSAL.lock();
            try{
                Inventory inventory = new Inventory();
                inventory.addTree(registeredRoot, Set.copyOf(ACTIVE_SCRATCH_ROOTS));
                rootSnapshot = new Snapshot(inventory.totalBytes, Map.copyOf(inventory.bytesByStore));
                rootEvidenceSummary = new TornTailEvidenceSummary(inventory.tornEvidenceCount,
                        inventory.tornEvidenceBytes, inventory.oldestTornEvidenceModifiedMillis);
                hasSnapshot = true;
                return rootSnapshot;
            }finally{INVENTORY_TRAVERSAL.unlock();}
        }
    }

    /**
     * Re-scan the dedicated root and return retained torn-tail evidence metadata.
     * This is a diagnostics-only operation, not a generation hot-path query.
     */
    static TornTailEvidenceSummary tornTailEvidenceSummary() throws IOException {
        reconcileRoot();
        synchronized (MONITOR) {
            return rootEvidenceSummary;
        }
    }

    /** Return the latest startup/reconciled snapshot for a committed-byte admission decision. */
    static Snapshot reconcileForPath(Path path) throws IOException {
        Objects.requireNonNull(path, "path");
        Path root = root();
        Path absolute = path.toAbsolutePath().normalize();
        if (!absolute.startsWith(root))
            throw new IOException("Journal write path is outside the registered process-wide root: " + absolute);
        synchronized (MONITOR) {
            if (!hasSnapshot) return reconcileRoot();
            return rootSnapshot;
        }
    }

    /**
     * Runs committed-byte admission against a snapshot while durable delta publication is
     * excluded. The action must make its reservation before returning so the snapshot cannot
     * become stale between the quota check and reservation accounting.
     */
    static <T> T withSnapshotForAdmission(Path path, SnapshotAction<T> action) throws IOException {
        Objects.requireNonNull(path, "path");
        Objects.requireNonNull(action, "action");
        Path absolute = path.toAbsolutePath().normalize();
        synchronized (MONITOR) {
            if (registeredRoot == null || !absolute.startsWith(registeredRoot))
                throw new IOException("Journal write path is outside the registered process-wide root: " + absolute);
            Snapshot snapshot = hasSnapshot ? rootSnapshot : reconcileRoot();
            return action.apply(snapshot);
        }
    }

    /** Apply a durable file-size delta without rescanning the entire root on every WAL append. */
    static void adjustCommitted(Path file, long delta) throws IOException {
        Objects.requireNonNull(file, "file");
        Path absolute = file.toAbsolutePath().normalize();
        Path root = root();
        if (!absolute.startsWith(root))
            throw new IOException("Committed journal file is outside the registered root: " + absolute);
        final String key;
        try {
            key = storeKey(absolute);
        } catch (IOException failure) {
            invalidate();
            throw failure;
        }
        synchronized (MONITOR) {
            if (!hasSnapshot)
                throw new IOException("Cannot adjust committed usage before a complete root reconciliation");
            long oldStoreBytes = rootSnapshot.bytesByStore().getOrDefault(key, 0L);
            final long newStoreBytes;
            final long newTotalBytes;
            try {
                newStoreBytes = Math.addExact(oldStoreBytes, delta);
                newTotalBytes = Math.addExact(rootSnapshot.totalBytes(), delta);
            } catch (ArithmeticException overflow) {
                hasSnapshot = false;
                throw new IOException("Committed journal usage delta overflow", overflow);
            }
            if (newStoreBytes < 0L || newTotalBytes < 0L) {
                hasSnapshot = false;
                throw new IOException("Committed journal usage delta underflow");
            }
            Map<String, Long> updated = new HashMap<>(rootSnapshot.bytesByStore());
            if (newStoreBytes == 0L) updated.remove(key);
            else updated.put(key, newStoreBytes);
            rootSnapshot = new Snapshot(newTotalBytes, updated);
        }
    }

    static void invalidate() {
        synchronized (MONITOR) {
            hasSnapshot = false;
        }
    }

    static Path root() throws IOException {
        synchronized (MONITOR) {
            if (registeredRoot == null)
                throw new IOException("Journal root has not been registered");
            return registeredRoot;
        }
    }

    static long processWideBytes() throws IOException {
        synchronized (MONITOR) {
            if (!hasSnapshot) throw new IOException("Global journal inventory has not been reconciled");
            return rootSnapshot.totalBytes();
        }
    }

    static long bytesForPath(Path path) throws IOException {
        String key = storeKey(path);
        synchronized (MONITOR) {
            return rootSnapshot.bytesByStore().getOrDefault(key, 0L);
        }
    }

    static Snapshot snapshot(Path wal) {
        synchronized (MONITOR) {
            if (registeredRoot == null) return null;
            Path absolute = wal.toAbsolutePath().normalize();
            return hasSnapshot && absolute.startsWith(registeredRoot) ? rootSnapshot : null;
        }
    }

    /**
     * Resolve a Linux device identity from an existing path. Java SE does not define a
     * portable FileStore identity, so unsupported operating systems/providers fail closed.
     * Missing descendants may use their nearest existing ancestor, but other lookup failures
     * are never converted into a descriptive name/type fallback.
     */
    static String storeKey(Path path) throws IOException {
        Objects.requireNonNull(path, "path");
        if (!System.getProperty("os.name", "").toLowerCase(Locale.ROOT).contains("linux"))
            throw new IOException("Journal disk admission requires Linux unix:dev filesystem identity");

        Path candidate = path.toAbsolutePath().normalize();
        while (candidate != null) {
            try {
                Object value = Files.getAttribute(candidate, "unix:dev", LinkOption.NOFOLLOW_LINKS);
                if (!(value instanceof Number number))
                    throw new IOException("Linux unix:dev attribute is not numeric for " + candidate);
                return deviceKey(number.longValue());
            } catch (java.nio.file.NoSuchFileException missing) {
                candidate = candidate.getParent();
            } catch (UnsupportedOperationException | IllegalArgumentException unsupported) {
                throw new IOException("Linux filesystem provider does not expose unix:dev for "
                        + candidate, unsupported);
            }
        }
        throw new IOException("Cannot resolve Linux unix:dev identity for journal path " + path);
    }

    /** Stable key derived from Linux st_dev; package-private for deterministic contract tests. */
    static String deviceKey(long deviceId) {
        return "linux-st_dev:" + Long.toUnsignedString(deviceId);
    }

    record TornTailEvidenceSummary(long fileCount, long totalBytes, long oldestModifiedEpochMillis) { }

    record Snapshot(long totalBytes, Map<String, Long> bytesByStore) {
        Snapshot {
            bytesByStore = Map.copyOf(bytesByStore);
        }
    }

    @FunctionalInterface
    interface SnapshotAction<T> {
        T apply(Snapshot snapshot) throws IOException;
    }

    private static final class Inventory {
        private final Map<String, Long> bytesByStore = new HashMap<>();
        private long totalBytes;
        private long tornEvidenceCount;
        private long tornEvidenceBytes;
        private long oldestTornEvidenceModifiedMillis;

        private void addTree(Path root, Set<Path> activeScratchRoots) throws IOException {
            BasicFileAttributes rootAttributes = attributes(root);
            if (!rootAttributes.isDirectory())
                throw new IOException("Journal inventory root is not a directory: " + root);
            Files.walkFileTree(root, new SimpleFileVisitor<>() {
                @Override
                public FileVisitResult preVisitDirectory(Path directory, BasicFileAttributes entry)
                        throws IOException {
                    if (entry.isSymbolicLink())
                        throw new IOException("Journal inventory refuses symbolic links: " + directory);
                    return FileVisitResult.CONTINUE;
                }

                @Override
                public FileVisitResult visitFile(Path file, BasicFileAttributes entry) throws IOException {
                    if (entry.isSymbolicLink())
                        throw new IOException("Journal inventory refuses symbolic links: " + file);
                    if (!entry.isRegularFile())
                        throw new IOException("Journal inventory contains a non-regular entry: " + file);
                    Path normalized = file.toAbsolutePath().normalize();
                    boolean activeScratch = activeScratchRoots.stream().anyMatch(normalized::startsWith);
                    if (!activeScratch) addRegularFile(file, entry);
                    return FileVisitResult.CONTINUE;
                }

                @Override
                public FileVisitResult visitFileFailed(Path file, IOException failure) throws IOException {
                    throw failure;
                }
            });
        }

        private void addRegularFile(Path file, BasicFileAttributes attributes) throws IOException {
            long size = attributes.size();
            String key = storeKey(file);
            try {
                totalBytes = Math.addExact(totalBytes, size);
                bytesByStore.put(key, Math.addExact(bytesByStore.getOrDefault(key, 0L), size));
                if (isTornEvidence(file)) {
                    tornEvidenceCount = Math.addExact(tornEvidenceCount, 1L);
                    tornEvidenceBytes = Math.addExact(tornEvidenceBytes, size);
                    long modified = attributes.lastModifiedTime().toMillis();
                    if (tornEvidenceCount == 1L || modified < oldestTornEvidenceModifiedMillis)
                        oldestTornEvidenceModifiedMillis = modified;
                }
            } catch (ArithmeticException overflow) {
                throw new IOException("Committed journal disk inventory overflow", overflow);
            }
        }

        private static boolean isTornEvidence(Path file) {
            return file.getFileName().toString().matches(".*\\.torn-[0-9]+(?:-[0-9]+)?");
        }

        private static BasicFileAttributes attributes(Path path) throws IOException {
            BasicFileAttributes attributes = Files.readAttributes(
                    path, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS);
            if (attributes.isSymbolicLink())
                throw new IOException("Journal inventory refuses symbolic links: " + path);
            return attributes;
        }
    }

    /** Test isolation; production code must never reset a live root inventory. */
    static void resetForTest() {
        synchronized (MONITOR) {
            registeredRoot = null;
            ACTIVE_SCRATCH_ROOTS.clear();
            rootSnapshot = new Snapshot(0L, Map.of());
            rootEvidenceSummary = new TornTailEvidenceSummary(0L, 0L, 0L);
            hasSnapshot = false;
        }
    }
}
