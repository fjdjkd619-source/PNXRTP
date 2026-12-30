package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;

import java.io.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.channels.OverlappingFileLockException;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.*;
import java.util.concurrent.locks.ReentrantLock;
import java.util.zip.CRC32C;

import static java.nio.file.StandardOpenOption.*;

/**
 * Append-only, fsync-before-return WAL. Only a provably incomplete final frame is truncated;
 * complete-frame corruption fails closed and preserves the original journal.
 * Frame: magic, payload length, payload, CRC32C(payload). All values are explicit and versioned.
 */
public final class PlacementJournal implements AutoCloseable {
    private static final int MAGIC = 0x50584A31; // PXJ1
    private static final int VERSION = 4;
    private static final int HEADER_BYTES = 8;
    private static final int TRAILER_BYTES = 4;
    private static final int MAX_FRAME = 64 * 1024 * 1024;
    private static final long MAX_COMPACTION_MARKER_BYTES = 64L;
    // Durable placement retention is bounded by the disk-backed shard quota.
    private static final int MAX_RETAINED_ANCHORS = 100_000;
    private static final int MAX_RETAINED_APPLIED_CHUNKS = 100_000;
    private static final int MAX_RETAINED_ENTITY_UUIDS = 100_000;
    private static final int MAX_TARGET_INDEX_ENTRIES = JournalTargetIndex.MAX_TARGET_ENTRIES;
    private static final int TARGET_ID_BYTES = 32;
    // Maintenance cadence, not a lifetime identity limit. Compaction cannot discard unique
    // committed placements. The disk-backed spool, checkpoint codec and disk/shard quotas
    // retain their independent hard bounds.
    private static final int COMPACTION_EVENT_INTERVAL = 450_000;
    private static final int MAX_WORLD_KEY_BYTES = 256;
    private static final long MAX_RETAINED_IDENTITY_BYTES = 32L * 1024 * 1024;
    private static final byte PLACEMENT = 1, ANCHOR_COMPLETE = 2, ANCHOR_STARTED = 3, CHUNK_APPLIED = 4;

    private final Path path;
    private final GenerationPolicyReceipt.Identity boundPolicy;
    // Guarded by the journal lock (or exclusive startup recovery).
    private String boundWorldKey;
    private final Path checkpointPath;
    private final Path compactionMarkerPath;
    private final Path scratchDirectory;
    private final Path indexDirectory;
    private final FileChannel channel;
    private final FileLock processLock;
    private final ReentrantLock lock = new ReentrantLock();
    private JournalEventSpool history;
    private JournalShardedIndex placementStore;
    private JournalTargetIndex targetIndex;
    private RecoveryTargetBatch recoveryTargetBatch;
    private int placementCount;
    private int retainedEntityOwnerCount;
    private int startedAnchorCount;
    private int completedAnchorCount;
    private int appliedChunkCount;
    private long nextSequence = 1;
    // The spool is ordered by authoritative sequence. Live append deduplicates
    // placement/start/completion identity and grouped settled ACKs; legacy or
    // recovered repeated identities retain the external-sort fallback.
    private boolean historyNeedsIdentityDedup;
    private long retainedTargetIndexEntries;
    private long retainedIdentityBytes;
    private long checkpointWatermark;
    private IOException automaticCompactionFailure;
    private long recoveryDurationNanos;
    private long recoveredTailBytes;
    private boolean closed;
    private boolean poisoned;
    private final boolean useRebuildableWalLive;

    /** Rebuilds nonempty derived indexes privately from authoritative WAL/checkpoint,
     * forces each final shard and directory before atomic publication, then keeps
     * WAL-first live derived consistency; the authoritative WAL remains forced
     * before every return. Never trusts a previously published index. */
    public PlacementJournal(Path path) throws IOException { this(path,true); }

    /** Package-private comparison path retains the conservative per-mutation replay. */
    PlacementJournal(Path path,boolean groupedDerivedRecovery) throws IOException {
        this(path,groupedDerivedRecovery,JournalShardedIndex.RecoveryBarrierObserver.NONE);
    }
    PlacementJournal(Path path,boolean groupedDerivedRecovery,
                     JournalShardedIndex.RecoveryBarrierObserver recoveryObserver) throws IOException {
        this(path, groupedDerivedRecovery, recoveryObserver, false, null,false);
    }

    /** Package-private coalesced-v4 replay experiment. No production caller can select it.
     * Only complete WAL-only inputs, block-only placements, and ordinary compact metadata events.
     * Complex/older records, checkpoints, in-progress compaction or torn tails refuse; they are
     * never discarded or silently skipped. The normal public constructor remains unchanged. */
    static PlacementJournal openBlockOnlyCopyForTest(Path path) throws IOException {
        return new PlacementJournal(path, false, JournalShardedIndex.RecoveryBarrierObserver.NONE, true, null,false);
    }
    /**
     * Open only an already independently published immutable-base policy
     * receipt. This does not bind a legacy world, create a receipt, or establish
     * fresh-world provenance. The production generator has no caller yet.
     */
    public static PlacementJournal openPolicyBound(Path path,GenerationPolicyReceipt.Identity expected)throws IOException{
        return new PlacementJournal(path,true,JournalShardedIndex.RecoveryBarrierObserver.NONE,false,
                Objects.requireNonNull(expected,"expected"),false);
    }
    /** Explicit prebound new-world immutable-base-v1, with ordinary WAL-derived live index. */
    public static PlacementJournal openNewWorldImmutableBound(Path path,GenerationPolicyReceipt.Identity expected)throws IOException{
        return new PlacementJournal(path,true,JournalShardedIndex.RecoveryBarrierObserver.NONE,false,Objects.requireNonNull(expected,"expected"),true);
    }
    @SuppressWarnings("try") // recoveryScope deliberately owns the recovery lease for its lexical lifetime.
    private PlacementJournal(Path path,boolean groupedDerivedRecovery,
                     JournalShardedIndex.RecoveryBarrierObserver recoveryObserver, boolean blockOnly,
                     GenerationPolicyReceipt.Identity boundPolicy,boolean newWorldImmutable) throws IOException {
        this.path = Objects.requireNonNull(path, "path");
        this.boundPolicy=boundPolicy;
        if(newWorldImmutable&&(boundPolicy==null||blockOnly))throw new IOException("New-world immutable WAL requires exact receipt and ordinary replay");
        this.useRebuildableWalLive=boundPolicy==null&&!blockOnly||newWorldImmutable;
        verifyPolicyReceipt();
        this.checkpointPath = path.resolveSibling(path.getFileName() + ".checkpoint");
        this.compactionMarkerPath = path.resolveSibling(path.getFileName() + ".compact");
        this.scratchDirectory = path.resolveSibling(path.getFileName() + ".scratch");
        this.indexDirectory = path.resolveSibling(path.getFileName() + ".indexes");
        Path parent = path.toAbsolutePath().normalize().getParent();
        if (parent == null) throw new IOException("Placement journal has no parent directory");
        Files.createDirectories(parent);
        // All world/dimension WALs share one dedicated process-wide root. Register it before
        // any disk reservation so unopened sibling WALs are included in global admission.
        JournalCommittedDiskUsage.registerRoot(parent);
        channel = boundPolicy==null ? FileChannel.open(path, CREATE, READ, WRITE)
                : FileChannel.open(path, CREATE, READ, WRITE, LinkOption.NOFOLLOW_LINKS);
        try {
            processLock = channel.tryLock();
        } catch (OverlappingFileLockException alreadyOpen) {
            channel.close();
            throw new IOException("Placement journal is already open in this process: " + path, alreadyOpen);
        }
        if (processLock == null) {
            channel.close();
            throw new IOException("Placement journal is locked by another process: " + path);
        }
        JournalMaintenanceGate.Lease maintenanceLease = null;
        try {
            // Future receipt publication must share this WAL lock. Reject a policy
            // appearing after the first check before touching existing derived data.
            verifyPolicyReceipt();
            // Recovery may replay a large checkpoint/WAL and rebuild every derived index.
            // Serialize cleanup/recovery with compaction and checkpoint publication. Cleanup
            // is deletion-only and runs before reacquiring the 1.5 GiB envelope, so retained
            // reservations for verified-deleted scratch cannot block the recovery that clears it.
            boolean empty = hasNoRecoveryInput();
            maintenanceLease = JournalMaintenanceGate.acquireForRecovery();
            if (blockOnly && (JournalFileSystem.exists(checkpointPath, LinkOption.NOFOLLOW_LINKS)
                    || JournalFileSystem.exists(compactionMarkerPath, LinkOption.NOFOLLOW_LINKS)))
                throw new IOException("Block-only replay requires a WAL-only copy without checkpoint/marker");
            if (empty && !hasNoRecoveryInput())
                throw new IOException("Recovery input changed while awaiting journal admission");
            // Scratch files are never authoritative. The exclusive WAL lock makes it safe
            // to discard residue from an interrupted compaction before rebuilding history.
            // Only the explicit receipt-bound immutable profile owns these publication names.
            // Old forced or partial temporaries never authorize replay or WAL truncation.
            if (boundPolicy != null && useRebuildableWalLive) clearAbandonedRotationTemporaries();
            clearScratchDirectory(scratchDirectory);
            JournalDiskBudget.releaseRetainedUnder(scratchDirectory);
            JournalCommittedDiskUsage.registerActiveScratch(scratchDirectory);
            clearDerivedIndexDirectory(indexDirectory);
            JournalDiskBudget.releaseRetainedUnder(indexDirectory);
            maintenanceLease.reserveForRecovery(path, empty || blockOnly
                    ? 16L * 1024L * 1024L : 1060L * 1024L * 1024L);
            // Reconcile once after startup cleanup and before recovery writes. This captures
            // every unopened sibling WAL while excluding this world's active scratch tree.
            JournalCommittedDiskUsage.reconcileRoot();
            boolean group = groupedDerivedRecovery && !empty;
            // The bound immutable candidate stores only validated 32-byte spool locations.
            // Raw legacy and standalone index formats remain unchanged.
            placementStore = group ? JournalShardedIndex.createUnpublished(indexDirectory)
                                   : useRebuildableWalLive ? JournalShardedIndex.openRebuildableWalLive(indexDirectory,processLock)
                                   : new JournalShardedIndex(indexDirectory);
            targetIndex = new JournalTargetIndex(placementStore);
            history = createHistorySpool();
            if (blockOnly) {
                recoverBlockOnlyCopy();
            } else if (group) {
                // All nested replay leases are short-lived. The exclusive 1060 MiB
                // maintenance parent already covers these temporary allocations.
                // Keep publication callbacks and live writes outside the scope.
                try (var recoveryScope = maintenanceLease.borrowForRecovery()) {
                    if (useRebuildableWalLive) {
                        try (var batch = new RecoveryTargetBatch(placementStore)) {
                            recoveryTargetBatch = batch;
                            loadCheckpoint();
                            finishInterruptedCompaction();
                            recover();
                            batch.flush();
                            System.getLogger(PlacementJournal.class.getName()).log(System.Logger.Level.INFO,
                                    "Recovery target projection rows planned={0} written={1}", batch.planned(), batch.written());
                        } finally { recoveryTargetBatch = null; }
                    } else {
                        loadCheckpoint();
                        finishInterruptedCompaction();
                        recover();
                    }
                }
            } else {
                loadCheckpoint();
                finishInterruptedCompaction();
                recover();
            }
            if(group) {
                placementStore=useRebuildableWalLive ? placementStore.publishRecoveredWalLive(recoveryObserver,processLock)
                        : placementStore.publishRecoveredTree(recoveryObserver);
                targetIndex = new JournalTargetIndex(placementStore);
            }
            channel.position(channel.size());
            if(group)recoveryObserver.before("final-reconcile",indexDirectory);
            reconcileCommittedDiskUsage();
            // Reconciliation plus successful replay proves that retained WAL/checkpoint/marker
            // reservations from an earlier failed operation are no longer protecting unknown
            // bytes. Keep each journal's retained leases scoped to that journal's own paths.
            JournalDiskBudget.releaseRetainedFor(path);
            JournalDiskBudget.releaseRetainedFor(checkpointPath);
            JournalDiskBudget.releaseRetainedFor(compactionMarkerPath);
        } catch (IOException | RuntimeException | Error failure) {
            // The maintenance envelope is transient admission headroom. Uncertain files have
            // their own retained, path-scoped leases; keeping 1.5 GiB after every failed open
            // would leak capacity even when cleanup fully succeeded.
            cleanupFailedOpen(failure, history, placementStore, processLock, channel);
            JournalCommittedDiskUsage.unregisterActiveScratch(scratchDirectory);
            throw failure;
        } finally {
            if (maintenanceLease != null) maintenanceLease.close();
        }
    }

    // The exclusive process lock is held from this probe through recovery.
    private boolean hasNoRecoveryInput() throws IOException {
        return channel.size() == 0L && !JournalFileSystem.exists(checkpointPath)
                && !JournalFileSystem.exists(compactionMarkerPath);
    }

    /** Best-effort failed-construction cleanup; every resource is attempted independently. */
    static void cleanupFailedOpen(Throwable primaryFailure, JournalEventSpool history,
                                  JournalShardedIndex placementStore,
                                  java.nio.channels.FileLock processLock, FileChannel channel) {
        if (history != null) {
            try {
                history.close();
            } catch (IOException | RuntimeException | Error cleanupFailure) {
                primaryFailure.addSuppressed(cleanupFailure);
            }
        }
        if (placementStore != null) {
            try {
                placementStore.close();
            } catch (RuntimeException | Error cleanupFailure) {
                primaryFailure.addSuppressed(cleanupFailure);
            }
        }
        if (processLock != null) {
            try {
                processLock.release();
            } catch (IOException | RuntimeException | Error cleanupFailure) {
                primaryFailure.addSuppressed(cleanupFailure);
            }
        }
        if (channel != null) {
            try {
                channel.close();
            } catch (IOException | RuntimeException | Error cleanupFailure) {
                primaryFailure.addSuppressed(cleanupFailure);
            }
        }
    }

