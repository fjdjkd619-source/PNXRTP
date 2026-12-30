package org.powernukkitx.terra.crosschunk.journal;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.EOFException;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.nio.file.AtomicMoveNotSupportedException;
import java.nio.file.DirectoryStream;
import java.nio.file.FileStore;
import java.nio.file.FileVisitResult;
import java.nio.file.LinkOption;
import java.nio.file.SimpleFileVisitor;
import java.nio.file.attribute.BasicFileAttributes;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.nio.file.StandardOpenOption;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.TreeMap;
import java.util.concurrent.locks.ReentrantLock;
import java.util.zip.CRC32C;

/**
 * Bounded, partitioned, rebuildable key/value index storage for PlacementJournal projections.
 *
 * The WAL/checkpoint remains authoritative. This store is a derived projection: callers must
 * rebuild it from validated journal history before enabling reads or writes after a restart.
 * Only one hash shard is materialized at a time; each shard is size- and entry-bounded.
 */
final class JournalShardedIndex implements AutoCloseable {
    private static final int MAGIC = 0x50584A49; // PXJI
    private static final int VERSION = 1;
    private static final int SHARD_COUNT = 4096;
    private static final int HEADER_BYTES = 16;
    private static final int TRAILER_BYTES = Integer.BYTES;
    private static final int MAX_KEY_BYTES = 4096;
    private static final int MAX_VALUE_BYTES = 64 * 1024 * 1024;
    private static final int MAX_SHARD_ENTRIES = 4096;
    private static final long MAX_SHARD_BYTES = 80L * 1024 * 1024;
    private static final long MAX_TOTAL_BYTES = 320L * 1024 * 1024;

    private final Path root;
    private final ReentrantLock lock = new ReentrantLock();
    private long totalBytes;
    private boolean closed;
    // True ONLY for an isolated, newly created, unpublished directory. No caller
    // can get this instance from a normally opened journal.
    private final boolean unpublishedRecovery;
    // Live derived cache owned by an exclusive authoritative WAL. Every new
    // PlacementJournal clears and rebuilds this entire directory before reads.
    // Atomic CRC-checked publication is needed for live consistency; forcing
    // each derived replacement is redundant with the authoritative WAL force.
    private final boolean rebuildableWalLive;
    // One bounded scratch area per index, shared only under lock. No cached shard
    // contents: every lookup rereads the file and verifies lengths, order and CRC.
    // Actual wide25 placement family: 3,773/4,096 shards exceed 32 KiB;
    // only 28 exceed 128 KiB. One 128 KiB scratch buffer per open index, reused
    // under the lock and released on close; larger shards still stream. The
    // existing 1 MiB minimum shard admission and 80 MiB cap are unchanged.
    private static final int BUFFER_LIMIT = 128 * 1024;
    private ByteBuffer scratch;

    private ByteBuffer scratchBuffer() {
        if (!lock.isHeldByCurrentThread()) throw new IllegalStateException("Shard lock required");
        if (scratch == null) scratch = ByteBuffer.allocate(BUFFER_LIMIT);
        return scratch.clear();
    }

    JournalShardedIndex(Path root) throws IOException { this(root,false,false); }

    static JournalShardedIndex createUnpublished(Path ownedIndexDirectory) throws IOException {
        Path staging = Files.createDirectory(ownedIndexDirectory.resolve(".unpublished"));
        return new JournalShardedIndex(staging,true,false);
    }

    /** Only the WAL owner may select this mode after clearing its derived files.
     * Never trust a previous instance's index; standalone and recovered-tree
     * publication behavior stays durable and unchanged. */
    static JournalShardedIndex openRebuildableWalLive(Path ownedIndexDirectory,FileLock authority)throws IOException{
        Objects.requireNonNull(authority,"exclusive authoritative WAL lock");
        if(!authority.isValid()||authority.isShared())throw new IOException("Rebuildable index requires valid exclusive WAL ownership");
        if(!Files.isDirectory(ownedIndexDirectory,LinkOption.NOFOLLOW_LINKS))throw new IOException("Rebuildable owned index directory missing");
        try(var entries=Files.list(ownedIndexDirectory)){if(entries.findAny().isPresent())throw new IOException("Rebuildable index requires cleared owned directory");}
        return new JournalShardedIndex(ownedIndexDirectory,false,true);
    }
    private JournalShardedIndex(Path root, boolean unpublishedRecovery,boolean rebuildableWalLive) throws IOException {
        this.unpublishedRecovery=unpublishedRecovery;
        this.rebuildableWalLive=rebuildableWalLive;
        this.root = Objects.requireNonNull(root, "root").toAbsolutePath().normalize();
        FileStore expectedStore = prepareOwnedRoot(this.root);
        removeAbandonedTemporaryFiles(this.root, expectedStore);
        totalBytes = measureBytes(this.root, expectedStore);
        if (totalBytes > MAX_TOTAL_BYTES)
            throw new JournalCapacityException("Journal shard index exceeds total disk quota");
    }

