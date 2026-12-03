package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.attribute.BasicFileAttributes;
import java.nio.file.FileStore;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.stream.Stream;

/**
 * Startup-reconciled, process-wide inventory of committed and crash-left journal files.
 *
 * This is accounting/diagnostic state, not a configured global quota and not cross-process
 * coordination. FileStore transient reservations remain responsible for concurrent writes.
 */
final class JournalCommittedDiskUsage {
    private static final Object MONITOR = new Object();
    private static final Map<Path, Snapshot> JOURNALS = new HashMap<>();

    private JournalCommittedDiskUsage() { }

    static Snapshot reconcile(Path wal, Path checkpoint, Path marker,
                              Path scratchDirectory, Path indexDirectory) throws IOException {
        Objects.requireNonNull(wal, "wal");
        Objects.requireNonNull(checkpoint, "checkpoint");
        Objects.requireNonNull(marker, "marker");
        Objects.requireNonNull(scratchDirectory, "scratchDirectory");
        Objects.requireNonNull(indexDirectory, "indexDirectory");

        Path absoluteWal = wal.toAbsolutePath().normalize();
        Path parent = absoluteWal.getParent();
        if (parent == null) throw new IOException("Journal WAL has no parent for disk reconciliation");

        Inventory inventory = new Inventory();
        inventory.addIfPresent(absoluteWal);
        inventory.addIfPresent(checkpoint.toAbsolutePath().normalize());
        inventory.addIfPresent(marker.toAbsolutePath().normalize());
        inventory.addTree(scratchDirectory.toAbsolutePath().normalize());
        inventory.addTree(indexDirectory.toAbsolutePath().normalize());

        String walName = absoluteWal.getFileName().toString();
        String checkpointName = checkpoint.getFileName().toString();
        String markerName = marker.getFileName().toString();
        inventory.addSiblings(parent, walName + ".torn-");
        inventory.addSiblings(parent, checkpointName + ".payload-");
        inventory.addSiblings(parent, checkpointName + ".tmp-");
        inventory.addSiblings(parent, markerName + ".tmp-");

        Snapshot snapshot = new Snapshot(inventory.totalBytes, Map.copyOf(inventory.bytesByStore));
        synchronized (MONITOR) {
            JOURNALS.put(absoluteWal, snapshot);
        }
        return snapshot;
    }

    /** Sum of the latest reconciled snapshots for all journal identities in this JVM. */
    static long processWideBytes() throws IOException {
        synchronized (MONITOR) {
            long total = 0;
            try {
                for (Snapshot snapshot : JOURNALS.values())
                    total = Math.addExact(total, snapshot.totalBytes());
            } catch (ArithmeticException overflow) {
                throw new IOException("Process-wide committed journal byte accounting overflow", overflow);
            }
            return total;
        }
    }

    static Snapshot snapshot(Path wal) {
        synchronized (MONITOR) {
            return JOURNALS.get(wal.toAbsolutePath().normalize());
        }
    }

    record Snapshot(long totalBytes, Map<String, Long> bytesByStore) { }

    private record StoreKey(String name, String type) {
        String displayKey() { return name + "|" + type; }
    }

    private static final class Inventory {
        private final Set<Path> seen = new HashSet<>();
        private final Map<String, Long> bytesByStore = new HashMap<>();
        private long totalBytes;

        private void addIfPresent(Path file) throws IOException {
            if (JournalFileSystem.exists(file, LinkOption.NOFOLLOW_LINKS)) addFile(file);
        }

        private void addTree(Path root) throws IOException {
            if (!JournalFileSystem.exists(root, LinkOption.NOFOLLOW_LINKS)) return;
            try (Stream<Path> paths = Files.walk(root)) {
                Iterator<Path> iterator = paths.iterator();
                while (iterator.hasNext()) {
                    Path candidate = iterator.next();
                    if (candidate.equals(root)) {
                        BasicFileAttributes attributes = attributes(candidate);
                        if (!attributes.isDirectory())
                            throw new IOException("Journal inventory root is not a directory: " + candidate);
                    } else {
                        addTreeEntry(candidate);
                    }
                }
            }
        }

        private void addSiblings(Path parent, String prefix) throws IOException {
            try (DirectoryStream<Path> paths = Files.newDirectoryStream(parent)) {
                for (Path candidate : paths) {
                    if (candidate.getFileName().toString().startsWith(prefix)) addFile(candidate);
                }
            }
        }

        private void addTreeEntry(Path file) throws IOException {
            BasicFileAttributes attributes = attributes(file);
            if (attributes.isDirectory()) return;
            if (!attributes.isRegularFile())
                throw new IOException("Journal inventory contains a non-regular entry: " + file);
            addRegularFile(file, attributes);
        }

        private void addFile(Path file) throws IOException {
            BasicFileAttributes attributes = attributes(file);
            if (!attributes.isRegularFile())
                throw new IOException("Journal inventory contains a non-regular file: " + file);
            addRegularFile(file, attributes);
        }

        private void addRegularFile(Path file, BasicFileAttributes attributes) throws IOException {
            Path normalized = file.toAbsolutePath().normalize();
            if (!seen.add(normalized)) return;
            long size = attributes.size();
            FileStore store = Files.getFileStore(normalized);
            String key = new StoreKey(String.valueOf(store.name()), String.valueOf(store.type())).displayKey();
            try {
                totalBytes = Math.addExact(totalBytes, size);
                bytesByStore.put(key, Math.addExact(bytesByStore.getOrDefault(key, 0L), size));
            } catch (ArithmeticException overflow) {
                throw new IOException("Committed journal disk inventory overflow", overflow);
            }
        }

        private static BasicFileAttributes attributes(Path path) throws IOException {
            BasicFileAttributes attributes = Files.readAttributes(
                    path, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS);
            if (attributes.isSymbolicLink())
                throw new IOException("Journal inventory refuses symbolic links: " + path);
            return attributes;
        }
    }
}