    /** Only an already verified explicit new-world immutable policy can select
     * anchor-local group staging in ordinary execution. Legacy and diagnostic
     * receipt paths retain their existing contract. */
    void requireNewWorldImmutableGrouping(String world)throws IOException{
        lock.lock();
        try{
            ensureOpen();
            if(boundPolicy==null||!useRebuildableWalLive)throw new IOException("Bound new-world immutable journal required for ordinary grouping");
            requirePolicyWorld(world);
        }finally{lock.unlock();}
    }
    private void verifyPolicyReceipt()throws IOException{
        if(boundPolicy==null)GenerationPolicyReceipt.requireLegacyUnbound(path);
        else GenerationPolicyReceipt.verifyBound(path,boundPolicy);
    }
    private void requirePolicyWorld(String worldKey)throws IOException{
        if(boundPolicy==null)return;
        if(boundWorldKey!=null){
            if(!boundWorldKey.equals(worldKey))throw new IOException("foreign world key in policy-bound journal");
            return;
        }
        try{
            String actual=java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256")
                    .digest(worldKey.getBytes(java.nio.charset.StandardCharsets.UTF_8)));
            if(!actual.equals(boundPolicy.worldKeySha256()))throw new IOException("world key hash differs from generation policy receipt");
            boundWorldKey=worldKey;
        }catch(java.security.NoSuchAlgorithmException missing){throw new AssertionError(missing);}
    }

    public long appendPlacement(PlacementRecord record) throws IOException {
        Objects.requireNonNull(record, "record");
        worldKeyBytes(record.key().worldKey());
        lock.lock();
        JournalHeapBudget.Lease targetReservation = null;
        try {
            ensureOpen();
            requirePolicyWorld(record.key().worldKey());
            String id = record.key().stableId();
            PlacementRecord old = loadPlacement(id);
            if (old != null) {
                if (sameRecord(old, record)) return sequenceOfPlacement(id);
                throw new IOException("Placement key collision with different payload: " + id);
            }
            validateEntitySpawnOwnership(id, record);
            targetReservation = JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(
                    JournalTargetIndex.MAX_MUTATION_BYTES, 3L, 64L * 1024L));
            long sequence = nextSequence;
            byte[] payload;
            List<JournalShardedIndex.Mutation> indexMutations;
            byte[] storedValue;
            long encodingWeight = JournalHeapBudget.estimateWeight(
                    MAX_FRAME, 3L, 64L * 1024L);
            JournalHeapBudget.Lease encodingReservation = JournalHeapBudget.reserve(encodingWeight);
            try {
                payload = encodePlacement(sequence, record);
                Set<ChunkPos> targets = checkedTargets(record);
                ensureEventCapacity();
                long frameBytes = HEADER_BYTES + (long) payload.length + TRAILER_BYTES;
                JournalDiskBudget.Lease walAdmission = JournalDiskBudget.reserveCommitted(path, frameBytes);
                try {
                    storedValue = planPlacementValue(payload,history.bytesWritten());
                    indexMutations = preflightPlacementIndexes(id, storedValue, record, targets);
                    appendFrame(payload, walAdmission); // durable before visible in memory / return
                    walAdmission = null; // appendFrame owns and releases or retains the lease
                } finally {
                    if (walAdmission != null) walAdmission.close();
                }
                // The exact current-format bytes are still covered by the encoding lease.
                // Reuse them rather than counting and serializing the same immutable record again.
                storedValue = appendPlacementToHistory(payload,storedValue);
            } finally {
                encodingReservation.close();
            }
            appendToPlacementStore(id, storedValue);
            placementCount++;
            try {
                publishEntitySpawnOwners(id, record);
                publishTargetPlacementIndexes(indexMutations);
            } catch (IOException | RuntimeException | Error failure) {
                poisoned = true;
                throw failure;
            }
            nextSequence++;
            return sequence;
        } finally {
            if (targetReservation != null) targetReservation.close();
            lock.unlock();
        }
    }

    private static final int TEST_GROUP_EVENTS = 32;
    private static final long TEST_GROUP_BYTES = 8L * 1024L * 1024L;
    /** Only the experimental group-local size cap, before any WAL append.
     * Other journal capacity or durability failures are deliberately not this marker. */
    static final class GroupPlanLimitException extends IOException {
        private static final long serialVersionUID=1L;
        GroupPlanLimitException(String message){super(message);}
        GroupPlanLimitException(String message,Throwable cause){super(message,cause);}
    }
    private record GroupIndexKey(String family,String key) {}
    private record PreparedPlacement(long sequence,PlacementRecord record,byte[] payload,byte[] storedValue,
                                     List<JournalShardedIndex.Mutation> mutations) {}

    /** Package-private, unselected experiment for a later explicitly staged anchor API.
     * Same-anchor only, bounded by 32 records and 8 MiB cumulative encoded plan.
     * No sequence or derived visibility before the entire authoritative group force.
     * The ordinary per-placement production API is unchanged. */
    List<Long> appendPlacementGroupForTest(List<PlacementRecord> input) throws IOException {
        Objects.requireNonNull(input,"input");
        if(input.isEmpty()||input.size()>TEST_GROUP_EVENTS)
            throw new GroupPlanLimitException("Placement group event limit");
        List<PlacementRecord> records=List.copyOf(input);
        if(records.isEmpty()||records.size()>TEST_GROUP_EVENTS)
            throw new GroupPlanLimitException("Placement group event limit");
        var first=records.getFirst().key();
        for(var record:records)if(!record.key().worldKey().equals(first.worldKey())||!record.key().anchor().equals(first.anchor()))
            throw new IllegalArgumentException("Placement group must belong to one anchor");
        lock.lock();
        try {
            ensureOpen();
            requirePolicyWorld(first.worldKey());ensureEventCapacity();
            // Includes pending row copies, encoded payload, and one independent target planner.
            var groupLease=JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(TEST_GROUP_BYTES,5L,64L*1024L)
                    +JournalHeapBudget.estimateWeight(JournalTargetIndex.MAX_MUTATION_BYTES,3L,64L*1024L));
            try {
                Map<String,PreparedPlacement> staged=new HashMap<>();
                Map<GroupIndexKey,byte[]> pendingRows=new HashMap<>();
                Map<UUID,String> pendingOwners=new HashMap<>();
                List<PreparedPlacement> prepared=new ArrayList<>();
                List<JournalShardedIndex.Mutation> ordered=new ArrayList<>();
                List<Long> results=new ArrayList<>();
                List<byte[]> frames=new ArrayList<>();
                long sequence=nextSequence,weight=0,frameBytes=0,spoolOffset=history.bytesWritten();
                int projectedOwnerCount=retainedEntityOwnerCount;
                var projectedTargets=new JournalTargetIndex((family,key)->{
                    byte[] value=pendingRows.get(new GroupIndexKey(family,key));
                    return value==null?placementStore.get(family,key):value.clone();
                });
                for(PlacementRecord record:records) {
                    worldKeyBytes(record.key().worldKey());String id=record.key().stableId();
                    PreparedPlacement prior=staged.get(id);
                    if(prior!=null) {
                        if(!sameRecord(prior.record,record))throw new IOException("Placement group key collision: "+id);
                        results.add(prior.sequence);continue;
                    }
                    PlacementRecord old=loadPlacement(id);
                    if(old!=null) {
                        if(!sameRecord(old,record))throw new IOException("Placement key collision with different payload: "+id);
                        results.add(sequenceOfPlacement(id));continue;
                    }
                    validateEntitySpawnOwnership(id,record);
                    if(record.entitySpawns().size()>MAX_RETAINED_ENTITY_UUIDS-projectedOwnerCount)
                        throw capacityExceeded("entity UUID ownership index",projectedOwnerCount+(long)record.entitySpawns().size(),MAX_RETAINED_ENTITY_UUIDS);
                    byte[] payload;
                    try{payload=encodeCurrentEvent(new JournalEvent.PlacementCommitted(sequence,record),TEST_GROUP_BYTES-weight);}
                    catch(JournalCapacityException bounded){throw new GroupPlanLimitException("Placement group encoded payload limit",bounded);}
                    weight=Math.addExact(weight,payload.length);
                    List<JournalShardedIndex.Mutation> mutations=new ArrayList<>();
                    byte[] storedValue=planPlacementValue(payload,spoolOffset);
                    spoolOffset=Math.addExact(spoolOffset,8L+payload.length-1L);
                    mutations.add(new JournalShardedIndex.Mutation("placements",id,storedValue,false));
                    for(var spawn:record.entitySpawns()) {
                        String previous=pendingOwners.putIfAbsent(spawn.stableUuid(),id);
                        if(previous!=null&&!previous.equals(id))throw new IOException("Group entity UUID ownership collision");
                        if(readEntitySpawnOwner(spawn.stableUuid())==null) {
                            mutations.add(new JournalShardedIndex.Mutation("entity-owners",spawn.stableUuid().toString(),
                                    id.getBytes(StandardCharsets.UTF_8),true));
                            projectedOwnerCount++;
                        }
                    }
                    mutations.addAll(projectedTargets.plan(id,record.targetChunks()));
                    for(var mutation:mutations) {
                        byte[] value=mutation.value();
                        long rowBytes=8L+mutation.key().getBytes(StandardCharsets.UTF_8).length+value.length;
                        if(rowBytes>TEST_GROUP_BYTES-weight)throw new GroupPlanLimitException("Placement group encoded plan limit");
                        weight+=rowBytes;pendingRows.put(new GroupIndexKey(mutation.family(),mutation.key()),value);
                    }
                    var item=new PreparedPlacement(sequence,record,payload,storedValue,List.copyOf(mutations));
                    staged.put(id,item);prepared.add(item);ordered.addAll(mutations);frames.add(payload);results.add(sequence);
                    sequence=Math.incrementExact(sequence);frameBytes=Math.addExact(frameBytes,HEADER_BYTES+(long)payload.length+TRAILER_BYTES);
                }
                if(prepared.isEmpty())return List.copyOf(results);
                // Only an explicit immutable bound world's WAL-owned derived tree
                // can coalesce target projection writes. The journal lock hides
                // all intermediate target rows, and full ordered preflight is
                // retained before the authoritative group force.
                Map<GroupIndexKey,JournalShardedIndex.Mutation> finalTargets = null;
                if (useRebuildableWalLive && boundPolicy != null) {
                    finalTargets = new HashMap<>();
                    for (var mutation : ordered)
                        if (JournalTargetIndex.isMutation(mutation))
                            finalTargets.put(new GroupIndexKey(mutation.family(),mutation.key()), mutation);
                }
                history.ensureEncodedBatchCapacity(frames);
                JournalDiskBudget.Lease admission=JournalDiskBudget.reserveCommitted(path,frameBytes);
                try {
                    placementStore.preflightBatch(ordered);
                    // appendFrameGroup owns the lease from this point.
                    var transferred=admission;admission=null;
                    appendBoundedFrameGroup(frames,frameBytes,transferred);
                } finally { if(admission!=null)admission.close(); }
                try {
                    for(var item:prepared) {
                        String id=item.record.key().stableId();
                        appendToPlacementStore(id,appendPlacementToHistory(item.payload,item.storedValue));
                        placementCount++;
                        publishEntitySpawnOwners(id,item.record);
                        if (finalTargets == null) publishTargetPlacementIndexes(item.mutations);
                        else publishLastTargetPlacementIndexes(item.mutations,finalTargets);
                    }
                    nextSequence=sequence;
                } catch(IOException|RuntimeException|Error failure) {
                    poisoned=true;throw failure;
                }
                return List.copyOf(results);
            } finally {groupLease.close();}
        } finally {lock.unlock();}
    }

    /** Bounded group frame write with the same rollback and retained-reservation semantics. */
    private void appendBoundedFrameGroup(List<byte[]> frames,long frameBytes,JournalDiskBudget.Lease admission)throws IOException {
        boolean retain=false;
        long start=-1;
        try {
            ensureOpen();start=channel.size();channel.position(start);
            for(byte[] payload:frames) {
                CRC32C crc=new CRC32C();crc.update(payload,0,payload.length);
                ByteBuffer header=ByteBuffer.allocate(HEADER_BYTES).putInt(MAGIC).putInt(payload.length).flip();
                ByteBuffer body=ByteBuffer.wrap(payload);
                ByteBuffer trailer=ByteBuffer.allocate(TRAILER_BYTES).putInt((int)crc.getValue()).flip();
                ByteBuffer[] frame={header,body,trailer};
                while(trailer.hasRemaining())if(channel.write(frame)==0)throw new IOException("WAL group write made no progress");
            }
            channel.force(true);JournalCommittedDiskUsage.adjustCommitted(path,frameBytes);
        } catch(IOException|RuntimeException|Error failure) {
            if(start>=0)try{channel.truncate(start);channel.force(true);}
            catch(IOException|RuntimeException|Error rollback){poisoned=true;retain=true;if(failure!=rollback)failure.addSuppressed(rollback);}
            try{JournalCommittedDiskUsage.reconcileRoot();}
            catch(IOException|RuntimeException|Error inventory){poisoned=true;retain=true;if(failure!=inventory)failure.addSuppressed(inventory);}
            throw failure;
        } finally {if(retain)admission.retain();else admission.close();}
    }

    public long appendAnchorStarted(String worldKey, ChunkPos anchor) throws IOException {
        Objects.requireNonNull(worldKey, "worldKey"); Objects.requireNonNull(anchor, "anchor");
        if (worldKey.isBlank()) throw new IllegalArgumentException("worldKey is blank");
        int identityBytes = worldKeyBytes(worldKey);
        lock.lock();
        try {
            ensureOpen();
            requirePolicyWorld(worldKey);
            AnchorId id = new AnchorId(worldKey, anchor);
            Long existingSequence = readAnchorSequence("started-anchors", id);
            if (existingSequence != null) return existingSequence;
            ensureAnchorCapacity(id);
            ensureIdentityCapacity(identityBytes);
            ensureEventCapacity();
            long sequence = nextSequence;
            placementStore.preflightBatch(List.of(new JournalShardedIndex.Mutation(
                    "started-anchors", anchorIndexKey(id),
                    ByteBuffer.allocate(Long.BYTES).putLong(sequence).array(), false)));
            byte[] payload = encodeCurrentEvent(new JournalEvent.AnchorStarted(sequence, worldKey, anchor));
            appendFrame(payload);
            appendEncodedToHistory(payload);
            try {
                writeAnchorSequence("started-anchors", id, sequence);
                startedAnchorCount++;
            } catch (IOException | RuntimeException | Error failure) {
                poisoned = true;
                throw failure;
            }
            retainedIdentityBytes += identityBytes;
            nextSequence++;
            return sequence;
        } finally { lock.unlock(); }
    }

    /** Append a durable target acknowledgement only if the projection is still current. */
    public long appendChunkApplied(String worldKey, ChunkPos target, String digest) throws IOException {
        Objects.requireNonNull(worldKey, "worldKey"); Objects.requireNonNull(target, "target");
        if (worldKey.isBlank() || !isLowerHexSha256(digest))
            throw new IllegalArgumentException("Invalid applied-chunk identity/digest");
        int identityBytes = worldKeyBytes(worldKey);
        lock.lock();
        try {
            ensureOpen();
            requirePolicyWorld(worldKey);
            String current = placementDigestForUnsafe(target);
            if (!current.equals(digest)) throw new IOException("Projection changed before applied acknowledgement for " + target);
            ChunkId id = new ChunkId(worldKey, target);
            AppliedChunkState existing = readAppliedChunkState(id);
            if (existing != null && digest.equals(existing.digest())) return existing.sequence();
            boolean newIdentity = existing == null;
            if (newIdentity && appliedChunkCount >= MAX_RETAINED_APPLIED_CHUNKS)
                throw capacityExceeded("applied-chunk index", appliedChunkCount, MAX_RETAINED_APPLIED_CHUNKS);
            if (newIdentity) ensureIdentityCapacity(identityBytes);
            ensureEventCapacity();
            long sequence = nextSequence;
            byte[] appliedState = ByteBuffer.allocate(64 + Long.BYTES)
                    .put(digest.getBytes(StandardCharsets.US_ASCII)).putLong(sequence).array();
            placementStore.preflightBatch(List.of(new JournalShardedIndex.Mutation(
                    "applied-chunks", chunkIndexKey(id), appliedState, false)));
            byte[] payload = encodeCurrentEvent(new JournalEvent.ChunkApplied(sequence, worldKey, target, digest));
            appendFrame(payload);
            appendEncodedToHistory(payload);
            if (existing != null) historyNeedsIdentityDedup = true;
            try {
                writeAppliedChunkState(id, new AppliedChunkState(digest, sequence));
                if (newIdentity) appliedChunkCount++;
            } catch (IOException | RuntimeException | Error failure) {
                poisoned = true;
                throw failure;
            }
            if (newIdentity) retainedIdentityBytes += identityBytes;
            nextSequence++;
            return sequence;
        } finally { lock.unlock(); }
    }

    /** Bounded WAL half of a native SETTLED-but-still-held generation group.
     * Caller MUST first independently validate the exact durable native receipt,
     * final terrain and hold. This method never authorizes native publication.
     * All owners and contributing anchors are checked under one journal lock
     * before any new ACK frame. An interrupted group can leave a valid prefix
     * of complete frames; repeating the exact already-settled group is safe.
     * A stale ACK for a different projection is not a recovery authorization.
     * No Level callback or native I/O under this lock.
     */
    public Map<ChunkPos,Long> appendSettledGroupApplied(String worldKey, Map<ChunkPos,String> expected)throws IOException {
        return appendSettledAppliedSet(worldKey,expected,8,Set.of(),-1);
    }
    /** Exact V2 held native envelope ACK. Caller independently proves actual
     * durable SETTLED terrain/hold. Validate the full bounded conservative
     * source set and its observation sequence inside the same journal lock
     * as every target digest and ACK; preserve the legacy eight-owner cap.
     * Durable frames may recover as a complete prefix, never release authority. */
    public Map<ChunkPos,Long> appendSettledEnvelopeApplied(String worldKey,Map<ChunkPos,String> expected,
            Set<ChunkPos> requiredSources,long observedSequence)throws IOException{
        Objects.requireNonNull(expected,"expected");requiredSources=Set.copyOf(requiredSources);
        if(observedSequence<0||requiredSources.isEmpty()||requiredSources.size()>65536||!requiredSources.containsAll(expected.keySet()))
            throw new IllegalArgumentException("Incomplete bounded native envelope source evidence");
        return appendSettledAppliedSet(worldKey,expected,40,requiredSources,observedSequence);
    }
    private Map<ChunkPos,Long> appendSettledAppliedSet(String worldKey,Map<ChunkPos,String> expected,
            int limit,Set<ChunkPos> requiredSources,long observedSequence)throws IOException{
        Objects.requireNonNull(worldKey,"worldKey");Objects.requireNonNull(expected,"expected");
        if(worldKey.isBlank()||expected.size()<2||expected.size()>limit)
            throw new IllegalArgumentException("Invalid bounded settled group");
        var owners=new TreeMap<>(expected);
        if(owners.size()<2||owners.size()>limit||owners.values().stream().anyMatch(d->!isLowerHexSha256(d)))
            throw new IllegalArgumentException("Invalid settled group digest");
        int identityBytes=worldKeyBytes(worldKey);
        lock.lock();
        try {
            ensureOpen();requirePolicyWorld(worldKey);
            if(observedSequence>=0){
                if(nextSequence-1!=observedSequence||!requiredSources.containsAll(owners.keySet()))
                    throw new IOException("Settled envelope source observation changed before ACK");
                for(var source:requiredSources)if(readAnchorSequence("completed-anchors",new AnchorId(worldKey,source))==null)
                    throw new IOException("Incomplete settled envelope required source "+source);
            }
            var results=new TreeMap<ChunkPos,Long>();
            var frames=new ArrayList<byte[]>();
            var mutations=new ArrayList<JournalShardedIndex.Mutation>();
            var additions=new LinkedHashMap<ChunkId,AppliedChunkState>();
            long sequence=nextSequence,frameBytes=0;
            // Validate every member first, including existing ACKs. Stream the
            // target records; no unbounded materialization of a group's placements.
            for(var e:owners.entrySet()){
                ChunkPos target=e.getKey();String digest=e.getValue();
                if(readAnchorSequence("completed-anchors",new AnchorId(worldKey,target))==null)
                    throw new IOException("Incomplete settled group target anchor "+target);
                targetIndex.forEach(target,id->{
                    PlacementRecord record=loadPlacementForDigest(id);
                    if(record==null||!record.key().worldKey().equals(worldKey)
                            ||readAnchorSequence("completed-anchors",new AnchorId(worldKey,record.key().anchor()))==null)
                        throw new IOException("Incomplete or foreign settled group source anchor "+target);
                });
                if(!digest.equals(placementDigestForUnsafe(target)))
                    throw new IOException("Settled group projection changed "+target);
                ChunkId id=new ChunkId(worldKey,target);
                var existing=readAppliedChunkState(id);
                if(existing!=null){
                    if(!digest.equals(existing.digest()))throw new IOException("Conflicting settled group ACK "+target);
                    results.put(target,existing.sequence());continue;
                }
                var state=new AppliedChunkState(digest,sequence);
                byte[] payload=encodeCurrentEvent(new JournalEvent.ChunkApplied(sequence,worldKey,target,digest));
                frames.add(payload);frameBytes=Math.addExact(frameBytes,HEADER_BYTES+(long)payload.length+TRAILER_BYTES);
                mutations.add(new JournalShardedIndex.Mutation("applied-chunks",chunkIndexKey(id),
                        ByteBuffer.allocate(64+Long.BYTES).put(digest.getBytes(StandardCharsets.US_ASCII)).putLong(sequence).array(),false));
                additions.put(id,state);results.put(target,sequence);sequence=Math.incrementExact(sequence);
            }
            if(frames.isEmpty())return Map.copyOf(results);
            if(additions.size()>MAX_RETAINED_APPLIED_CHUNKS-appliedChunkCount)
                throw capacityExceeded("applied-chunk index",(long)appliedChunkCount+additions.size(),MAX_RETAINED_APPLIED_CHUNKS);
            int addedIdentityBytes=Math.multiplyExact(identityBytes,additions.size());
            ensureIdentityCapacity(addedIdentityBytes);ensureEventCapacity();history.ensureEncodedBatchCapacity(frames);
            // Compaction above preserves logical sequence/index identity.
            JournalDiskBudget.Lease admission=JournalDiskBudget.reserveCommitted(path,frameBytes);
            try {
                placementStore.preflightBatch(mutations);
                var transferred=admission;admission=null;
                appendBoundedFrameGroup(frames,frameBytes,transferred);
            }finally{if(admission!=null)admission.close();}
            try {
                int index=0;
                for(var e:additions.entrySet()){
                    appendEncodedToHistory(frames.get(index++));writeAppliedChunkState(e.getKey(),e.getValue());
                }
                appliedChunkCount+=additions.size();retainedIdentityBytes+=addedIdentityBytes;nextSequence=sequence;
            }catch(IOException|RuntimeException|Error failure){poisoned=true;throw failure;}
            return Map.copyOf(results);
        }finally{lock.unlock();}
    }

    public boolean isAnchorStarted(String worldKey, ChunkPos anchor) {
        lock.lock();
        try {
            ensureOpen(); return readAnchorSequence("started-anchors", new AnchorId(worldKey, anchor)) != null; }
        catch (IOException failure) { throw new IllegalStateException("Could not read started-anchor index", failure); }
        finally { lock.unlock(); }
    }

    /** Exact existing ACK, including stale/conflicting digest, for held
     * recovery validation. Absence and a different digest are distinct. */
    public Optional<String> appliedDigestFor(String worldKey,ChunkPos target){
        lock.lock();
        try{ensureOpen();var state=readAppliedChunkState(new ChunkId(worldKey,target));
            return state==null?Optional.empty():Optional.of(state.digest());
        }catch(IOException failure){throw new IllegalStateException("Could not read applied-chunk index",failure);}
        finally{lock.unlock();}
    }
    public boolean isChunkApplied(String worldKey, ChunkPos target, String digest) {
        lock.lock();
        try {
            ensureOpen();
            AppliedChunkState state = readAppliedChunkState(new ChunkId(worldKey, target));
            return state != null && digest.equals(state.digest());
        } catch (IOException failure) {
            throw new IllegalStateException("Could not read applied-chunk index", failure);
        } finally { lock.unlock(); }
    }

    /**
     * Compatibility/diagnostic materializer. Do not call from generation hot paths; use the
     * bounded per-anchor query/projection APIs instead.
     */
    public Set<ChunkPos> incompleteAnchors(String worldKey) {
        lock.lock();
        try {
            ensureOpen();
            TreeSet<ChunkPos> result = new TreeSet<>();
            placementStore.forEach("started-anchors", (key, value) -> {
                AnchorId id = decodeAnchorIndexKey(key);
                if (id.worldKey.equals(worldKey)
                        && readAnchorSequence("completed-anchors", id) == null) result.add(id.anchor);
            });
            return Collections.unmodifiableSet(result);
        } catch (IOException failure) {
            throw new IllegalStateException("Could not read disk-backed anchor indexes", failure);
        } finally { lock.unlock(); }
    }

    public long appendAnchorCompleted(String worldKey, ChunkPos anchor) throws IOException {
        Objects.requireNonNull(worldKey, "worldKey"); Objects.requireNonNull(anchor, "anchor");
        if (worldKey.isBlank()) throw new IllegalArgumentException("worldKey is blank");
        int identityBytes = worldKeyBytes(worldKey);
        lock.lock();
        try {
            ensureOpen();
            requirePolicyWorld(worldKey);
            AnchorId id = new AnchorId(worldKey, anchor);
            Long completedSequence = readAnchorSequence("completed-anchors", id);
            if (completedSequence != null) return completedSequence;
            boolean newIdentity = readAnchorSequence("started-anchors", id) == null;
            ensureAnchorCapacity(id);
            if (newIdentity) ensureIdentityCapacity(identityBytes);
            if (completedAnchorCount >= MAX_RETAINED_ANCHORS)
                throw capacityExceeded("completed-anchor index", completedAnchorCount, MAX_RETAINED_ANCHORS);
            ensureEventCapacity();
            long sequence = nextSequence;
            List<JournalShardedIndex.Mutation> mutations = new ArrayList<>(newIdentity ? 2 : 1);
            if (newIdentity) mutations.add(new JournalShardedIndex.Mutation(
                    "started-anchors", anchorIndexKey(id),
                    ByteBuffer.allocate(Long.BYTES).putLong(sequence).array(), false));
            mutations.add(new JournalShardedIndex.Mutation(
                    "completed-anchors", anchorIndexKey(id),
                    ByteBuffer.allocate(Long.BYTES).putLong(sequence).array(), false));
            placementStore.preflightBatch(mutations);
            byte[] payload = encodeCurrentEvent(new JournalEvent.AnchorCompleted(sequence, worldKey, anchor));
            appendFrame(payload);
            appendEncodedToHistory(payload);
            try {
                if (newIdentity) {
                    writeAnchorSequence("started-anchors", id, sequence);
                    startedAnchorCount++;
                }
                writeAnchorSequence("completed-anchors", id, sequence);
                completedAnchorCount++;
            } catch (IOException | RuntimeException | Error failure) {
                poisoned = true;
                throw failure;
            }
            if (newIdentity) retainedIdentityBytes += identityBytes;
            nextSequence++;
            return sequence;
        } finally { lock.unlock(); }
    }

    /**
     * Compatibility/test snapshot materializer that captures a consistent, immutable
     * checkpoint view under the journal lock. The returned watermark and event list always
     * describe the same WAL prefix. Production recovery and compaction use the streaming
     * JournalCheckpoint.readEach path instead.
     */
    public JournalCheckpoint.Snapshot checkpointSnapshot() throws IOException {
        lock.lock();
        try {
            ensureOpen();
            List<JournalEvent> snapshotEvents = new ArrayList<>(history.eventCount());
            history.forEach(snapshotEvents::add);
            return new JournalCheckpoint.Snapshot(nextSequence - 1, List.copyOf(snapshotEvents));
        } finally {
            lock.unlock();
        }
    }

    /**
     * Publishes a standalone durable checkpoint without truncating or rotating the WAL.
     * The separate compact() method owns the Stage 44 marker-and-truncate protocol.
     */
    public void writeCheckpoint(Path destination) throws IOException {
        boolean journalLockAlreadyHeld = lock.isHeldByCurrentThread();
        JournalMaintenanceGate.Lease maintenanceLease = journalLockAlreadyHeld
                ? JournalMaintenanceGate.tryAcquire(destination) : JournalMaintenanceGate.acquire(destination);
        if (maintenanceLease == null)
            throw new IOException("Journal checkpoint deferred: process-wide maintenance is already active");
        try {
            lock.lock();
            try {
                ensureOpen();
                // Stream the retained history from disk; only compatibility snapshot APIs materialize it.
                writeCheckpointWithAdmission(destination, nextSequence - 1, history);
                reconcileCommittedDiskUsage();
                JournalDiskBudget.releaseRetainedFor(destination);
            } finally {
                lock.unlock();
            }
        } catch (IOException | RuntimeException | Error failure) {
            throw failure;
        } finally {
            maintenanceLease.close();
        }
    }

    /**
     * Checkpoints the current WAL prefix, durably publishes an intent marker, then truncates
     * the WAL. Recovery completes the truncate if the process stops after marker publication.
     */
    public void compact() throws IOException {
        compact(false);
    }

    private void compact(boolean automatic) throws IOException {
        boolean journalLockAlreadyHeld = lock.isHeldByCurrentThread();
        JournalMaintenanceGate.Lease maintenanceLease = journalLockAlreadyHeld
                ? JournalMaintenanceGate.tryAcquire(path) : JournalMaintenanceGate.acquire(path);
        if (maintenanceLease == null)
            throw new IOException("Journal compaction deferred: process-wide maintenance is already active");
        try {
            lock.lock();
            try {
                ensureOpen();
                long watermark = nextSequence - 1;
                // Exact bound immutable history without repeated logical identities
                // is already the sorted compactor's output. Stream the verified
                // CRC-checked spool directly, keep its existing ownership and
                // never create identity/sequence sort runs in this case.
                if (boundPolicy != null && useRebuildableWalLive && !historyNeedsIdentityDedup) {
                    writeCompressedCheckpointWithAdmission(checkpointPath, watermark, history);
                    rotateCheckpoint(watermark);
                    checkpointWatermark = watermark;
                    reconcileCommittedDiskUsage();
                    JournalDiskBudget.releaseRetainedFor(path);
                    JournalDiskBudget.releaseRetainedFor(checkpointPath);
                    JournalDiskBudget.releaseRetainedFor(compactionMarkerPath);
                    automaticCompactionFailure = null;
                    System.getLogger(PlacementJournal.class.getName()).log(System.Logger.Level.INFO,
                            "Canonical ordered history checkpoint published without external sort at watermark {0}", watermark);
                    return;
                }
                Path compactedSpoolPath = createScratchSpoolPath();
                JournalEventSpool previousHistory = history;
                JournalEventSpool compacted = JournalEventExternalCompactor.compact(
                        previousHistory, scratchDirectory, compactedSpoolPath);
                boolean installed = false;
                try {
                    // Checkpoint publication streams the external-sort result; no event history list
                    // or global identity map is materialized in heap.
                    // Only the explicit bound new-world immutable profile selects v2.
                    if(boundPolicy!=null && useRebuildableWalLive)
                        writeCompressedCheckpointWithAdmission(checkpointPath,watermark,compacted);
                    else writeCheckpointWithAdmission(checkpointPath, watermark, compacted);
                    rotateCheckpoint(watermark);
                    if(spoolLocations()){
                        // Old spool stays alive until every stable key has a verified
                        // new-generation location. Any partial remap poisons this
                        // instance; the next open rebuilds from durable authority.
                        try(var scope=maintenanceLease.borrowForRecovery()){
                            Objects.requireNonNull(scope,"compaction recovery scope");
                            long[] remapped={0};
                            compacted.forEachIndexedPlacement((id,location)->{
                                PlacementRecord previous=loadPlacement(id);
                                byte[] raw=compacted.readIndexedCurrentPlacement(location);
                                long weight=JournalHeapBudget.estimateWeight(raw.length,2L,64L*1024L);
                                try(var checked=JournalHeapBudget.reserve(weight)){
                                    Objects.requireNonNull(checked,"compaction decode reservation");
                                    var decoded=decode(raw);
                                    if(previous==null||!(decoded instanceof JournalEvent.PlacementCommitted event)||!event.record().key().stableId().equals(id)
                                            ||!sameRecord(previous,event.record()))
                                        throw new IOException("Compaction placement pointer identity/content mismatch: "+id);
                                }
                                placementStore.put("placements",id,location.encode());
                                remapped[0]++;
                            });
                            if(remapped[0]!=placementCount)throw new IOException("Compaction placement pointer count mismatch");
                        }catch(IOException|RuntimeException|Error remapFailure){poisoned=true;throw remapFailure;}
                    }
                    history = compacted;
                    historyNeedsIdentityDedup = false;
                    checkpointWatermark = watermark;
                    installed = true;
                    try {
                        previousHistory.close();
                    } catch (IOException cleanupFailure) {
                        poisoned = true;
                        throw cleanupFailure;
                    }
                    reconcileCommittedDiskUsage();
                    JournalDiskBudget.releaseRetainedUnder(scratchDirectory);
                    JournalDiskBudget.releaseRetainedFor(path);
                    JournalDiskBudget.releaseRetainedFor(checkpointPath);
                    JournalDiskBudget.releaseRetainedFor(compactionMarkerPath);
                    automaticCompactionFailure = null;
                } finally {
                    if (!installed) compacted.close();
                }
            } finally {
                lock.unlock();
            }
        } catch (IOException failure) {
            // Do not run the same full external sort on every rejected generation request.
            // Explicit successful maintenance (or reopen/recovery) is required to resume.
            // A busy maintenance gate returns above, before this latch is entered.
            if (automatic) automaticCompactionFailure = failure;
            throw failure;
        } finally {
            maintenanceLease.close();
        }
    }

    private void rotateCheckpoint(long watermark) throws IOException {
        runCompactionRotation(() -> {
            writeCompactionMarkerWithAdmission(watermark);
            channel.truncate(0);
            channel.position(0);
            channel.force(true);
            Files.delete(compactionMarkerPath);
            forceDirectory(path.toAbsolutePath().getParent());
        });
    }

    @FunctionalInterface
    interface CompactionRotation {
        void run() throws IOException;
    }

    /** Any uncertain marker/WAL rotation outcome requires reopen and recovery before appending. */
    void runCompactionRotation(CompactionRotation rotation) throws IOException {
        Objects.requireNonNull(rotation, "rotation");
        try {
            rotation.run();
        } catch (IOException | RuntimeException | Error failure) {
            poisoned = true;
            throw failure;
        }
    }

    /**
     * Test/diagnostic-only event materializer. Production maintenance uses the streaming spool
     * and checkpoint iterators; do not call this from generation or finalization hot paths.
     */
    public List<JournalEvent> events() {
        lock.lock();
        try {
            ensureOpen();
            List<JournalEvent> result = new ArrayList<>(history.eventCount());
            history.forEach(result::add);
            return List.copyOf(result);
        } catch (IOException failure) {
            throw new IllegalStateException("Could not read retained journal event history", failure);
        } finally {
            lock.unlock();
        }
    }
    /**
     * Per-target bounded list API, also used for block/actor projection during finalization.
     * Digest-only acknowledgement uses placementDigestFor(target) to avoid target-sized
     * record materialization. This API must never be used to collect world-wide history.
     */
    public List<PlacementRecord> placementsFor(ChunkPos target) {
        lock.lock();
        try {
            ensureOpen();
            return placementsForUnsafe(target);
        } catch (IOException failure) {
            throw new IllegalStateException("Placement journal is not readable", failure);
        } finally {
            lock.unlock();
        }
    }

    /**
     * Computes the target digest from the sorted disk-backed target index without constructing
     * a target-sized PlacementRecord list. The heap envelope covers the encoded index and the
     * bounded aggregate placement payload while each record is streamed into the digest.
     */
    public String placementDigestFor(ChunkPos target) throws IOException {
        lock.lock();
        try {
            ensureOpen();
            return placementDigestForUnsafe(target);
        } finally {
            lock.unlock();
        }
    }

    private String placementDigestForUnsafe(ChunkPos target) throws IOException {
        return PlacementDigest.computeStreaming(target, targetIndex.count(target), consumer ->
                targetIndex.forEach(target, id -> {
                    PlacementRecord record = loadPlacementForDigest(id);
                    if (record == null)
                        throw new IOException("Target placement index references a missing placement: " + id);
                    consumer.accept(record);
                }));
    }

    private PlacementRecord loadPlacementForDigest(String placementId) throws IOException {
        byte[] placement = readPlacementBytes(placementId);
        if (placement == null) return null;
        long heapWeight = JournalHeapBudget.estimateWeight(placement.length, 2L, 64L * 1024L);
        JournalHeapBudget.Lease reservation = JournalHeapBudget.reserve(heapWeight);
        try {
            JournalEvent event = decode(placement);
            if (!(event instanceof JournalEvent.PlacementCommitted committed)
                    || !committed.record().key().stableId().equals(placementId)) {
                throw new IOException("Disk-backed placement index identity mismatch: " + placementId);
            }
            return committed.record();
        } finally {
            reservation.close();
        }
    }

    private List<PlacementRecord> placementsForUnsafe(ChunkPos target) {
        Set<String> ids;
        try {
            ids = readTargetPlacementIds(target);
        } catch (IOException failure) {
            throw new IllegalStateException("Could not read disk-backed target index", failure);
        }
        if (ids.isEmpty()) return List.of();
        List<PlacementRecord> result = new ArrayList<>(ids.size());
        try {
            for (String id : ids) {
                PlacementRecord record = loadPlacement(id);
                if (record != null) result.add(record);
            }
        } catch (IOException failure) {
            throw new IllegalStateException("Could not read disk-backed placement index", failure);
        }
        result.sort(Comparator.comparing(p -> p.key().stableId()));
        return List.copyOf(result);
    }

    private boolean spoolLocations(){return boundPolicy!=null&&useRebuildableWalLive;}

    private byte[] readPlacementBytes(String id)throws IOException {
        byte[] value=placementStore.get("placements",id);
        if(value==null||!spoolLocations())return value;
        return history.readIndexedCurrentPlacement(JournalEventSpool.PlacementLocation.decode(value));
    }

    private byte[] planPlacementValue(byte[] raw,long offset)throws IOException {
        return spoolLocations()?history.planCurrentPlacement(raw,offset).encode():raw;
    }

    /** Caller owns the already-durable WAL frame and verified preflight value. */
    private byte[] appendPlacementToHistory(byte[] raw,byte[] planned)throws IOException {
        try{
            if(!spoolLocations()){appendEncodedToHistory(raw);return raw;}
            byte[] actual=history.appendIndexedCurrentPlacement(raw).encode();
            if(!Arrays.equals(actual,planned))throw new IOException("Placement spool location differs from exact preflight");
            return actual;
        }catch(IOException|RuntimeException|Error failure){poisoned=true;throw failure;}
    }

    private PlacementRecord loadPlacement(String placementId) throws IOException {
        byte[] encoded = readPlacementBytes(placementId);
        if (encoded == null) return null;
        // A thin location can expand far beyond the derived shard row. The
        // read path admits the encoded bytes and this separate decode envelope.
        try(var reservation=spoolLocations()?JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(encoded.length,2L,64L*1024L)):null){
            if(spoolLocations())Objects.requireNonNull(reservation,"placement decode reservation");
            JournalEvent event = decode(encoded);
            if (!(event instanceof JournalEvent.PlacementCommitted committed)
                    || !committed.record().key().stableId().equals(placementId)) {
                throw new IOException("Disk-backed placement index identity mismatch: " + placementId);
            }
            return committed.record();
        }
    }

    private List<JournalShardedIndex.Mutation> preflightPlacementIndexes(String placementId, byte[] encoded,
                                                                         PlacementRecord record, Set<ChunkPos> targets) throws IOException {
        List<JournalShardedIndex.Mutation> mutations = new ArrayList<>();
        mutations.add(new JournalShardedIndex.Mutation("placements", placementId, encoded, false));
        for (EntitySpawnIntent spawn : record.entitySpawns()) {
            String ownerKey = spawn.stableUuid().toString();
            if (readEntitySpawnOwner(spawn.stableUuid()) == null) {
                mutations.add(new JournalShardedIndex.Mutation("entity-owners", ownerKey,
                        placementId.getBytes(StandardCharsets.UTF_8), true));
            }
        }
        mutations.addAll(targetIndex.plan(placementId, targets));
        placementStore.preflightBatch(mutations);
        return List.copyOf(mutations);
    }

    private void appendToPlacementStore(String placementId, byte[] encoded) throws IOException {
        try {
            placementStore.put("placements", placementId, encoded);
        } catch (IOException | RuntimeException | Error failure) {
            // The WAL frame is already durable. Reopen/recovery rebuilds this derived projection.
            poisoned = true;
            throw failure;
        }
    }

    private void validateEntitySpawnOwnership(String placementId, PlacementRecord record) throws IOException {
        Set<java.util.UUID> seenInPlacement = new HashSet<>();
        for (EntitySpawnIntent spawn : record.entitySpawns()) {
            if (!seenInPlacement.add(spawn.stableUuid())) {
                throw new IOException("Placement contains duplicate entity UUID: " + spawn.stableUuid());
            }
            String owner = readEntitySpawnOwner(spawn.stableUuid());
            if (owner != null && !owner.equals(placementId))
                throw new IOException("Entity UUID is already owned by another placement: " + spawn.stableUuid());
        }
    }

    private String readEntitySpawnOwner(java.util.UUID stableUuid) throws IOException {
        byte[] encoded = placementStore.get("entity-owners", stableUuid.toString());
        if (encoded == null) return null;
        String owner;
        try {
            owner = StandardCharsets.UTF_8.newDecoder()
                    .onMalformedInput(CodingErrorAction.REPORT)
                    .onUnmappableCharacter(CodingErrorAction.REPORT)
                    .decode(ByteBuffer.wrap(encoded)).toString();
        } catch (CharacterCodingException malformed) {
            throw new IOException("Invalid UTF-8 entity-owner placement identity", malformed);
        }
        if (!isLowerHexSha256(owner))
            throw new IOException("Invalid entity-owner placement identity");
        return owner;
    }

    private void publishEntitySpawnOwners(String placementId, PlacementRecord record) throws IOException {
        for (EntitySpawnIntent spawn : record.entitySpawns()) {
            String key = spawn.stableUuid().toString();
            boolean inserted = placementStore.putIfAbsent("entity-owners", key,
                    placementId.getBytes(StandardCharsets.UTF_8));
            if (inserted) {
                retainedEntityOwnerCount++;
            } else {
                String existing = readEntitySpawnOwner(spawn.stableUuid());
                if (!placementId.equals(existing))
                    throw new IOException("Entity UUID ownership changed during publication: " + key);
            }
        }
    }

    private void publishTargetPlacementIndexes(List<JournalShardedIndex.Mutation> mutations) throws IOException {
        for (JournalShardedIndex.Mutation mutation : mutations) {
            if (!JournalTargetIndex.isMutation(mutation)) continue;
            placementStore.put(mutation.family(), mutation.key(), mutation.value());
            if (JournalTargetIndex.isLinkMutation(mutation)) retainedTargetIndexEntries++;
        }
    }

    /** Publish only each target row's final mutation at its original final
     * position, after the complete WAL group was forced. A later write/close
     * failure poisons the journal; no reader can observe partial projections. */
    private void publishLastTargetPlacementIndexes(List<JournalShardedIndex.Mutation> mutations,
            Map<GroupIndexKey,JournalShardedIndex.Mutation> finalTargets) throws IOException {
        for (JournalShardedIndex.Mutation mutation : mutations) {
            if (!JournalTargetIndex.isMutation(mutation)) continue;
            if (finalTargets.get(new GroupIndexKey(mutation.family(),mutation.key())) == mutation)
                placementStore.put(mutation.family(),mutation.key(),mutation.value());
            if (JournalTargetIndex.isLinkMutation(mutation)) retainedTargetIndexEntries++;
        }
    }

    private void indexPlacement(String placementId, Set<ChunkPos> targets) throws IOException {
        if (recoveryTargetBatch != null) {
            retainedTargetIndexEntries = Math.addExact(retainedTargetIndexEntries, recoveryTargetBatch.index(placementId,targets));
            return;
        }
        JournalHeapBudget.Lease reservation = JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(
                JournalTargetIndex.MAX_MUTATION_BYTES, 3L, 64L * 1024L));
        try {
            for (JournalShardedIndex.Mutation mutation : targetIndex.plan(placementId, targets)) {
                placementStore.put(mutation.family(), mutation.key(), mutation.value());
                if (JournalTargetIndex.isLinkMutation(mutation)) retainedTargetIndexEntries++;
            }
        } finally {
            reservation.close();
        }
    }

    private Set<String> readTargetPlacementIds(ChunkPos target) throws IOException {
        Set<String> ids = new TreeSet<>();
        targetIndex.forEach(target, id -> {
            if (!ids.add(id)) throw new IOException("Duplicate placement identity in target index");
        });
        return ids;
    }

    // Complemented count distinguishes these entries from legacy positive counts.
    // Unsigned byte order is identical to lexicographic lower-case hex order.
    static byte[] insertTargetId(byte[] old, String id) throws IOException {
        if (!isLowerHexSha256(id)) throw new IOException("Invalid target placement identity");
        byte[] key = HexFormat.of().parseHex(id);
        if (old == null) return ByteBuffer.allocate(Integer.BYTES + TARGET_ID_BYTES).putInt(~1).put(key).array();
        if (old.length < Integer.BYTES) throw new IOException("Truncated target index entry");
        int count = ~ByteBuffer.wrap(old).getInt();
        if (count < 0 || count > MAX_TARGET_INDEX_ENTRIES || old.length != Integer.BYTES + count * TARGET_ID_BYTES)
            throw new IOException("Invalid target-index size");
        int insertion = old.length;
        boolean duplicate = false;
        for (int start = Integer.BYTES; start < old.length; start += TARGET_ID_BYTES) {
            int end = start + TARGET_ID_BYTES;
            if (start > Integer.BYTES && Arrays.compareUnsigned(old, start - TARGET_ID_BYTES, start, old, start, end) >= 0)
                throw new IOException("Unordered target-index identities");
            if (insertion == old.length) {
                int cmp = Arrays.compareUnsigned(old, start, end, key, 0, key.length);
                if (cmp >= 0) insertion = start;
                duplicate = cmp == 0;
            }
        }
        if (duplicate) return null;
        if (count == MAX_TARGET_INDEX_ENTRIES) throw new JournalCapacityException("Target index full");
        byte[] result = new byte[old.length + TARGET_ID_BYTES];
        System.arraycopy(old, Integer.BYTES, result, Integer.BYTES, insertion - Integer.BYTES);
        ByteBuffer.wrap(result).putInt(~(count + 1)).position(insertion).put(key);
        System.arraycopy(old, insertion, result, insertion + TARGET_ID_BYTES, old.length - insertion);
        return result;
    }

    static boolean isLowerHexSha256(String value) {
        if (value == null || value.length() != 64) return false;
        for (int index = 0; index < value.length(); index++) {
            char character = value.charAt(index);
            if ((character < '0' || character > '9') && (character < 'a' || character > 'f')) return false;
        }
        return true;
    }

    private Set<ChunkPos> checkedTargets(PlacementRecord record) throws IOException {
        if (record.entitySpawns().size() > MAX_RETAINED_ENTITY_UUIDS - retainedEntityOwnerCount)
            throw capacityExceeded("entity UUID ownership index",
                    retainedEntityOwnerCount + record.entitySpawns().size(), MAX_RETAINED_ENTITY_UUIDS);
        return record.targetChunks();
    }

    private void ensureIdentityCapacity(int identityBytes) throws IOException {
        if (identityBytes > MAX_RETAINED_IDENTITY_BYTES - retainedIdentityBytes)
            throw capacityExceeded("retained identity UTF-8 bytes",
                    retainedIdentityBytes + identityBytes, MAX_RETAINED_IDENTITY_BYTES);
    }

    private static String chunkIndexKey(ChunkId id) throws IOException {
        byte[] world = id.worldKey.getBytes(StandardCharsets.UTF_8);
        worldKeyBytes(id.worldKey);
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (DataOutputStream output = new DataOutputStream(bytes)) {
            output.writeInt(world.length);
            output.write(world);
            output.writeInt(id.target.x());
            output.writeInt(id.target.z());
        }
        return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes.toByteArray());
    }

    private AppliedChunkState readAppliedChunkState(ChunkId id) throws IOException {
        byte[] encoded = placementStore.get("applied-chunks", chunkIndexKey(id));
        if (encoded == null) return null;
        if (encoded.length != 64 + Long.BYTES)
            throw new IOException("Invalid applied-chunk index value length");
        String digest = new String(encoded, 0, 64, StandardCharsets.US_ASCII);
        if (!isLowerHexSha256(digest))
            throw new IOException("Invalid applied-chunk digest in disk index");
        long sequence = ByteBuffer.wrap(encoded, 64, Long.BYTES).getLong();
        if (sequence <= 0) throw new IOException("Invalid applied-chunk sequence in disk index");
        return new AppliedChunkState(digest, sequence);
    }

    private void writeAppliedChunkState(ChunkId id, AppliedChunkState state) throws IOException {
        if (state.sequence() <= 0 || !isLowerHexSha256(state.digest()))
            throw new IOException("Invalid applied-chunk state");
        byte[] digest = state.digest().getBytes(StandardCharsets.US_ASCII);
        byte[] encoded = ByteBuffer.allocate(digest.length + Long.BYTES)
                .put(digest).putLong(state.sequence()).array();
        placementStore.put("applied-chunks", chunkIndexKey(id), encoded);
    }

    private static String anchorIndexKey(AnchorId id) throws IOException {
        byte[] world = id.worldKey.getBytes(StandardCharsets.UTF_8);
        worldKeyBytes(id.worldKey);
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (DataOutputStream output = new DataOutputStream(bytes)) {
            output.writeInt(world.length);
            output.write(world);
            output.writeInt(id.anchor.x());
            output.writeInt(id.anchor.z());
        }
        return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes.toByteArray());
    }

    private static AnchorId decodeAnchorIndexKey(String key) throws IOException {
        final byte[] bytes;
        try {
            bytes = Base64.getUrlDecoder().decode(key);
        } catch (IllegalArgumentException malformed) {
            throw new IOException("Invalid anchor-index key encoding", malformed);
        }
        try (DataInputStream input = new DataInputStream(new ByteArrayInputStream(bytes))) {
            int length = input.readInt();
            if (length <= 0 || length > MAX_WORLD_KEY_BYTES) throw new IOException("Invalid anchor world-key length");
            byte[] worldBytes = input.readNBytes(length);
            if (worldBytes.length != length) throw new EOFException("Truncated anchor world key");
            String world;
            try {
                world = StandardCharsets.UTF_8.newDecoder()
                        .onMalformedInput(CodingErrorAction.REPORT)
                        .onUnmappableCharacter(CodingErrorAction.REPORT)
                        .decode(ByteBuffer.wrap(worldBytes)).toString();
            } catch (CharacterCodingException malformed) {
                throw new IOException("Invalid UTF-8 anchor world key", malformed);
            }
            worldKeyBytes(world);
            AnchorId id = new AnchorId(world, new ChunkPos(input.readInt(), input.readInt()));
            if (input.read() != -1) throw new IOException("Trailing bytes in anchor-index key");
            if (!anchorIndexKey(id).equals(key)) throw new IOException("Non-canonical anchor-index key");
            return id;
        } catch (EOFException truncated) {
            throw new IOException("Truncated anchor-index key", truncated);
        }
    }

    private Long readAnchorSequence(String family, AnchorId id) throws IOException {
        byte[] encoded = placementStore.get(family, anchorIndexKey(id));
        if (encoded == null) return null;
        if (encoded.length != Long.BYTES) throw new IOException("Invalid " + family + " sequence value");
        long sequence = ByteBuffer.wrap(encoded).getLong();
        if (sequence <= 0) throw new IOException("Invalid " + family + " sequence number");
        return sequence;
    }

    private void writeAnchorSequence(String family, AnchorId id, long sequence) throws IOException {
        if (sequence <= 0) throw new IOException("Anchor sequence must be positive");
        placementStore.put(family, anchorIndexKey(id), ByteBuffer.allocate(Long.BYTES).putLong(sequence).array());
    }

    private void ensureAnchorCapacity(AnchorId id) throws IOException {
        if (readAnchorSequence("started-anchors", id) == null && startedAnchorCount >= MAX_RETAINED_ANCHORS)
            throw capacityExceeded("started-anchor index", startedAnchorCount, MAX_RETAINED_ANCHORS);
    }

    /** Exclusive WAL lock and maintenance ownership are held; never follow links or remove
     * unknown names. These exact UUID temporary names are written by checkpoint/marker
     * publication, never used as recovery input. Force parent metadata before admission. */
    private void clearAbandonedRotationTemporaries() throws IOException {
        Path directory = path.toAbsolutePath().getParent();
        String checkpointName = checkpointPath.getFileName().toString();
        String markerName = compactionMarkerPath.getFileName().toString();
        String[] prefixes = {checkpointName + ".payload-", checkpointName + ".tmp-", markerName + ".tmp-"};
        List<Path> owned = new ArrayList<>();
        try (DirectoryStream<Path> entries = Files.newDirectoryStream(directory)) {
            for (Path entry : entries) {
                String name = entry.getFileName().toString();
                for (String prefix : prefixes) {
                    if (!name.startsWith(prefix)) continue;
                    String suffix = name.substring(prefix.length());
                    UUID nonce;
                    try { nonce = UUID.fromString(suffix); }
                    catch (IllegalArgumentException unknown) { continue; }
                    if (!nonce.toString().equals(suffix)) continue;
                    BasicFileAttributes attrs = Files.readAttributes(entry, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS);
                    if (!attrs.isRegularFile()) throw new IOException("Journal rotation temporary is not a regular file: " + entry);
                    owned.add(entry);
                    break;
                }
            }
        }
        // Bound by the number of directory entries, not checkpoint event count. Validate
        // every recognized name before deletion, so non-regular input fails closed.
        for (Path temporary : owned) Files.delete(temporary);
        if (!owned.isEmpty()) forceDirectory(directory);
    }

    private static void clearScratchDirectory(Path directory) throws IOException {
        clearOwnedDirectory(directory);
    }

    private static void clearDerivedIndexDirectory(Path directory) throws IOException {
        clearOwnedDirectory(directory);
    }

    /**
     * Validates the complete rebuildable tree before deleting anything, then removes it
     * in a streaming post-order walk. No symbolic links or nested FileStore boundaries
     * are followed or accepted.
     */
    private static void clearOwnedDirectory(Path directory) throws IOException {
        Path root = directory.toAbsolutePath().normalize();
        Path parent = root.getParent();
        if (parent == null) throw new IOException("Journal-owned directory has no parent: " + root);
        Files.createDirectories(parent);
        if (!JournalFileSystem.exists(root, LinkOption.NOFOLLOW_LINKS)) {
            Files.createDirectories(root);
            return;
        }

        BasicFileAttributes rootAttributes = Files.readAttributes(
                root, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS);
        if (rootAttributes.isSymbolicLink() || !rootAttributes.isDirectory())
            throw new IOException("Journal-owned root is not a real directory: " + root);
        FileStore expectedStore = Files.getFileStore(parent);
        requireSameFileStore(root, expectedStore);

        Files.walkFileTree(root, new SimpleFileVisitor<>() {
            @Override
            public FileVisitResult preVisitDirectory(Path candidate, BasicFileAttributes attributes)
                    throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isDirectory())
                    throw new IOException("Journal-owned tree contains a non-directory entry: " + candidate);
                requireSameFileStore(candidate, expectedStore);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFile(Path candidate, BasicFileAttributes attributes)
                    throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isRegularFile())
                    throw new IOException("Journal-owned tree contains a non-regular entry: " + candidate);
                requireSameFileStore(candidate, expectedStore);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFileFailed(Path candidate, IOException failure) throws IOException {
                throw failure;
            }
        });

        Files.walkFileTree(root, new SimpleFileVisitor<>() {
            @Override
            public FileVisitResult preVisitDirectory(Path candidate, BasicFileAttributes attributes)
                    throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isDirectory())
                    throw new IOException("Journal-owned tree changed during cleanup: " + candidate);
                requireSameFileStore(candidate, expectedStore);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFile(Path candidate, BasicFileAttributes attributes)
                    throws IOException {
                if (attributes.isSymbolicLink() || !attributes.isRegularFile())
                    throw new IOException("Journal-owned tree changed during cleanup: " + candidate);
                requireSameFileStore(candidate, expectedStore);
                Files.delete(candidate);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFileFailed(Path candidate, IOException failure) throws IOException {
                throw failure;
            }

            @Override
            public FileVisitResult postVisitDirectory(Path candidate, IOException failure)
                    throws IOException {
                if (failure != null) throw failure;
                Files.delete(candidate);
                return FileVisitResult.CONTINUE;
            }
        });
        Files.createDirectories(root);
    }

    private static void requireSameFileStore(Path candidate, FileStore expectedStore) throws IOException {
        FileStore actualStore = Files.getFileStore(candidate);
        if (!expectedStore.equals(actualStore))
            throw new IOException("Journal-owned tree crosses a FileStore boundary: " + candidate);
    }

    private Path createScratchSpoolPath() throws IOException {
        Path scratch = Files.createTempFile(scratchDirectory, path.getFileName() + ".history-", ".spool");
        Files.delete(scratch);
        return scratch;
    }

    private JournalEventSpool createHistorySpool() throws IOException {
        String prefix = path.getFileName() + ".history-";
        Path scratch = Files.createTempFile(scratchDirectory, prefix, ".spool");
        Files.delete(scratch);
        return new JournalEventSpool(scratch);
    }

    private void writeCheckpointWithAdmission(Path destination, long watermark,
                                               JournalEventSpool source) throws IOException {
        Path absolute = destination.toAbsolutePath().normalize();
        long oldSize = JournalFileSystem.exists(absolute, LinkOption.NOFOLLOW_LINKS)
                ? Files.size(absolute) : 0L;
        long payloadBytes = source.checkpointPayloadBytes();
        long newSize = JournalCheckpoint.fileBytesForPayload(payloadBytes);
        long committedGrowth = Math.max(0L, newSize - oldSize);
        long temporaryPeak = JournalCheckpoint.temporaryPeakBytes(payloadBytes);
        long transientPeak = Math.max(0L, temporaryPeak - Math.max(0L, newSize - oldSize));
        JournalDiskBudget.Lease reservation =
                JournalDiskBudget.reserveCommitted(absolute, committedGrowth);
        JournalDiskBudget.Lease transientReservation = null;
        try {
            transientReservation = JournalDiskBudget.reserveTransient(absolute, transientPeak);
            JournalCheckpoint.writeAtomically(absolute, watermark, source);
            long publishedSize = Files.size(absolute);
            if (publishedSize != newSize)
                throw new IOException("Published checkpoint size differs from admitted size");
            JournalCommittedDiskUsage.adjustCommitted(absolute, publishedSize - oldSize);
        } catch (IOException | RuntimeException | Error failure) {
            try {
                JournalCommittedDiskUsage.reconcileRoot();
            } catch (IOException inventoryFailure) {
                reservation.retain();
                failure.addSuppressed(inventoryFailure);
            }
            throw failure;
        } finally {
            if (transientReservation != null) transientReservation.close();
            reservation.close();
        }
    }

    private void writeCompressedCheckpointWithAdmission(Path destination,long watermark,JournalEventSpool source)throws IOException{
        Path absolute=destination.toAbsolutePath().normalize();
        long oldSize=JournalFileSystem.exists(absolute,LinkOption.NOFOLLOW_LINKS)?Files.size(absolute):0L;
        long maxPrepared=JournalCheckpoint.compressedPayloadReservation(source.checkpointPayloadBytes());
        // Protect the worst-case first temporary, then admit actual compressed size for publication.
        JournalDiskBudget.Lease preparation=JournalDiskBudget.reserveTransient(absolute,maxPrepared);
        try{
            try(var payload=JournalCheckpoint.prepareCompressedPayload(absolute,watermark,source)){
                long newSize=payload.fileBytes(),growth=Math.max(0L,newSize-oldSize);
                JournalDiskBudget.Lease committed=JournalDiskBudget.reserveCommitted(absolute,growth);
                JournalDiskBudget.Lease publication=null;
                try{
                    publication=JournalDiskBudget.reserveTransient(absolute,Math.max(0L,newSize-growth));
                    payload.publish();long actual=Files.size(absolute);
                    if(actual!=newSize)throw new IOException("Compressed checkpoint size differs from admitted size");
                    JournalCommittedDiskUsage.adjustCommitted(absolute,actual-oldSize);
                }catch(IOException|RuntimeException|Error failure){
                    try{JournalCommittedDiskUsage.reconcileRoot();}
                    catch(IOException inventoryFailure){committed.retain();failure.addSuppressed(inventoryFailure);}
                    throw failure;
                }finally{if(publication!=null)publication.close();committed.close();}
            }
        }catch(IOException|RuntimeException|Error failure){
            // Marker and WAL remain untouched. Reconcile and retain uncertain owned temporaries.
            try{
                JournalCommittedDiskUsage.reconcileRoot();
                try(var children=Files.list(absolute.getParent())){
                    String prefix=absolute.getFileName()+".payload-";
                    if(children.anyMatch(p->p.getFileName().toString().startsWith(prefix)))preparation.retain();
                }
            }catch(IOException inventoryFailure){preparation.retain();failure.addSuppressed(inventoryFailure);}
            throw failure;
        }finally{preparation.close();}
    }

    private void writeCompactionMarkerWithAdmission(long watermark) throws IOException {
        long oldSize = JournalFileSystem.exists(compactionMarkerPath, LinkOption.NOFOLLOW_LINKS)
                ? Files.size(compactionMarkerPath) : 0L;
        long committedGrowth = Math.max(0L, MAX_COMPACTION_MARKER_BYTES - oldSize);
        JournalDiskBudget.Lease reservation =
                JournalDiskBudget.reserveCommitted(compactionMarkerPath, committedGrowth);
        try {
            JournalCompactionMarker.writeAtomically(compactionMarkerPath, watermark);
            long newSize = Files.size(compactionMarkerPath);
            JournalCommittedDiskUsage.adjustCommitted(compactionMarkerPath, newSize - oldSize);
        } catch (IOException | RuntimeException | Error failure) {
            try {
                JournalCommittedDiskUsage.reconcileRoot();
            } catch (IOException inventoryFailure) {
                reservation.retain();
                failure.addSuppressed(inventoryFailure);
            }
            throw failure;
        } finally {
            reservation.close();
        }
    }

    private void reconcileCommittedDiskUsage() throws IOException {
        try {
            JournalCommittedDiskUsage.reconcile(path, checkpointPath, compactionMarkerPath,
                    scratchDirectory, indexDirectory);
        } catch (IOException failure) {
            poisoned = true;
            throw new IOException("Committed journal disk inventory failed; journal is fail-closed until reopen: "
                    + path, failure);
        }
    }

    /** Only payloads produced by encodeCurrentEvent, after WAL durability. */
    private void appendEncodedToHistory(byte[] payload) throws IOException {
        try {
            history.appendEncodedCurrentV4(payload);
        } catch (IOException | RuntimeException | Error failure) {
            // The WAL frame is already durable. Reopen/recovery is required to rebuild scratch history.
            poisoned = true;
            throw failure;
        }
    }

    private void ensureEventCapacity() throws IOException {
        // Check the actual spool bound before any WAL append or expensive maintenance.
        history.ensureEventCapacity();
        if (automaticCompactionFailure != null)
            throw new IOException("Automatic journal compaction is paused after a maintenance failure; "
                    + "resolve the cause and explicitly compact or reopen before resuming generation",
                    automaticCompactionFailure);
        // A large *retained* checkpoint is already compacted. Counting it again caused a
        // full no-progress sort at every append, holding the journal lock across shutdown.
        if (nextSequence - 1L - checkpointWatermark >= COMPACTION_EVENT_INTERVAL)
            compact(true);
    }

    private static IOException capacityExceeded(String index, long current, long maximum) {
        return new JournalCapacityException("WAL retained-index capacity reached for " + index + " (current="
                + current + ", maximum=" + maximum + "). Generation is paused fail-closed; "
                + "no committed identity was evicted. Resolve the configured journal quota before resuming.");
    }
    public boolean isAnchorCompleted(String worldKey, ChunkPos anchor) {
        lock.lock();
        try {
            ensureOpen(); return readAnchorSequence("completed-anchors", new AnchorId(worldKey, anchor)) != null; }
        catch (IOException failure) { throw new IllegalStateException("Could not read completed-anchor index", failure); }
        finally { lock.unlock(); }
    }
    public long lastSequence() {
        lock.lock();
        try {
            ensureOpen();
            return nextSequence - 1;
        } catch (IOException failure) {
            throw new IllegalStateException("Placement journal is not readable", failure);
        } finally {
            lock.unlock();
        }
    }
    public Path path() { return path; }

    private void appendFrame(byte[] payload) throws IOException {
        appendFrame(payload, null);
    }

    private void appendFrame(byte[] payload, JournalDiskBudget.Lease admittedReservation) throws IOException {
        ensureOpen();
        if (payload.length > MAX_FRAME) throw new JournalCapacityException("Journal frame exceeds maximum size");
        // Current v4 WAL and checkpoint/spool event encoding differ only by the
        // leading WAL version octet. Reject a full spool before authoritative fsync.
        history.ensureEncodedCapacity(payload.length - 1);
        CRC32C crc = new CRC32C(); crc.update(payload, 0, payload.length);
        ByteBuffer header = ByteBuffer.allocate(HEADER_BYTES);
        header.putInt(MAGIC).putInt(payload.length).flip();
        ByteBuffer body = ByteBuffer.wrap(payload);
        ByteBuffer trailer = ByteBuffer.allocate(TRAILER_BYTES);
        trailer.putInt((int) crc.getValue()).flip();
        long start = channel.size();
        channel.position(start);
        long frameBytes = HEADER_BYTES + (long) payload.length + TRAILER_BYTES;
        JournalDiskBudget.Lease diskReservation = admittedReservation == null
                ? JournalDiskBudget.reserveCommitted(path, frameBytes) : admittedReservation;
        boolean retainReservation = false;
        try {
            // Write the existing payload array directly. Allocating one combined frame buffer
            // duplicated up to MAX_FRAME bytes for every concurrent append.
            // Gathering writes consume buffers in order, even when a short write ends
            // inside a buffer. Only a drained trailer permits the durability fence.
            ByteBuffer[] frame = {header, body, trailer};
            while (trailer.hasRemaining()) {
                if (channel.write(frame) == 0) throw new IOException("WAL append made no progress");
            }
            channel.force(true);
            JournalCommittedDiskUsage.adjustCommitted(path, frameBytes);
        } catch (IOException | RuntimeException | Error failure) {
            try {
                channel.truncate(start);
                channel.force(true);
            } catch (IOException | RuntimeException | Error rollbackFailure) {
                poisoned = true;
                retainReservation = true;
                if (failure != rollbackFailure) failure.addSuppressed(rollbackFailure);
            }
            try {
                JournalCommittedDiskUsage.reconcileRoot();
            } catch (IOException | RuntimeException | Error inventoryFailure) {
                poisoned = true;
                retainReservation = true;
                if (failure != inventoryFailure) failure.addSuppressed(inventoryFailure);
            }
            throw failure;
        } finally {
            if (retainReservation) diskReservation.retain();
            else diskReservation.close();
        }
    }

    /** Only a provably incomplete final write may be truncated; complete corruption fails closed. */
    private void loadCheckpoint() throws IOException {
        if (!JournalFileSystem.exists(checkpointPath)) return;
        // Validate and replay in two bounded passes; avoid materializing a Snapshot event list.
        checkpointWatermark = JournalCheckpoint.readEach(checkpointPath, this::acceptRecovered);
        if (checkpointWatermark == Long.MAX_VALUE)
            throw new IOException("Checkpoint sequence watermark is exhausted");
        nextSequence = checkpointWatermark + 1;
    }

    /** A durable marker proves that the checkpoint covers every byte in the old WAL. */
    private void finishInterruptedCompaction() throws IOException {
        if (!JournalFileSystem.exists(compactionMarkerPath)) return;
        if (!JournalFileSystem.exists(checkpointPath))
            throw new IOException("WAL compaction marker exists without its checkpoint; refusing recovery");
        long markerWatermark = JournalCompactionMarker.read(compactionMarkerPath);
        if (markerWatermark != checkpointWatermark)
            throw new IOException("WAL compaction marker/checkpoint watermark mismatch");
        channel.truncate(0);
        channel.position(0);
        channel.force(true);
        Files.delete(compactionMarkerPath);
        forceDirectory(path.toAbsolutePath().getParent());
    }

    /** Linear validation of opaque block bytes, never materializing one object per write.
     * Unlike ordinary restart, this opt-in experiment accepts no checkpoint/marker or tail
     * repair and cannot replay a complex placement. Final live mutations still use ordinary
     * journal code. Exact persisted/derived bytes are compared in separate JVM tests. */
    private void recoverBlockOnlyCopy() throws IOException {
        long start = System.nanoTime(), size = channel.size();
        var header=ByteBuffer.allocate(HEADER_BYTES); var trailer=ByteBuffer.allocate(TRAILER_BYTES);
        for(long offset=0;offset<size;){
            header.clear(); if(size-offset<HEADER_BYTES || !readFully(channel,header,offset))
                throw corruption(offset,"block-only copy requires complete header");
            header.flip(); if(header.getInt()!=MAGIC)throw corruption(offset,"bad block-only frame magic");
            int len=header.getInt();
            if(len<10 || len>MAX_FRAME || size-offset<HEADER_BYTES+(long)len+TRAILER_BYTES)
                throw corruption(offset,"block-only copy requires complete bounded frame");
            // Hold the raw input and reserve capacity for one previously indexed maximum
            // value (duplicate comparison), decoded UTF-8 keys, bounded 256-target set,
            // metadata scratch and frame copies. The separate shard lock/reservation still
            // covers actual shard read/rewrite. Do not retain frame buffers across iterations.
            long envelope = JournalHeapBudget.estimateWeight(len,2,MAX_FRAME+24L*1024*1024);
            var held=JournalHeapBudget.reserve(envelope);
            try {
                byte[] raw=new byte[len];trailer.clear();
                if(!readFully(channel,ByteBuffer.wrap(raw),offset+HEADER_BYTES)
                        || !readFully(channel,trailer,offset+HEADER_BYTES+(long)len))
                    throw corruption(offset,"short block-only payload");
                var crc=new CRC32C();crc.update(raw,0,len);trailer.flip();
                if((int)crc.getValue()!=trailer.getInt())throw corruption(offset,"CRC32C mismatch");
                if(raw[0]!=VERSION || rawSequence(raw)!=nextSequence)
                    throw corruption(offset,"unsupported version or sequence");
                if(raw[1]==PLACEMENT)acceptBlockOnlyV4(raw);
                else {
                    if(raw[1]!=ANCHOR_STARTED && raw[1]!=ANCHOR_COMPLETE && raw[1]!=CHUNK_APPLIED)
                        throw corruption(offset,"unsupported nonplacement event");
                    if(len>2*1024*1024)throw corruption(offset,"oversized nonplacement metadata");
                    acceptRecovered(decode(raw),raw);
                }
                nextSequence++;offset+=HEADER_BYTES+(long)len+TRAILER_BYTES;
            } catch(EOFException | IllegalArgumentException ex) {throw new IOException("Invalid block-only frame at "+offset,ex);}
            finally {held.close();}
        }
        recoveryDurationNanos=System.nanoTime()-start;
    }

    private void acceptBlockOnlyV4(byte[] raw) throws IOException {
        var targets=new TreeSet<ChunkPos>();
        final PlacementKey key;
        try(var in=new DataInputStream(new ByteArrayInputStream(raw))){
            in.skipNBytes(10);key=new PlacementKey(readWorldKey(in),in.readLong(),new ChunkPos(in.readInt(),in.readInt()),
                readString(in),readString(in),in.readInt(),in.readInt(),in.readInt(),in.readInt(),in.readLong());
            int count=in.readInt();
            if(count<=0 || count>2_000_000)throw new IOException("Invalid block-only write count");
            int lastX=0,lastZ=0;
            for(int i=0;i<count;i++){
                int x=in.readInt();in.readInt();int z=in.readInt(),layer=in.readUnsignedByte(),n=in.readInt();
                if(layer>1 || n<1 || n>65536)throw new IOException("Invalid block-only layer/state payload");
                in.skipNBytes(n);int cx=x>>4,cz=z>>4;
                if(i==0 || cx!=lastX || cz!=lastZ){
                    PlacementRecord.addTarget(targets,new ChunkPos(cx,cz));lastX=cx;lastZ=cz;
                }
            }
            if(in.readInt()!=0 || in.readInt()!=0 || in.readInt()!=0 || in.read()!=-1)
                throw new IOException("Block-only replay refuses auxiliary intents or trailing bytes");
        }
        String id=key.stableId();byte[] prior=placementStore.get("placements",id);
        if(prior!=null) {
            // Every previous row here came from this same validated v4 block-only parser;
            // encoded strict UTF-8 + all fields are canonical. Seq is not placement identity.
            if(prior.length<10 || prior[0]!=VERSION || prior[1]!=PLACEMENT
                || !Arrays.equals(prior,10,prior.length,raw,10,raw.length))
                throw new IOException("Duplicate placement key collision in WAL");
        } else {
            placementStore.put("placements",id,raw);placementCount++;indexPlacement(id,targets);
        }
        history.appendValidatedBlockOnlyV4(raw);
    }

    private void recover() throws IOException {
        lock.lock();
        long startedAt = System.nanoTime();
        try {
            long size = channel.size(), offset = 0, validEnd = 0, lastWalSequence = 0;
            boolean incompleteTail = false, sawPostCheckpoint = false;
            ByteBuffer header = ByteBuffer.allocate(HEADER_BYTES);
            while (offset < size) {
                long remaining = size - offset;
                if (remaining < HEADER_BYTES) {
                    if (isPartialMagicPrefix(offset, (int) remaining)) {
                        incompleteTail = true;
                        break;
                    }
                    throw corruption(offset, "incomplete bytes do not match frame magic");
                }
                header.clear();
                if (!readFully(channel, header, offset)) throw corruption(offset, "incomplete frame header");
                header.flip();
                int magic = header.getInt(), length = header.getInt();
                if (magic != MAGIC) throw corruption(offset, "invalid frame magic");
                if (length < 10 || length > MAX_FRAME) throw corruption(offset, "invalid complete frame length " + length);
                long frameBytes = HEADER_BYTES + (long) length + TRAILER_BYTES;
                if (frameBytes > remaining) {
                    incompleteTail = true;
                    break;
                }
                byte[] payload = new byte[length];
                if (!readFully(channel, ByteBuffer.wrap(payload), offset + HEADER_BYTES))
                    throw corruption(offset, "could not read complete payload");
                ByteBuffer crcBuffer = ByteBuffer.allocate(TRAILER_BYTES);
                if (!readFully(channel, crcBuffer, offset + HEADER_BYTES + (long) length))
                    throw corruption(offset, "could not read complete checksum");
                crcBuffer.flip();
                CRC32C crc = new CRC32C();
                crc.update(payload, 0, payload.length);
                long rawSequence = rawSequence(payload);
                if ((int) crc.getValue() != crcBuffer.getInt()) {
                    if (isCheckpointCovered(rawSequence, lastWalSequence, sawPostCheckpoint)) {
                        lastWalSequence = rawSequence;
                        offset += frameBytes;
                        validEnd = offset;
                        continue;
                    }
                    throw corruption(offset, "CRC32C mismatch in complete frame");
                }
                JournalEvent event;
                try { event = decode(payload); }
                catch (RuntimeException | IOException malformed) {
                    if (isCheckpointCovered(rawSequence, lastWalSequence, sawPostCheckpoint)) {
                        lastWalSequence = rawSequence;
                        offset += frameBytes;
                        validEnd = offset;
                        continue;
                    }
                    throw new IOException("Corrupt complete WAL event at offset " + offset, malformed);
                }
                long sequence = eventSequence(event);
                if (sequence <= checkpointWatermark) {
                    if (!isCheckpointCovered(sequence, lastWalSequence, sawPostCheckpoint))
                        throw corruption(offset, "stale WAL sequence is out of order or follows post-checkpoint data");
                    lastWalSequence = sequence;
                    offset += frameBytes;
                    validEnd = offset;
                    continue;
                }
                if (sequence != nextSequence)
                    throw corruption(offset, "unexpected sequence " + sequence + ", expected " + nextSequence);
                sawPostCheckpoint = true;
                acceptRecovered(event, payload);
                nextSequence++;
                lastWalSequence = sequence;
                offset += frameBytes;
                validEnd = offset;
            }
            if (incompleteTail) {
                recoveredTailBytes = size - validEnd;
                preserveTornTail(validEnd, size);
                channel.truncate(validEnd);
                channel.force(true);
                // Evidence replaced the torn suffix byte-for-byte; reconcile the net-zero
                // committed-size transfer after the original WAL tail is truncated.
                JournalCommittedDiskUsage.reconcileRoot();
            } else if (validEnd != size) {
                throw corruption(validEnd, "unclassified trailing bytes");
            }
        } finally {
            recoveryDurationNanos = System.nanoTime() - startedAt;
            lock.unlock();
        }
    }

    private boolean isCheckpointCovered(long sequence, long previousWalSequence, boolean sawPostCheckpoint) {
        return checkpointWatermark > 0 && sequence > previousWalSequence
                && sequence > 0 && sequence <= checkpointWatermark && !sawPostCheckpoint;
    }

    private static long rawSequence(byte[] payload) {
        if (payload.length < 10) return -1;
        return ByteBuffer.wrap(payload, 2, Long.BYTES).getLong();
    }

    private static void forceDirectory(Path directory) throws IOException {
        if (directory == null) return;
        try (FileChannel directoryChannel = FileChannel.open(directory, READ)) {
            directoryChannel.force(true);
        }
    }

    private boolean isPartialMagicPrefix(long offset, int length) throws IOException {
        if (length < 1 || length >= HEADER_BYTES) return false;
        ByteBuffer prefix = ByteBuffer.allocate(length);
        if (!readFully(channel, prefix, offset)) return false;
        prefix.flip();
        int magicBytes = Math.min(length, Integer.BYTES);
        for (int i = 0; i < magicBytes; i++) {
            int expected = (MAGIC >>> (24 - i * 8)) & 0xff;
            if ((prefix.get() & 0xff) != expected) return false;
        }
        return true;
    }

    private IOException corruption(long offset, String reason) {
        return new IOException("Placement WAL corruption at offset " + offset + ": " + reason
                + "; original WAL left untouched: " + path);
    }

    private void preserveTornTail(long start, long end) throws IOException {
        long evidenceBytes = end - start;
        if (evidenceBytes <= 0)
            throw new IOException("Torn-tail evidence length must be positive");
        // The WAL already accounts for these bytes in J. Verify the current committed
        // quota, then reserve physical overlap while the evidence copy coexists with the WAL.
        JournalDiskBudget.Lease committedQuota = JournalDiskBudget.reserveCommitted(path, 0L);
        JournalDiskBudget.Lease diskReservation;
        try {
            diskReservation = JournalDiskBudget.reserveTransient(path, evidenceBytes);
        } catch (IOException | RuntimeException | Error admissionFailure) {
            committedQuota.close();
            throw admissionFailure;
        }
        boolean retainReservation = false;
        Path createdEvidence = null;
        try {
            String base = path.getFileName() + ".torn-" + start;
            IOException collision = null;
            for (int suffix = 0; suffix < 10_000; suffix++) {
                Path evidence = path.resolveSibling(suffix == 0 ? base : base + "-" + suffix);
                try (FileChannel output = FileChannel.open(evidence, CREATE_NEW, WRITE)) {
                    createdEvidence = evidence;
                    long position = start;
                    ByteBuffer buffer = ByteBuffer.allocate(64 * 1024);
                    while (position < end) {
                        buffer.clear();
                        buffer.limit((int) Math.min(buffer.capacity(), end - position));
                        int n = channel.read(buffer, position);
                        if (n < 0) throw new EOFException("WAL shortened while preserving tail");
                        if (n == 0) { Thread.onSpinWait(); continue; }
                        buffer.flip();
                        while (buffer.hasRemaining()) output.write(buffer);
                        position += n;
                    }
                    output.force(true);
                } catch (FileAlreadyExistsException exists) {
                    collision = new IOException("Evidence file already exists: " + evidence, exists);
                    continue;
                }
                // The WAL is truncated immediately after this method returns. Persist the
                // directory entry as well as the evidence bytes so a crash cannot lose the
                // preserved tail after the original WAL has already been shortened.
                forceDirectory(path.toAbsolutePath().getParent());
                JournalCommittedDiskUsage.adjustCommitted(evidence, evidenceBytes);
                return;
            }
            throw new IOException("Unable to create collision-safe torn-tail evidence", collision);
        } catch (IOException | RuntimeException | Error failure) {
            if (createdEvidence != null) {
                try {
                    Files.deleteIfExists(createdEvidence);
                } catch (IOException | RuntimeException | Error cleanupFailure) {
                    diskReservation.retain();
                    retainReservation = true;
                    if (cleanupFailure != failure) failure.addSuppressed(cleanupFailure);
                }
            }
            try {
                JournalCommittedDiskUsage.reconcileRoot();
            } catch (IOException inventoryFailure) {
                diskReservation.retain();
                retainReservation = true;
                failure.addSuppressed(inventoryFailure);
            }
            throw failure;
        } finally {
            if (!retainReservation) diskReservation.close();
            committedQuota.close();
        }
    }

    private void acceptRecovered(JournalEvent event) throws IOException {
        acceptRecovered(event, null);
    }

    private void acceptRecovered(JournalEvent event, byte[] validatedFrame) throws IOException {
        requirePolicyWorld(switch(event){
            case JournalEvent.PlacementCommitted p -> p.record().key().worldKey();
            case JournalEvent.AnchorStarted a -> a.worldKey();
            case JournalEvent.AnchorCompleted a -> a.worldKey();
            case JournalEvent.ChunkApplied a -> a.worldKey();
        });
        boolean indexedHistoryAppended = false;
        if (event instanceof JournalEvent.PlacementCommitted p) {
            worldKeyBytes(p.record().key().worldKey());
            String id = p.record().key().stableId();
            PlacementRecord previous = loadPlacement(id);
            if (previous != null) historyNeedsIdentityDedup = true;
            if (previous != null && !sameRecord(previous, p.record()))
                throw new IOException("Duplicate placement key collision in WAL");
            if (previous == null) {
                // WAL recovery has already checked CRC, decoded every intent and verified
                // the sequence. Checkpoint and older formats still need v4 encoding.
                byte[] encoded = validatedFrame != null && validatedFrame[0] == VERSION
                        ? validatedFrame : encodePlacement(p.sequence(), p.record());
                Set<ChunkPos> targets = checkedTargets(p.record());
                validateEntitySpawnOwnership(id, p.record());
                byte[] storedValue=encoded;
                if(spoolLocations()){
                    storedValue=history.appendIndexedCurrentPlacement(encoded).encode();
                    indexedHistoryAppended=true;
                }
                placementStore.put("placements", id, storedValue);
                placementCount++;
                publishEntitySpawnOwners(id, p.record());
                indexPlacement(id, targets);
            }
        } else if (event instanceof JournalEvent.AnchorStarted a) {
            int identityBytes = worldKeyBytes(a.worldKey());
            AnchorId id = new AnchorId(a.worldKey(), a.anchor());
            Long existingSequence = readAnchorSequence("started-anchors", id);
            if (existingSequence != null) historyNeedsIdentityDedup = true;
            boolean newIdentity = existingSequence == null;
            ensureAnchorCapacity(id);
            if (newIdentity) {
                ensureIdentityCapacity(identityBytes);
                writeAnchorSequence("started-anchors", id, a.sequence());
                startedAnchorCount++;
                retainedIdentityBytes += identityBytes;
            }
        } else if (event instanceof JournalEvent.AnchorCompleted a) {
            int identityBytes = worldKeyBytes(a.worldKey());
            AnchorId id = new AnchorId(a.worldKey(), a.anchor());
            Long startedSequence = readAnchorSequence("started-anchors", id);
            boolean newIdentity = startedSequence == null;
            ensureAnchorCapacity(id);
            if (newIdentity) ensureIdentityCapacity(identityBytes);
            Long completedSequence = readAnchorSequence("completed-anchors", id);
            if (completedSequence != null) historyNeedsIdentityDedup = true;
            if (completedSequence == null && completedAnchorCount >= MAX_RETAINED_ANCHORS)
                throw capacityExceeded("completed-anchor index", completedAnchorCount, MAX_RETAINED_ANCHORS);
            if (newIdentity) {
                writeAnchorSequence("started-anchors", id, a.sequence());
                startedAnchorCount++;
                retainedIdentityBytes += identityBytes;
            }
            if (completedSequence == null) {
                writeAnchorSequence("completed-anchors", id, a.sequence());
                completedAnchorCount++;
            }
        } else if (event instanceof JournalEvent.ChunkApplied a) {
            int identityBytes = worldKeyBytes(a.worldKey());
            ChunkId id = new ChunkId(a.worldKey(), a.target());
            AppliedChunkState previous = readAppliedChunkState(id);
            if (previous != null) historyNeedsIdentityDedup = true;
            boolean newIdentity = previous == null;
            if (newIdentity && appliedChunkCount >= MAX_RETAINED_APPLIED_CHUNKS)
                throw capacityExceeded("applied-chunk index", appliedChunkCount, MAX_RETAINED_APPLIED_CHUNKS);
            if (newIdentity) ensureIdentityCapacity(identityBytes);
            writeAppliedChunkState(id, new AppliedChunkState(a.digest(), a.sequence()));
            if (newIdentity) {
                appliedChunkCount++;
                retainedIdentityBytes += identityBytes;
            }
        }
        if(!indexedHistoryAppended)history.append(event);
    }

    // Shared with the offline smoke verifier. Does not open a journal or rebuild derived files.
    static JournalEvent decode(byte[] payload) throws IOException {
        try (DataInputStream in = new DataInputStream(new ByteArrayInputStream(payload))) {
            int version = in.readUnsignedByte(), type = in.readUnsignedByte(); long seq = in.readLong();
            if (version < 1 || version > VERSION) throw new IOException("Unsupported journal version " + version);
            JournalEvent result;
            if (type == PLACEMENT) {
                String worldKey = readString(in);
                worldKeyBytes(worldKey);
                PlacementKey key = new PlacementKey(worldKey, in.readLong(),
                        new ChunkPos(in.readInt(), in.readInt()), readString(in), readString(in),
                        in.readInt(), in.readInt(), in.readInt(), in.readInt(), in.readLong());
                int count = in.readInt(); if (count < 0 || count > 2_000_000) throw new IOException("Invalid write count");
                List<BlockWrite> writes = new ArrayList<>(count);
                for (int i = 0; i < count; i++) {
                    int x=in.readInt(), y=in.readInt(), z=in.readInt(), layer=in.readUnsignedByte(), n=in.readInt();
                    if (n < 1 || n > 65_536) throw new IOException("Invalid state payload size");
                    byte[] state = in.readNBytes(n); if (state.length != n) throw new EOFException();
                    writes.add(new BlockWrite(x,y,z,layer,state));
                }
                List<BlockEntityIntent> blockEntities = new ArrayList<>();
                List<PhysicsIntent> physics = new ArrayList<>();
                if (version >= 3) {
                    int entityCount = in.readInt();
                    if (entityCount < 0 || entityCount > 65_536) throw new IOException("Invalid block entity intent count");
                    for (int i=0;i<entityCount;i++) {
                        int x=in.readInt(), y=in.readInt(), z=in.readInt(); String entityType=readString(in);
                        int n=in.readInt(); if(n<1||n>1_048_576) throw new IOException("Invalid block entity payload size");
                        byte[] entityPayload=in.readNBytes(n); if(entityPayload.length!=n) throw new EOFException();
                        blockEntities.add(new BlockEntityIntent(x,y,z,entityType,entityPayload));
                    }
                    int physicsCount=in.readInt();
                    if (physicsCount < 0 || physicsCount > 2_000_000) throw new IOException("Invalid physics intent count");
                    for (int i=0;i<physicsCount;i++) physics.add(new PhysicsIntent(in.readInt(),in.readInt(),in.readInt(),in.readBoolean()));
                }
                List<EntitySpawnIntent> entitySpawns = new ArrayList<>();
                if (version >= 4) {
                    int spawnCount = in.readInt();
                    if (spawnCount < 0 || spawnCount > 65_536) throw new IOException("Invalid entity spawn intent count");
                    for (int i=0;i<spawnCount;i++) {
                        java.util.UUID uuid = new java.util.UUID(in.readLong(), in.readLong());
                        String entityType = readString(in);
                        double x=in.readDouble(), y=in.readDouble(), z=in.readDouble();
                        float yaw=in.readFloat(), pitch=in.readFloat();
                        int n=in.readInt(); if(n<0||n>1_048_576) throw new IOException("Invalid entity spawn payload size");
                        byte[] entityPayload=in.readNBytes(n); if(entityPayload.length!=n) throw new EOFException();
                        entitySpawns.add(new EntitySpawnIntent(uuid, entityType, x,y,z,yaw,pitch,entityPayload));
                    }
                }
                if (writes.isEmpty() && blockEntities.isEmpty() && physics.isEmpty() && entitySpawns.isEmpty()) throw new IOException("Empty placement record");
                result = new JournalEvent.PlacementCommitted(seq, new PlacementRecord(key, writes, blockEntities, physics, entitySpawns));
            } else if (type == ANCHOR_COMPLETE) {
                result = new JournalEvent.AnchorCompleted(seq, readWorldKey(in), new ChunkPos(in.readInt(), in.readInt()));
            } else if (type == ANCHOR_STARTED) {
                if (version < 2) throw new IOException("Anchor-start event requires journal version 2");
                result = new JournalEvent.AnchorStarted(seq, readWorldKey(in), new ChunkPos(in.readInt(), in.readInt()));
            } else if (type == CHUNK_APPLIED) {
                if (version < 2) throw new IOException("Chunk-applied event requires journal version 2");
                result = new JournalEvent.ChunkApplied(seq, readWorldKey(in), new ChunkPos(in.readInt(), in.readInt()), readString(in));
            } else throw new IOException("Unknown journal event type " + type);
            if (in.available() != 0) throw new IOException("Trailing bytes in journal event");
            return result;
        }
    }

    /**
     * Caps serialized payload growth while encoding. The previous implementation built the
     * entire placement in an unbounded ByteArrayOutputStream and checked MAX_FRAME only after
     * allocation, allowing a single oversized placement to exhaust heap before rejection.
     */
    static final class BoundedOutputStream extends OutputStream {
        private final OutputStream delegate;
        private final long maximumBytes;
        private long writtenBytes;

        BoundedOutputStream(OutputStream delegate, long maximumBytes) {
            this.delegate = Objects.requireNonNull(delegate, "delegate");
            if (maximumBytes < 0) throw new IllegalArgumentException("maximumBytes must be non-negative");
            this.maximumBytes = maximumBytes;
        }

        @Override public void write(int value) throws IOException {
            reserve(1);
            delegate.write(value);
        }

        @Override public void write(byte[] bytes, int offset, int length) throws IOException {
            Objects.checkFromIndexSize(offset, length, bytes.length);
            reserve(length);
            delegate.write(bytes, offset, length);
        }

        @Override public void flush() throws IOException { delegate.flush(); }
        @Override public void close() throws IOException { delegate.close(); }

        private void reserve(int length) throws IOException {
            if (length > maximumBytes - writtenBytes)
                throw new JournalCapacityException("Journal frame exceeds maximum size while encoding (limit "
                        + maximumBytes + " bytes)");
            writtenBytes += length;
        }
    }

    private static byte[] encodePlacement(long seq, PlacementRecord record) throws IOException {
        return encodeCurrentEvent(new JournalEvent.PlacementCommitted(seq, record));
    }

    /** The v4 WAL and current spool use one event codec. The WAL adds a version octet.
     * Sharing the writer prevents divergence and retains the hard frame bound during encoding. */
    static byte[] encodeCurrentEvent(JournalEvent event) throws IOException {
        return encodeCurrentEvent(event,MAX_FRAME);
    }

    private static byte[] encodeCurrentEvent(JournalEvent event,long maximumBytes) throws IOException {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (DataOutputStream out = new DataOutputStream(new BoundedOutputStream(bytes, Math.min(MAX_FRAME,maximumBytes)))) {
            out.writeByte(VERSION);
            JournalCheckpoint.writeEvent(out, event);
        }
        return bytes.toByteArray();
    }

    private static boolean readFully(FileChannel c, ByteBuffer b, long position) throws IOException {
        while (b.hasRemaining()) { int n=c.read(b,position); if(n<0)return false; if(n==0)continue; position+=n; }
        return true;
    }
    private static String readString(DataInput in)throws IOException{
        int n=in.readInt();if(n<0||n>1_048_576)throw new IOException("Invalid string length");byte[] b=new byte[n];in.readFully(b);
        try {
            return StandardCharsets.UTF_8.newDecoder()
                    .onMalformedInput(CodingErrorAction.REPORT)
                    .onUnmappableCharacter(CodingErrorAction.REPORT)
                    .decode(ByteBuffer.wrap(b)).toString();
        } catch (CharacterCodingException malformed) {
            throw new IOException("Invalid UTF-8 string in journal", malformed);
        }
    }
    private static String readWorldKey(DataInput in) throws IOException {
        String value = readString(in);
        worldKeyBytes(value);
        return value;
    }
    private static int worldKeyBytes(String value) throws IOException {
        if (value == null || value.isBlank()) throw new IOException("World key must be non-blank");
        int length = value.getBytes(StandardCharsets.UTF_8).length;
        if (length > MAX_WORLD_KEY_BYTES)
            throw new IOException("World key exceeds " + MAX_WORLD_KEY_BYTES + " UTF-8 bytes");
        return length;
    }
    private static long eventSequence(JournalEvent e){
        if(e instanceof JournalEvent.PlacementCommitted p)return p.sequence();
        if(e instanceof JournalEvent.AnchorStarted a)return a.sequence();
        if(e instanceof JournalEvent.AnchorCompleted a)return a.sequence();
        return ((JournalEvent.ChunkApplied)e).sequence();
    }
    private long sequenceOfPlacement(String id) throws IOException {
        byte[] encoded = readPlacementBytes(id);
        if (encoded == null)
            throw new IOException("Missing disk-backed placement sequence: " + id);
        JournalEvent event = decode(encoded);
        if (!(event instanceof JournalEvent.PlacementCommitted committed)
                || !committed.record().key().stableId().equals(id)) {
            throw new IOException("Disk-backed placement sequence identity mismatch: " + id);
        }
        long sequence = committed.sequence();
        if (sequence <= 0)
            throw new IOException("Invalid disk-backed placement sequence for " + id + ": " + sequence);
        return sequence;
    }
    private long sequenceOfAnchor(AnchorId id) {
        try { return requiredSequence(readAnchorSequence("completed-anchors", id), "completed anchor", id); }
        catch (IOException failure) { throw new IllegalStateException("Could not read completed-anchor sequence", failure); }
    }
    private long sequenceOfAnchorStarted(AnchorId id) {
        try { return requiredSequence(readAnchorSequence("started-anchors", id), "started anchor", id); }
        catch (IOException failure) { throw new IllegalStateException("Could not read started-anchor sequence", failure); }
    }
    private long sequenceOfApplied(ChunkId id, String digest) {
        try {
            AppliedChunkState state = readAppliedChunkState(id);
            if (state == null || !digest.equals(state.digest()))
                throw new IllegalStateException("Applied digest index mismatch: " + id);
            return state.sequence();
        } catch (IOException failure) {
            throw new IllegalStateException("Could not read applied-chunk sequence", failure);
        }
    }
    private static long requiredSequence(Long sequence, String kind, Object id) {
        if (sequence == null) throw new IllegalStateException("Missing " + kind + " sequence index: " + id);
        return sequence;
    }
    private static boolean sameRecord(PlacementRecord a,PlacementRecord b){return a.key().equals(b.key())&&a.writes().equals(b.writes())&&a.blockEntities().equals(b.blockEntities())&&a.physics().equals(b.physics())&&a.entitySpawns().equals(b.entitySpawns());}
    private record AnchorId(String worldKey,ChunkPos anchor){}
    private record ChunkId(String worldKey,ChunkPos target){}
    private record AppliedChunkState(String digest, long sequence) { }
    @Override public void close() throws IOException {
        lock.lock();
        try {
            if (closed) return;
            closed = true;
            closeResources(
                    () -> channel.force(true),
                    () -> {
                        history.close();
                        JournalCommittedDiskUsage.unregisterActiveScratch(scratchDirectory);
                    },
                    placementStore::close,
                    this::reconcileCommittedDiskUsage,
                    processLock::release,
                    channel::close);
        } finally { lock.unlock(); }
    }

    @FunctionalInterface
    interface CloseAction {
        void run() throws IOException;
    }

    /** Attempts every owned-resource close action and preserves the first failure category. */
    static void closeResources(CloseAction... actions) throws IOException {
        Throwable failure = null;
        for (CloseAction action : actions) {
            try {
                action.run();
            } catch (IOException | RuntimeException | Error next) {
                if (failure == null) failure = next;
                else if (failure != next) failure.addSuppressed(next);
            }
        }
        if (failure instanceof IOException ioFailure) throw ioFailure;
        if (failure instanceof RuntimeException runtimeFailure) throw runtimeFailure;
        if (failure instanceof Error errorFailure) throw errorFailure;
    }

    /**
     * Whether this instance has latched an uncertain mutation or failed automatic
     * maintenance. Retrying generation cannot repair it: reopen/recovery (or, for
     * an automatic-maintenance failure, successful explicit maintenance) is needed.
     * Ordinary pre-WAL heap/free-space admission failures do not set this state.
     */
    public boolean requiresMaintenance() {
        lock.lock();
        try {
            return poisoned || automaticCompactionFailure != null;
        } finally {
            lock.unlock();
        }
    }

    private void ensureOpen() throws IOException {
        if (closed || !channel.isOpen()) throw new IOException("Placement journal is closed: " + path);
        if (poisoned) throw new IOException("Placement journal is poisoned after a failed append rollback: " + path);
    }

    /**
     * Returns a fresh process-wide summary of retained torn-tail evidence.
     * This performs a complete journal-root inventory scan and must only be used by
     * diagnostics/management code, never by chunk-generation hot paths.
     */
    public TornTailEvidenceSummary tornTailEvidenceSummary() throws IOException {
        JournalCommittedDiskUsage.TornTailEvidenceSummary summary =
                JournalCommittedDiskUsage.tornTailEvidenceSummary();
        return new TornTailEvidenceSummary(summary.fileCount(), summary.totalBytes(),
                summary.oldestModifiedEpochMillis());
    }

    public record TornTailEvidenceSummary(long fileCount, long totalBytes,
                                          long oldestModifiedEpochMillis) {
        public long oldestAgeMillis() {
            if (fileCount == 0L) return 0L;
            long now = System.currentTimeMillis();
            if (oldestModifiedEpochMillis >= now) return 0L;
            try {
                return Math.subtractExact(now, oldestModifiedEpochMillis);
            } catch (ArithmeticException overflow) {
                return Long.MAX_VALUE;
            }
        }
    }

    public JournalStats stats() throws IOException {
        lock.lock();
        try {
            ensureOpen();
            return new JournalStats(channel.size(), history.eventCount(), placementCount, startedAnchorCount,
                    completedAnchorCount, appliedChunkCount, nextSequence - 1,
                    recoveryDurationNanos, recoveredTailBytes);
        } finally { lock.unlock(); }
    }

    public record JournalStats(long walBytes, long eventCount, long placementCount,
                               long startedAnchorCount, long completedAnchorCount,
                               long appliedChunkCount, long lastSequence,
                               long recoveryDurationNanos, long recoveredTailBytes) { }
}