    void requirePrivateRecoveryIndex() throws IOException {
        lock.lock();
        try {
            ensureOpen();
            if (!unpublishedRecovery || !root.getFileName().toString().equals(".unpublished"))
                throw new IOException("Target replay batch requires unpublished recovery index");
        } finally { lock.unlock(); }
    }

    byte[] get(String family, String key) throws IOException {
        validateIdentity(family, key);
        Path path = shardPath(family, shardId(family, key));
        JournalShardGate.Lease shardLease = JournalShardGate.acquire(path);
        try {
            lock.lock();
            try {
                ensureOpen();
                byte[] value = readShard(path).get(key);
                return value == null ? null : value.clone();
            } finally {
                lock.unlock();
            }
        } finally {
            shardLease.close();
        }
    }

    boolean contains(String family, String key) throws IOException {
        return get(family, key) != null;
    }

    boolean putIfAbsent(String family, String key, byte[] value) throws IOException {
        validateIdentity(family, key);
        validateValue(value);
        Path path = shardPath(family, shardId(family, key));
        JournalShardGate.Lease shardLease = JournalShardGate.acquire(path,
                Integer.BYTES * 2L + key.getBytes(StandardCharsets.UTF_8).length + (long) value.length);
        try {
            lock.lock();
            try {
                ensureOpen();
                TreeMap<String, byte[]> shard = readShard(path);
                if (shard.containsKey(key)) return false;
                shard.put(key, value.clone());
                publishShard(path, shard);
                return true;
            } finally {
                lock.unlock();
            }
        } finally {
            shardLease.close();
        }
    }

    /**
     * Checks a group of ordered writes against the final projected shard/root quotas without
     * publishing anything. Each affected shard is materialized only once and released before
     * the next shard is loaded.
     */
    void preflightBatch(List<Mutation> mutations) throws IOException {
        Objects.requireNonNull(mutations, "mutations");
        if (mutations.isEmpty()) return;

        Map<Path, List<Mutation>> byShard = new HashMap<>();
        Map<Path, Long> incomingBytesByShard = new HashMap<>();
        for (Mutation mutation : mutations) {
            Objects.requireNonNull(mutation, "mutation");
            validateIdentity(mutation.family, mutation.key);
            validateValue(mutation.value);
            Path path = shardPath(mutation.family, shardId(mutation.family, mutation.key));
            byShard.computeIfAbsent(path, ignored -> new ArrayList<>()).add(mutation);
            long mutationBytes = Integer.BYTES * 2L
                    + mutation.key.getBytes(StandardCharsets.UTF_8).length + (long) mutation.value.length;
            try {
                incomingBytesByShard.merge(path, mutationBytes, Math::addExact);
            } catch (ArithmeticException overflow) {
                throw new IOException("Journal shard batch size estimate overflow", overflow);
            }
        }

        JournalShardGate.Lease shardLease = JournalShardGate.acquireForBatch(incomingBytesByShard);
        try {
            lock.lock();
            try {
                ensureOpen();
                Map<Path, List<Long>> intermediateShardSizes = new HashMap<>();
                Map<Path, Long> initialShardSizes = new HashMap<>();
                for (Map.Entry<Path, List<Mutation>> group : byShard.entrySet()) {
                    Path path = group.getKey();
                    validateShardPath(path);
                    TreeMap<String, byte[]> shard = readShard(path);
                    long oldSize = JournalFileSystem.exists(path) ? Files.size(path) : 0L;
                    initialShardSizes.put(path, oldSize);
                    List<Long> sizes = new ArrayList<>(group.getValue().size());
                    for (Mutation mutation : group.getValue()) {
                        if (mutation.onlyIfAbsent) shard.putIfAbsent(mutation.key, mutation.value);
                        else shard.put(mutation.key, mutation.value);
                        if (shard.size() > MAX_SHARD_ENTRIES)
                            throw new JournalCapacityException("Journal shard entry quota exceeded during preflight");
                        long newSize = HEADER_BYTES + encodedPayloadLength(shard) + TRAILER_BYTES;
                        if (newSize > MAX_SHARD_BYTES)
                            throw new JournalCapacityException("Journal shard byte quota exceeded during preflight");
                        sizes.add(newSize);
                    }
                    intermediateShardSizes.put(path, sizes);
                }

                // Replay the exact mutation order because every actual put creates a temporary
                // replacement while the previous committed shard is still present.
                long projectedTotal = totalBytes;
                Map<Path, Long> currentShardSizes = new HashMap<>(initialShardSizes);
                Map<Path, Integer> positions = new HashMap<>();
                List<JournalDiskBudget.Lease> committedAdmissions = new ArrayList<>();
                try {
                    for (Mutation mutation : mutations) {
                        Path path = shardPath(mutation.family, shardId(mutation.family, mutation.key));
                        int position = positions.getOrDefault(path, 0);
                        long newSize = intermediateShardSizes.get(path).get(position);
                        positions.put(path, position + 1);
                        long oldSize = currentShardSizes.get(path);
                        if (oldSize > projectedTotal || newSize > MAX_TOTAL_BYTES - projectedTotal)
                            throw new JournalCapacityException("Journal shard index replacement peak quota exceeded during preflight");

                        // Publication replaces the old shard atomically, so the old bytes and
                        // complete new temporary file coexist. Admit that exact physical peak
                        // before the authoritative WAL frame is appended. Retain committed
                        // growth reservations across the batch so successive shards cannot each
                        // independently spend the same FileStore headroom.
                        Path parent = path.getParent();
                        Files.createDirectories(parent);
                        long committedGrowth = Math.max(0L, newSize - oldSize);
                        committedAdmissions.add(JournalDiskBudget.reserveCommitted(parent, committedGrowth));
                        JournalDiskBudget.Lease temporary =
                                JournalDiskBudget.reserveTransient(parent, newSize);
                        // Admission only: publishBatch performs the actual serialized write.
                        temporary.close();

                        projectedTotal = projectedTotal - oldSize + newSize;
                        currentShardSizes.put(path, newSize);
                    }
                } finally {
                    for (JournalDiskBudget.Lease admission : committedAdmissions) admission.close();
                }
            } finally {
                lock.unlock();
            }
        } finally {
            shardLease.close();
        }
    }

    static final class Mutation {
        private final String family;
        private final String key;
        private final byte[] value;
        private final boolean onlyIfAbsent;

        Mutation(String family, String key, byte[] value, boolean onlyIfAbsent) {
            this.family = Objects.requireNonNull(family, "family");
            this.key = Objects.requireNonNull(key, "key");
            this.value = Objects.requireNonNull(value, "value").clone();
            this.onlyIfAbsent = onlyIfAbsent;
        }

        String family() { return family; }
        String key() { return key; }
        byte[] value() { return value.clone(); }
        boolean onlyIfAbsent() { return onlyIfAbsent; }
    }

    void put(String family, String key, byte[] value) throws IOException {
        validateIdentity(family, key);
        validateValue(value);
        Path path = shardPath(family, shardId(family, key));
        JournalShardGate.Lease shardLease = JournalShardGate.acquire(path,
                Integer.BYTES * 2L + key.getBytes(StandardCharsets.UTF_8).length + (long) value.length);
        try {
            lock.lock();
            try {
                ensureOpen();
                TreeMap<String, byte[]> shard = readShard(path);
                shard.put(key, value.clone());
                publishShard(path, shard);
            } finally {
                lock.unlock();
            }
        } finally {
            shardLease.close();
        }
    }

    int entryCount(String family) throws IOException {
        validateFamily(family);
        JournalShardGate.Lease shardLease = JournalShardGate.acquire();
        try {
            lock.lock();
            try {
                ensureOpen();
                int count = 0;
                for (int shard = 0; shard < SHARD_COUNT; shard++) {
                    Path path = shardPath(family, shard);
                    if (JournalFileSystem.exists(path)) count = Math.addExact(count, readShard(path).size());
                }
                return count;
            } catch (ArithmeticException overflow) {
                throw new IOException("Journal shard entry count overflow", overflow);
            } finally {
                lock.unlock();
            }
        } finally {
            shardLease.close();
        }
    }

    void forEach(String family, EntryConsumer consumer) throws IOException {
        validateFamily(family);
        Objects.requireNonNull(consumer, "consumer");
        JournalShardGate.Lease shardLease = JournalShardGate.acquire();
        try {
            lock.lock();
            try {
                ensureOpen();
                for (int shard = 0; shard < SHARD_COUNT; shard++) {
                    Path path = shardPath(family, shard);
                    if (!JournalFileSystem.exists(path)) continue;
                    for (Map.Entry<String, byte[]> entry : readShard(path).entrySet())
                        consumer.accept(entry.getKey(), entry.getValue().clone());
                }
            } finally {
                lock.unlock();
            }
        } finally {
            shardLease.close();
        }
    }

    /** Discards only derived projections; the caller must rebuild from the authoritative WAL/checkpoint. */
    void reset() throws IOException {
        JournalShardGate.Lease shardLease = JournalShardGate.acquire();
        try {
            lock.lock();
            try {
                ensureOpen();
                FileStore expectedStore = prepareOwnedRoot(root);
                clearOwnedTree(root, expectedStore);
                Files.createDirectories(root);
                totalBytes = 0;
            } finally {
                lock.unlock();
            }
        } finally {
            shardLease.close();
        }
    }

    /** Barrier for the exclusive startup path, not a way to relax a live shard write.
     * Always discard ALL indexes on next open; neither the private nor ready tree is a checkpoint.
     * Traversal is streamed and using NOFOLLOW; no dirty set grows with WAL length.
     * Every final file is forced and each parent directory is forced bottom-up prior to
     * the sole atomic directory publication. A force/move failure prevents journal return.
     */
    @FunctionalInterface interface RecoveryBarrierObserver {
        void before(String barrier,Path path) throws IOException;
        RecoveryBarrierObserver NONE = (barrier,path) -> {};
    }
    JournalShardedIndex publishRecoveredTree(RecoveryBarrierObserver observer) throws IOException {
        return publishRecoveredTree(observer,false);
    }
    /** Recovery publication still forces every shard and directory; the returned
     * live WAL-owned view can avoid redundant per-mutation derived durability. */
    JournalShardedIndex publishRecoveredWalLive(RecoveryBarrierObserver observer,FileLock authority)throws IOException{
        Objects.requireNonNull(authority,"exclusive authoritative WAL lock");
        if(!authority.isValid()||authority.isShared())throw new IOException("Rebuildable index requires valid exclusive WAL ownership");
        return publishRecoveredTree(observer,true);
    }
    private JournalShardedIndex publishRecoveredTree(RecoveryBarrierObserver observer,boolean rebuildableLive) throws IOException {
        lock.lock();
        try {
            ensureOpen();
            if (!unpublishedRecovery || !root.getFileName().toString().equals(".unpublished"))
                throw new IllegalStateException("Only a new private derived index can be published");
            Path container=root.getParent(), ready=container.resolve(".ready");
            if (JournalFileSystem.exists(ready,LinkOption.NOFOLLOW_LINKS))
                throw new IOException("Recovered index destination already exists");
            FileStore store=Files.getFileStore(container);
            Files.walkFileTree(root,new SimpleFileVisitor<>() {
                @Override public FileVisitResult preVisitDirectory(Path dir,BasicFileAttributes a)throws IOException {
                    Path r=root.relativize(dir);
                    if (a.isSymbolicLink() || !a.isDirectory() || (!dir.equals(root) &&
                        (r.getNameCount()>2 || !FAMILY.matcher(r.getName(0).toString()).matches()
                         || (r.getNameCount()==2 && !r.getName(1).toString().matches("[0-9a-f]{2}")))))
                        throw new IOException("Unexpected recovered directory: "+dir);
                    requireSameFileStore(dir,store);return FileVisitResult.CONTINUE;
                }
                @Override public FileVisitResult visitFile(Path file,BasicFileAttributes a)throws IOException {
                    if(a.isSymbolicLink()||!a.isRegularFile()||root.relativize(file).getNameCount()!=3
                      || !file.getFileName().toString().matches("[0-9a-f]{2}\\.idx"))
                        throw new IOException("Unexpected recovered shard: "+file);
                    requireSameFileStore(file,store);
                    observer.before("shard-force",file);
                    try(var chan=FileChannel.open(file,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){chan.force(true);}
                    return FileVisitResult.CONTINUE;
                }
                @Override public FileVisitResult postVisitDirectory(Path dir,IOException failure)throws IOException{
                    if(failure!=null)throw failure;
                    observer.before(dir.equals(root)?"staging-root-force":
                            root.relativize(dir).getNameCount()==1?"family-directory-force":"shard-directory-force",dir);
                    forceDirectory(dir);return FileVisitResult.CONTINUE;
                }
            });
            observer.before("atomic-move",root);
            Files.move(root,ready,StandardCopyOption.ATOMIC_MOVE);
            observer.before("index-container-force",container);forceDirectory(container);
            observer.before("journal-parent-force",container.getParent());forceDirectory(container.getParent());
            closed=true;scratch=null;
            // Do not leak the special publication mode into any live WAL append.
            observer.before("ready-open",ready);
            return new JournalShardedIndex(ready,false,rebuildableLive);
        } finally {lock.unlock();}
    }

    Path shardPathForTest(String family, String key) throws IOException {
        validateIdentity(family, key);
        return shardPath(family, shardId(family, key));
    }

    private void publishShard(Path destination, TreeMap<String, byte[]> entries) throws IOException {
        if (entries.size() > MAX_SHARD_ENTRIES)
            throw new JournalCapacityException("Journal shard entry quota exceeded");

        long payloadLength = encodedPayloadLength(entries);
        long newSize = HEADER_BYTES + payloadLength + TRAILER_BYTES;
        if (newSize > MAX_SHARD_BYTES)
            throw new JournalCapacityException("Journal shard byte quota exceeded");
        long oldSize = JournalFileSystem.exists(destination) ? Files.size(destination) : 0L;
        if (oldSize > totalBytes || newSize > MAX_TOTAL_BYTES - totalBytes)
            throw new JournalCapacityException("Journal shard index total disk quota exceeded");

        ByteBuffer header = ByteBuffer.allocate(HEADER_BYTES)
                .putInt(MAGIC).putInt(VERSION).putInt(entries.size()).putInt((int) payloadLength);
        header.flip();
        CRC32C crc = new CRC32C();
        Path parent = destination.getParent();
        Files.createDirectories(parent);
        long committedGrowth = Math.max(0L, newSize - oldSize);
        JournalDiskBudget.Lease committedReservation =
                JournalDiskBudget.reserveCommitted(parent, committedGrowth);
        JournalDiskBudget.Lease diskReservation;
        try {
            // The replacement temp coexists with the old shard until the atomic move.
            diskReservation = JournalDiskBudget.reserveTransient(parent, newSize);
        } catch (IOException | RuntimeException | Error admissionFailure) {
            committedReservation.close();
            throw admissionFailure;
        }
        Path temporary = null;
        boolean published = false;
        boolean reconciledAfterFailure = false;
        Throwable primaryFailure = null;
        try {
            temporary = Files.createTempFile(parent, destination.getFileName().toString(), ".tmp");
            try (FileChannel output = FileChannel.open(temporary,
                    StandardOpenOption.WRITE, StandardOpenOption.TRUNCATE_EXISTING)) {
                // Pack small shards in one bounded write. Large values keep the streaming path.
                if (newSize <= BUFFER_LIMIT) {
                    ByteBuffer packed = scratchBuffer().limit((int) newSize).put(header);
                    for (var entry : entries.entrySet()) {
                        byte[] key = entry.getKey().getBytes(StandardCharsets.UTF_8);
                        byte[] value = entry.getValue();
                        packed.putInt(key.length).putInt(value.length).put(key).put(value);
                    }
                    crc.update(packed.array(), 0, packed.position());
                    packed.putInt((int) crc.getValue()).flip();
                    writeFully(output, packed);
                } else {
                    writeChecked(output, crc, header);
                    for (Map.Entry<String, byte[]> entry : entries.entrySet()) {
                        byte[] key = entry.getKey().getBytes(StandardCharsets.UTF_8);
                        byte[] value = entry.getValue();
                        ByteBuffer lengths = ByteBuffer.allocate(Integer.BYTES * 2)
                                .putInt(key.length).putInt(value.length);
                        lengths.flip();
                        writeChecked(output, crc, lengths);
                        writeChecked(output, crc, ByteBuffer.wrap(key));
                        writeChecked(output, crc, ByteBuffer.wrap(value));
                    }
                    ByteBuffer trailer = ByteBuffer.allocate(TRAILER_BYTES).putInt((int) crc.getValue());
                    trailer.flip();
                    writeFully(output, trailer);
                }
                if (output.size() != newSize)
                    throw new IOException("Journal shard encoded size changed during publication");
                if (!unpublishedRecovery && !rebuildableWalLive) output.force(true);
            }
            try {
                Files.move(temporary, destination, StandardCopyOption.ATOMIC_MOVE,
                        StandardCopyOption.REPLACE_EXISTING);
            } catch (AtomicMoveNotSupportedException unsupported) {
                throw new IOException("Atomic journal shard replacement is not supported", unsupported);
            }
            published = true;
            totalBytes += newSize - oldSize;
            if (!unpublishedRecovery && !rebuildableWalLive) forceDirectory(parent);
            JournalCommittedDiskUsage.adjustCommitted(destination, newSize - oldSize);
        } catch (IOException | RuntimeException | Error failure) {
            primaryFailure = failure;
            if (published) {
                try {
                    JournalCommittedDiskUsage.reconcileRoot();
                    reconciledAfterFailure = true;
                } catch (IOException inventoryFailure) {
                    failure.addSuppressed(inventoryFailure);
                }
            }
            throw failure;
        } finally {
            try {
                if (!published && temporary != null) {
                    try {
                        deleteTemporaryFileOrRetain(temporary, diskReservation, primaryFailure);
                    } catch (IOException | RuntimeException | Error cleanupFailure) {
                        committedReservation.retain();
                        throw cleanupFailure;
                    }
                    try {
                        if (JournalFileSystem.exists(temporary, LinkOption.NOFOLLOW_LINKS))
                            committedReservation.retain();
                    } catch (IOException uncertainCleanup) {
                        committedReservation.retain();
                        if (primaryFailure != null) primaryFailure.addSuppressed(uncertainCleanup);
                        else throw uncertainCleanup;
                    }
                }
            } finally {
                if (published && primaryFailure != null && !reconciledAfterFailure)
                    committedReservation.retain();
                committedReservation.close();
                diskReservation.close();
            }
        }
    }

    /** Deletes an unpublished shard temp and retains its reservation if absence is uncertain. */
    static void deleteTemporaryFileOrRetain(Path temporary, JournalDiskBudget.Lease reservation,
                                            Throwable primaryFailure) throws IOException {
        try {
            Files.deleteIfExists(temporary);
            if (!Files.notExists(temporary, LinkOption.NOFOLLOW_LINKS))
                throw new IOException("Could not verify deletion of journal shard temp: " + temporary);
        } catch (IOException | RuntimeException | Error cleanupFailure) {
            reservation.retain();
            if (primaryFailure != null) primaryFailure.addSuppressed(cleanupFailure);
            else throw cleanupFailure;
        }
    }

    private static long encodedPayloadLength(TreeMap<String, byte[]> entries) throws IOException {
        long payloadLength = 0;
        try {
            for (Map.Entry<String, byte[]> entry : entries.entrySet()) {
                byte[] key = entry.getKey().getBytes(StandardCharsets.UTF_8);
                byte[] value = entry.getValue();
                if (key.length == 0 || key.length > MAX_KEY_BYTES)
                    throw new IOException("Journal shard key length outside accepted range");
                validateValue(value);
                payloadLength = Math.addExact(payloadLength,
                        Integer.BYTES * 2L + key.length + (long) value.length);
                if (payloadLength > MAX_SHARD_BYTES - HEADER_BYTES - TRAILER_BYTES)
                    throw new JournalCapacityException("Journal shard byte quota exceeded");
            }
        } catch (ArithmeticException overflow) {
            throw new IOException("Journal shard encoded size overflow", overflow);
        }
        return payloadLength;
    }

    private static void writeChecked(FileChannel output, CRC32C crc, ByteBuffer buffer)
            throws IOException {
        crc.update(buffer.asReadOnlyBuffer());
        writeFully(output, buffer);
    }

    private DataInputStream openShard(Path path, long size) throws IOException {
        if (size > BUFFER_LIMIT)
            return new DataInputStream(new BufferedInputStream(Files.newInputStream(path), 8192));
        ByteBuffer bytes = scratchBuffer().limit((int) size);
        try (FileChannel input = FileChannel.open(path, StandardOpenOption.READ)) {
            while (bytes.hasRemaining()) {
                if (input.read(bytes) <= 0) throw new IOException("Short shard read: " + path);
            }
            if (input.size() != size) throw new IOException("Shard size changed: " + path);
        }
        return new DataInputStream(new java.io.ByteArrayInputStream(bytes.array(), 0, (int) size));
    }

    private TreeMap<String, byte[]> readShard(Path path) throws IOException {
        TreeMap<String, byte[]> result = new TreeMap<>();
        if (!JournalFileSystem.exists(path)) return result;
        long size = Files.size(path);
        if (size < HEADER_BYTES + TRAILER_BYTES || size > MAX_SHARD_BYTES)
            throw new IOException("Journal shard file size outside accepted range: " + path);

        CRC32C crc = new CRC32C();
        try (DataInputStream input = openShard(path, size)) {
            byte[] headerBytes = new byte[HEADER_BYTES];
            input.readFully(headerBytes);
            crc.update(headerBytes, 0, headerBytes.length);
            ByteBuffer header = ByteBuffer.wrap(headerBytes);
            int magic = header.getInt();
            int version = header.getInt();
            int count = header.getInt();
            int payloadLength = header.getInt();
            if (magic != MAGIC || version != VERSION || count < 0 || count > MAX_SHARD_ENTRIES
                    || payloadLength < 0 || size != HEADER_BYTES + (long) payloadLength + TRAILER_BYTES)
                throw new IOException("Invalid journal shard header: " + path);

            byte[] lengthsBytes = new byte[Integer.BYTES * 2];
            ByteBuffer lengths = ByteBuffer.wrap(lengthsBytes);
            long consumedPayloadBytes = 0;
            String previous = null;
            for (int index = 0; index < count; index++) {
                if (payloadLength - consumedPayloadBytes < Integer.BYTES * 2L)
                    throw new IOException("Journal shard entry lengths exceed declared payload: " + path);
                input.readFully(lengthsBytes);
                crc.update(lengthsBytes, 0, lengthsBytes.length);
                lengths.clear();
                int keyLength = lengths.getInt();
                int valueLength = lengths.getInt();
                consumedPayloadBytes += lengthsBytes.length;
                if (keyLength <= 0 || keyLength > MAX_KEY_BYTES
                        || valueLength < 0 || valueLength > MAX_VALUE_BYTES
                        || keyLength + (long) valueLength > payloadLength - consumedPayloadBytes)
                    throw new IOException("Invalid journal shard entry length: " + path);

                byte[] keyBytes = new byte[keyLength];
                byte[] value = new byte[valueLength];
                input.readFully(keyBytes);
                input.readFully(value);
                crc.update(keyBytes, 0, keyBytes.length);
                crc.update(value, 0, value.length);
                consumedPayloadBytes += keyLength + (long) valueLength;

                String key = decodeKey(keyBytes);
                if (previous != null && previous.compareTo(key) >= 0)
                    throw new IOException("Journal shard keys are duplicated or unordered: " + path);
                previous = key;
                result.put(key, value);
            }
            if (consumedPayloadBytes != payloadLength)
                throw new IOException("Journal shard payload length does not match its entries: " + path);
            int expected = input.readInt();
            if ((int) crc.getValue() != expected)
                throw new IOException("Journal shard CRC32C integrity check failed: " + path);
            if (input.read() != -1)
                throw new IOException("Trailing bytes in journal shard: " + path);
        } catch (EOFException truncated) {
            throw new IOException("Truncated journal shard payload: " + path, truncated);
        }
        if (Files.size(path) != size) throw new IOException("Journal shard changed while being read");
        return result;
    }

    private Path shardPath(String family, int shard) {
        String high = java.util.HexFormat.of().toHexDigits((byte) (shard >>> 8));
        String low = java.util.HexFormat.of().toHexDigits((byte) shard) + ".idx";
        return root.resolve(family).resolve(high).resolve(low);
    }

    private static int shardId(String family, String key) throws IOException {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            digest.update(family.getBytes(StandardCharsets.UTF_8));
            digest.update((byte) 0);
            byte[] hash = digest.digest(key.getBytes(StandardCharsets.UTF_8));
            return ((hash[0] & 0xff) << 4) | ((hash[1] & 0xf0) >>> 4);
        } catch (NoSuchAlgorithmException impossible) {
            throw new IOException("SHA-256 is unavailable", impossible);
        }
    }

    private static void validateIdentity(String family, String key) throws IOException {
        validateFamily(family);
        Objects.requireNonNull(key, "key");
        int length = key.getBytes(StandardCharsets.UTF_8).length;
        if (length == 0 || length > MAX_KEY_BYTES)
            throw new IOException("Journal shard key length outside accepted range");
    }

    private static final java.util.regex.Pattern FAMILY =
            java.util.regex.Pattern.compile("[a-z][a-z0-9_-]{0,31}");

    private static void validateFamily(String family) throws IOException {
        if (family == null || !FAMILY.matcher(family).matches())
            throw new IOException("Invalid journal shard family name");
    }

    private static void validateValue(byte[] value) throws IOException {
        if (value == null || value.length > MAX_VALUE_BYTES)
            throw new IOException("Journal shard value length outside accepted range");
    }

    private static String decodeKey(byte[] bytes) throws IOException {
        try {
            return StandardCharsets.UTF_8.newDecoder()
                    .onMalformedInput(CodingErrorAction.REPORT)
                    .onUnmappableCharacter(CodingErrorAction.REPORT)
                    .decode(ByteBuffer.wrap(bytes)).toString();
        } catch (CharacterCodingException malformed) {
            throw new IOException("Invalid UTF-8 key in journal shard", malformed);
        }
    }

    /**
     * Atomic shard publication writes temporary siblings ending in .tmp. A process crash
     * before the atomic rename can leave these unpublished files behind. They are never
     * authoritative and must be removed before disk-quota accounting on reopen.
     */
    private static FileStore prepareOwnedRoot(Path root) throws IOException {
        Path parent = root.getParent();
        if (parent == null) throw new IOException("Journal shard index root has no parent");
        Files.createDirectories(parent);
        if (!JournalFileSystem.exists(root, LinkOption.NOFOLLOW_LINKS)) Files.createDirectory(root);
        BasicFileAttributes attributes = Files.readAttributes(
                root, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS);
        if (attributes.isSymbolicLink() || !attributes.isDirectory())
            throw new IOException("Journal shard index root is not a real directory: " + root);
        FileStore expectedStore = Files.getFileStore(parent);
        requireSameFileStore(root, expectedStore);
        return expectedStore;
    }

    private void validateShardPath(Path shard) throws IOException {
        Path parent = shard.getParent();
        while (parent != null && parent.startsWith(root)) {
            if (JournalFileSystem.exists(parent, LinkOption.NOFOLLOW_LINKS)) {
                BasicFileAttributes attributes = Files.readAttributes(
                        parent, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS);
                if (attributes.isSymbolicLink() || !attributes.isDirectory())
                    throw new IOException("Journal shard path contains a non-directory entry: " + parent);
            }
            if (parent.equals(root)) break;
            parent = parent.getParent();
        }
        if (JournalFileSystem.exists(shard, LinkOption.NOFOLLOW_LINKS)) {
            BasicFileAttributes attributes = Files.readAttributes(
                    shard, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS);
            if (attributes.isSymbolicLink() || !attributes.isRegularFile())
                throw new IOException("Journal shard path contains a non-regular entry: " + shard);
        }
    }

    private static void validateOwnedTree(Path root, FileStore expectedStore) throws IOException {
        Files.walkFileTree(root, new SimpleFileVisitor<>() {
            @Override
            public FileVisitResult preVisitDirectory(Path directory, BasicFileAttributes attributes)
                    throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isDirectory())
                    throw new IOException("Journal shard index contains a non-directory entry: " + directory);
                requireSameFileStore(directory, expectedStore);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFile(Path file, BasicFileAttributes attributes) throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isRegularFile())
                    throw new IOException("Journal shard index contains a non-regular entry: " + file);
                requireSameFileStore(file, expectedStore);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFileFailed(Path file, IOException failure) throws IOException {
                throw failure;
            }
        });
    }

    private static void removeAbandonedTemporaryFiles(Path root, FileStore expectedStore)
            throws IOException {
        validateOwnedTree(root, expectedStore);
        Files.walkFileTree(root, new SimpleFileVisitor<>() {
            @Override
            public FileVisitResult preVisitDirectory(Path directory, BasicFileAttributes attributes)
                    throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isDirectory())
                    throw new IOException("Journal shard index changed during temp cleanup: " + directory);
                requireSameFileStore(directory, expectedStore);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFile(Path file, BasicFileAttributes attributes) throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isRegularFile())
                    throw new IOException("Journal shard index changed during temp cleanup: " + file);
                requireSameFileStore(file, expectedStore);
                if (file.getFileName().toString().matches("[0-9a-f]{2}\\.idx.*\\.tmp"))
                    Files.delete(file);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFileFailed(Path file, IOException failure) throws IOException {
                throw failure;
            }
        });
    }

    private static long measureBytes(Path root, FileStore expectedStore) throws IOException {
        long[] total = {0L};
        Files.walkFileTree(root, new SimpleFileVisitor<>() {
            @Override
            public FileVisitResult preVisitDirectory(Path directory, BasicFileAttributes attributes)
                    throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isDirectory())
                    throw new IOException("Journal shard index contains a non-directory entry: " + directory);
                requireSameFileStore(directory, expectedStore);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFile(Path file, BasicFileAttributes attributes) throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isRegularFile())
                    throw new IOException("Journal shard index contains a non-regular entry: " + file);
                requireSameFileStore(file, expectedStore);
                long size = attributes.size();
                if (size > MAX_TOTAL_BYTES - total[0])
                    throw new JournalCapacityException("Journal shard index total disk quota exceeded");
                total[0] += size;
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFileFailed(Path file, IOException failure) throws IOException {
                throw failure;
            }
        });
        return total[0];
    }

    private static void clearOwnedTree(Path root, FileStore expectedStore) throws IOException {
        validateOwnedTree(root, expectedStore);
        Files.walkFileTree(root, new SimpleFileVisitor<>() {
            @Override
            public FileVisitResult preVisitDirectory(Path directory, BasicFileAttributes attributes)
                    throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isDirectory())
                    throw new IOException("Journal shard index changed during reset: " + directory);
                requireSameFileStore(directory, expectedStore);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFile(Path file, BasicFileAttributes attributes) throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isRegularFile())
                    throw new IOException("Journal shard index changed during reset: " + file);
                requireSameFileStore(file, expectedStore);
                Files.delete(file);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFileFailed(Path file, IOException failure) throws IOException {
                throw failure;
            }

            @Override
            public FileVisitResult postVisitDirectory(Path directory, IOException failure) throws IOException {
                if (failure != null) throw failure;
                Files.delete(directory);
                return FileVisitResult.CONTINUE;
            }
        });
    }

    private static void requireSameFileStore(Path path, FileStore expectedStore) throws IOException {
        if (!expectedStore.equals(Files.getFileStore(path)))
            throw new IOException("Journal shard index crosses a FileStore boundary: " + path);
    }

    private static void writeFully(FileChannel channel, ByteBuffer buffer) throws IOException {
        while (buffer.hasRemaining()) channel.write(buffer);
    }

    private static void forceDirectory(Path directory) throws IOException {
        try (FileChannel channel = FileChannel.open(directory, StandardOpenOption.READ)) {
            channel.force(true);
        }
    }

    private void ensureOpen() throws IOException {
        if (closed) throw new IOException("Journal sharded index is closed");
    }

    @Override
    public void close() {
        lock.lock();
        try { closed = true; scratch = null; }
        finally { lock.unlock(); }
    }

    @FunctionalInterface
    interface EntryConsumer {
        void accept(String key, byte[] value) throws IOException;
    }
}
