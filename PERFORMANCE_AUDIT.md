# Performance audit — static review, not measured acceptance
Baseline ad216858d5eb195e3ade608ed5c48561d95fa224. Target 2 CPU / 4096 MiB / 15 GB. Existing CI must continue. Findings are candidates, not verified speedups. Preserve WAL durability, deterministic ordering, quotas and recovery.

## Scheduler and lifecycle
- A01 Critical investigation: TerraGenerator PopulateStage registers targets before CrossChunkApplyStage registers again; investigate COMPLETE demand propagation through Core lighting, dependency-only requests and finalization. Duplicate registration alone does not prove recursion.
- A02 High: CrossChunkDependencyScheduler per-barrier 250ms retry scans overlap, allocate ChunkPos and call requester.isInFlight under shared lock. Investigate shared event-driven bounded queue with fallback retry.
- A03 High: openAnchor holds scheduler lock during journal.appendAnchorStarted. Investigate reservation protocol and shorter critical section, retaining atomic ownership and durable start.
- A04 Medium: PnxGenerationJournalRuntime.requestAnchor repeats disk-backed completion checks and PNX ownership checks; consolidate only with safe race semantics.
- A05 High: PnxCrossChunkFinalizer requests COMPLETE and schedules synchronous persistence through PnxLevelExecutor. Measure tick stalls and prepared handle retention; investigate explicit completion notification and safe save ownership.
- A06 Medium: TerraGenerator startup continental sample, per-anchor INFO logs and synchronized runtime getter. Gate optional diagnostics, preserve required acceptance evidence. Terrain surface scan already capped in ad21685.

## Journal and projection
- A07 High: JournalShardedIndex.preflightBatch (120–230) groups mutations then recomputes encodedPayloadLength after every mutation, repeats shard path/hash and filesystem admissions. Incremental exact byte accounting and precomputed mutation metadata could avoid repeated full scans. Preserve peak reservations.
- A08 High: JournalShardedIndex.publishShard (330–425) rewrites entire shard, creates temporary file, forces file and directory per publication. Measure write amplification; consider transactional per-shard batching or rebuildable index redesign only after crash consistency proof. Never simply remove fsync.
- A09 High: PlacementJournal.placementDigestFor (558–616) holds global journal lock while loading and decoding all target placements and hashing. Investigate immutable versioned snapshot or revision-keyed bounded digest cache with invalidation. Heap reservation lifetime requires review.
- A10 Medium: PlacementDigest.writeRecord (70–125) traverses writes multiple times, creates three intent lists and sorts them per record, compares UUID strings. Optimize empty paths and coordinate filtering; require byte-identical digest and ordering.
- A11 High: PlacementProjection (1–95) independently canonicalizes/sorts records for block, block entity, entity spawn and physics projections. Reuse one validated ordered snapshot; consider packed local coordinates and bounded primitive maps with identical winner rules.
- A12 Medium: PlacementJournal.placementsForUnsafe sorts by stableId after reading target IDs; verify index ordering and whether redundant sort can be removed without weakening validation.

## Coverage
Reviewed TerraGenerator, scheduler/runtime/finalizer sections, JournalShardedIndex preflight/publication, PlacementJournal digest/materialization, PlacementDigest streaming, PlacementProjection. Not a full audit of 84 Java files or Core/Terra patches. Next: journal codecs, placement records, PNXServerWorld and block delegates, then Core generation/light patches. No runtime source modifications in this audit.

## Placement identity and block adapter review
- A13 High: PlacementKey.stableId recomputes canonical strings, UTF-8 bytes and SHA-256 on every call. Cache immutable identity per placement, preserving exact digest bytes.
- A14 Medium: BlockWrite clones canonical payload on construction and every accessor; chunk() creates coordinate objects. Investigate immutable payload sharing and direct coordinate comparisons without exposing mutable arrays.
- A15 Medium: PlacementRecord.targetChunks builds a TreeSet by traversing every intent each invocation; reuse validated immutable target set where repeated. Skip empty duplicate-check collections.
- A16 High: PnxBlockStateCodec.encode repeatedly allocates property lists, sorts, converts strings and serializes identical states. Investigate bounded registry-scoped canonical encoding cache with safe ownership.
- A17 High: PnxBlockStateCodec.decode repeatedly parses strings, allocates maps/lists and resolves registry properties. Investigate bounded canonical payload cache and property-free fast path, retaining validation and registry lifecycle.
- A18 High: PNXServerWorld root/nested transactions allocate BlockManager and intent lists; after WAL commit anchor-local blocks are copied into another BlockManager then merged. Investigate compact staging and direct filtered merge with identical savepoint/rollback and WAL-first semantics.
Coverage increment: four complete small files (PlacementKey, BlockWrite, PlacementRecord, PnxBlockStateCodec), partial PNXServerWorld (transaction setup/commit). No runtime code changes; no measured performance claims.

## Hot block access and staged entities
- A19 High: PNXServerWorld.setBlockState encodes native water state then immediately decodes it for staging. Investigate native-state water policy path, preserving exact layer semantics and canonical WAL encoding at commit. Prior water optimizations must be distinguished from this remaining path.
- A20 High: PNXServerWorld.readOldBlock/getBlockState traverse nested transaction caches and unconditionally query batch cache and loaded chunk even on local cache hit. Short-circuit redundant lookups, preserving guard accounting and consistent read semantics.
- A21 Medium: PNXServerWorld.recordBlockEntityIntent removes matching coordinates via linear list scan for every update; captureDefaultBlockEntityIntents scans list again per candidate. Use bounded coordinate-indexed ordered storage preserving last-write and guard counts.
- A22 High investigation: PNXServerWorld.setBlockState scans properties for waterlogged and may construct native Block for waterlogging capability on each write. Cache registry-scoped immutable metadata, verify all state-dependent cases.
- A23 Medium: PNXServerWorld inline Sponge NBT parses SNBT on every block write; investigate bounded immutable parsed-template cache with deep-copy ownership and coordinate-specific intents.
- A24 Medium: PnxPlacementRecordFactory grows an un-sized ArrayList of BlockWrite and then PlacementRecord copies it. Investigate exact capacity and immutable ownership; codec and payload costs covered by A14/A16.
Coverage: additional PNXServerWorld read/write and entity methods, PNXProtoWorld (thin forwarding, no material finding), PnxPlacementRecordFactory, PnxPlacementCommitter (thin bridge, no independent finding), partial PNXBlockStateDelegate. No runtime changes or benchmark results. Next inspect guard and seasonal hot paths.

## Guard and climate
- A25 Low: PlacementGuardContext allocates an ArrayDeque per root lifecycle despite disallowing nested root guards; use a single ThreadLocal guard slot with same owner and close checks.
- A26 Medium: PlacementRuntimeGuard.snapshot freezes two bounds objects and creates snapshot even when caller only checks state; complete also returns snapshot. Separate cheap state access from evidence snapshot, preserve counters and observed bounds.
- A27 Medium: SeasonalClimateController.apply queries procedural biome provider on each player pass; investigate bounded cache keyed by world, exact relevant coordinates and pack lifecycle, not coarse region alone. Measure on two players before prioritizing.
- A28 Low: SeasonalClimateModel repeatedly normalizes biome IDs, allocates varargs arrays and Climate/State objects, calls Season.values() per resolve. Precompute immutable biome metadata and enum array; preserve weather/time semantics.
- A29 Medium: SeasonalClimateModel.drought reconstructs four previous weather windows for eligible grass. Investigate bounded reuse keyed by seed, region, climate inputs and weather window; preserve exact season boundaries.
Coverage: four complete files PlacementRuntimeGuard, PlacementGuardContext, SeasonalClimateController, SeasonalClimateModel. Guard checks themselves are simple primitive operations; do not remove safety checks. Climate findings lower priority than WAL and generation fan-out. No runtime changes or measurements.

## Audit restart
Coverage reset to 21/84 and A01–A29 at user request. Previous A30–A36 are withdrawn pending deeper review; historical commit c2a9161 remains available. No runtime changes.

## Deep review: heap admission call chain
- A30 High: Every index get/put and batch preflight enters JournalShardGate and calls JournalHeapBudget.reserve, which reads heap MXBean and cgroup membership/ancestor controls under a global monitor. PlacementJournal appendPlacement and per-record digest add further admissions. This multiplies OS queries per placement, not merely per chunk. Measure admissions and syscalls; consolidate bounded operation leases and retain fresh cgroup checks, fail-closed behavior and ancestor constraints.
- A31 High: On denied admission reserve invokes System.gc while caller may hold journal lock and shard gate. Multiple waiters may trigger sequential GC even if denial is caused by active reservations rather than reclaimable garbage. Distinguish structural denial from reclaimable pressure, coordinate reclamation and move waiting outside critical sections where safe. Verify via GC logs and lock timings; no proof yet of actual explicit-GC frequency.
- A32 High: appendPlacement reserves 3*MAX_FRAME+64KiB regardless of actual placement size, then releases encoding lease before appendToHistory, appendToPlacementStore and target publication, while payload and mutation arrays remain live. Admission both overestimates small encoding operations and fails to cover full ownership lifetime. Derive checked exact size before encoding, track retained arrays through final publication; preserve WAL ordering and peak budget. Related to A09 digest lifetime, distinct append path.
- A33 Medium: JournalShardGate.acquireForBatch reserves largest projected shard only; preflightBatch also retains per-mutation size lists, grouped maps and committed admission leases for entire batch. Verify aggregate live-set accounting and bound metadata separately. Do not introduce parallel shard processing until measured memory envelope is established.
Coverage: two new complete files JournalHeapBudget and JournalShardGate; revisited appendPlacement/digest and index preflight/get/put call sites in previously counted files. 23/84 touched, 33 findings. No runtime modifications. Previous withdrawn findings not reinstated automatically.

## Deep review: disk admission and WAL publication
- A34 High: For M placement-index mutations, preflightBatch performs M committed and M transient admissions, then individual put publications repeat both, in addition to WAL admission. Thus the index alone incurs 4M space queries (each Linux fast path calls getTotalSpace and getUsableSpace), device resolution and lease churn. Consolidate paired committed/transient admission using one fresh space sample and validated device identity; preserve pre-WAL peak checks and post-WAL failure recovery. Related to A07/A08 but specifically admission overhead.
- A35 High investigation: publishShard and preflight reserve committedGrowth=max(0,newSize-oldSize) plus transient=newSize, although temporary file physical peak before rename is newSize above existing committed usage. The same growth bytes appear in both physical reservations; can reject safe writes near disk floor. Separate logical committed quota from physical overlap with atomic paired lease; prove concurrent publication/maintenance/failure accounting before changing. Do not lower safety reserve.
- A36 Medium: adjustCommitted on each WAL append and shard publication resolves unix:dev, allocates HashMap copy then immutable map snapshot. Reuse verified device identity within publication transaction and update lock-owned counters; immutable snapshot only at observation boundary. Device changes must fail closed. Map size likely small, so prioritize syscall measurement over map micro-optimization.
Coverage: JournalDiskBudget and JournalCommittedDiskUsage examined with PlacementJournal appendFrame, preflightPlacementIndexes, publishTargetPlacementIndexes and JournalShardedIndex publishShard. 25/84 touched, 36 findings. Full-root scan not classified as normal hot path: cached inventory already exists. No runtime changes or measured gains.

## Deep review: scratch history and external compaction
- A37 High: JournalEventSpool.append runs checkpoint serialization once into counting stream and again into growing ByteArrayOutputStream, then copies via toByteArray; two separate heap admissions per event and flush per record. PlacementJournal already encoded authoritative WAL payload, but history uses checkpoint encoding (not assumed identical). Design shared exact-size encoding or validated format conversion, bounded reusable buffers and batched scratch writes with explicit read/rotation boundaries; preserve CRC, quota, failure poisoning and WAL-first ordering. Measure allocations and syscalls.
- A38 High: ExternalCompactor IDENTITY_ORDER calls identityKey on every comparison, recomputing stableId/SHA256 for placements and concatenating strings. Cache identity once per bounded run/merge holder, preserving exact lexical ordering and dedup semantics; related A13 but sorting amplifies calls O(n log n).
- A39 High: ExternalCompactor.encodedLength allocates entire serialized event just to count bytes; flushRun serializes it again. Every binary merge pass decodes and re-encodes complete event payloads. Consider bounded encoded record envelopes with validated identity/sequence metadata, CRC and direct byte transfer; prove byte-equivalent checkpoint and corruption rejection.
- A40 High: compact holds PlacementJournal lock through both external sorts, intermediate spools, checkpoint publication and WAL rotation. Fixed two-way merge bounds heap but causes repeated full-history I/O; identity runs remain until final cleanup even after dedup output, and dedup spool remains through sequence merge. Delete consumed scratch at verified stage boundaries, investigate budget-driven merge fan-in and snapshot/prefix compaction with safe concurrent tail handling. Do not release journal lock around current rotation without redesign. Measure lock duration, peak disk and retained heap; no assumption that compaction ran in current smoke.
Coverage: JournalEventSpool and JournalEventExternalCompactor complete, revisited PlacementJournal.compact and appendToHistory. 27/84 touched, 40 findings. No runtime changes or benchmark results.

## Deep review: checkpoint and recovery
- A41 High: JournalCheckpoint.writeAtomically serializes primitive fields through DataOutputStream/BoundedOutputStream directly to unbuffered Files.newOutputStream; scanCheckpoint likewise reads through unbuffered Channels.newInputStream. Each block has multiple primitive reads/writes, and readEach runs two passes. Add bounded buffering at file-stream boundary, retain exact digest coverage, EOF and length validation; measure syscall counts. Two validation passes themselves are intentional and not a defect.
- A42 High: spool.checkpointPayloadBytes provides exact size before writeCheckpointWithAdmission, but checkpoint writer still writes full payload temp then copies to second temp with header/hash. For spool path use known checked length, stream directly into final temporary with digest, verify actual count/length before force and atomic rename. Retain generic unknown-length path if necessary; update peak reservation only after tests. Avoids one complete payload write/read and temporary overlap.
- A43 High: PlacementJournal constructor unconditionally clears derived index and rebuilds all entries via acceptRecovered, which performs individual shard put and target-index insertion for every historical placement. This repeats whole-shard rewrites and durability fences even though recovery source is authoritative. Investigate bounded bulk rebuild into isolated unpublished index generation, validate full WAL/checkpoint and publish only on success; retain crash/failure cleanup and no stale-index trust. Existing v4 payload reuse is already implemented, not a new recommendation.
- A44 High investigation: nonempty recovery reserves 1060MiB globally, then nested spool/shard operations independently reserve heap against same available budget; maintenance envelope may overlap actual nested allocations and reject restart on target heap. Distinguish parent envelope from subleases, account simultaneously live objects, calibrate with target JDK and actual recovery sizes. Empty-open 16MiB path already exists. Do not simply reduce reserve.
Coverage: JournalCheckpoint and JournalMaintenanceGate reviewed, revisited PlacementJournal constructor/recover/acceptRecovered. 29/84 touched, 44 findings. No runtime changes or measured gains.

## Deep review: NBT and entity intents
- A45 Medium: PnxBlockEntityNbtCodec.toIntent serializes canonical NBT twice (hash-free then with hash), each via network conversion and growing byte stream plus copy. fromIntent decodes, deep-copies and serializes again to validate hash. Preserve hash bytes and identity checks; investigate streaming hash output, bounded buffers and immutable verified payload ownership. Payload limit is checked after serialization; bounded output would avoid excessive temporary allocation. Related to A14/A23, distinct NBT codec path.
- A46 Medium: PnxBlockEntityIntentApplier.preflight calls sameCanonicalIntent twice unconditionally for existing matching entities; each call copies both NBT trees and normalizes type-specific fields. Compute comparison once and reuse result; keep beehive merge and full canonical equality, not hash-only equality. Registry snapshot for rollback is intentional, not removable without factory registration guarantees.
- A47 Low: BlockEntityIntent and EntitySpawnIntent clone payload at construction and every accessor, including EntitySpawnIntentApplier's empty-payload check. Add immutable payload length and bounded internal serialization access, preserve defensive ownership. EntitySpawnIntent also recompiles regex per validation; precompile if profiling justifies. Related to A14, not independent major bottleneck.
- PhysicsIntentBatch examined: ordered TreeMap dedup and one Level executor task; possible duplicate projection work but production call path not confirmed in this iteration, no finding assigned. Entity spawn UUID lookup is already batched O(n+m); no major independent performance finding.
Coverage: six new complete files PnxBlockEntityNbtCodec, PnxBlockEntityIntentApplier, PnxEntitySpawnIntentApplier, BlockEntityIntent, EntitySpawnIntent, PhysicsIntentBatch. 35/84 touched, 47 findings. No runtime changes or benchmark results.

## Deep review: finalization and Level executor
- A48 High: PnxLevelExecutor drains an unbounded ConcurrentLinkedQueue until empty in one Level scheduler callback, including newly arriving tasks. Production finalizer schedules synchronous LevelDB persistence, digest recomputation and WAL acknowledgement on this executor. No per-tick time/task budget. Bound normal tick drain and reschedule remaining work, retain full shutdown drain and ordering; measure MSPT and queue depth. Related A05, distinct queue starvation mechanism.
- A49 High: ChunkFinalizationCoordinator.Prepared retains all decoded PlacementRecords until COMPLETE/persistence, then persist reloads all records and recomputes digest while original records remain live. Only physics projection needs original records at persistence. Prepare compact physics result and retain validated revision/digest plus handle; release full records after intent staging. Verify revision invalidation and heap ownership; do not skip stale projection validation. Related A09/A11.
- A50 Medium: PnxChunkHandle.applyProjection builds a second full decoded-write object list, reads every block back individually after batchProcess, then recalculates heightmap and reobfuscates entire chunk. Full verification is necessary because pinned batchProcess swallows exceptions. Investigate exception-propagating checked batch API and dirty-column/obfuscation work coalescing with later generation stages; preserve verification and network correctness. Measure actual costs before removing any pass.
- A51 Medium: Confirmed production physics path: resolvePhysics already deduplicates/sorts positions, then PhysicsIntentBatch.dispatch repeats TreeMap dedup/sort and allocates a future executed inline via Runnable::run. PnxChunkHandle.requireLoadedPhysicsNeighbours allocates offset arrays per position and repeatedly checks same adjacent chunks. Use validated ordered batch and preflight unique boundary neighbours on owning Level thread; preserve loaded-only guarantees, ordering and idempotent retry. Native updateAround queue behavior needs profiling before changing.
Coverage: three new complete files ChunkFinalizationCoordinator, PnxChunkHandle, PnxLevelExecutor; revisited PnxCrossChunkFinalizer and PlacementProjection. 38/84 touched, 51 findings. No runtime changes or benchmark results.

## Deep review: terrain adapter hot paths
- A52 High: PNXBlockStateDelegate.resolveProperty rebuilds translated value sets and scans native schema on every has/get/set; get and set then scan value domains again. Precompute immutable registry-scoped bidirectional property descriptors keyed by native schema, Terra identifier and complete property domain; preserve dripleaf variants and alias validation.
- A53 High: Every PNXBlockStateDelegate constructor resolves Terra identifier through synchronized global BlockStatePropertyBridge and calls concurrent schema map; each property value translation also takes same global monitor. Publish validated immutable alias snapshots after schema registration, with lifecycle-safe updates, and reuse bounded native-state wrappers where immutable. Measure contention/allocation; do not remove synchronization from mutable maps.
- A54 High: PNXProtoChunk.setBlock reads both old layers, scans properties and for water plants/waterlogged states encodes native water to bytes, copies via WaterLayerPolicy.Result then decodes immediately before writing. Unlike A19 transactional path this is direct terrain generation with no WAL payload requirement. Use native water state policy preserving exact fluid state and old layer clearing; investigate safe dry-state fast path without assuming old fluid absent.
- A55 Medium: PNXBlockStateDelegate.fromLayers constructs native Block via base.toBlock for waterlogging capability on every read; PNXBlockType.isSolid/isWater also convert to Block, latter only needs identifier. Registry-scoped metadata for verified state-dependent capabilities and direct identifier for water; related A22 but read path. Verify pinned native implementation and profile allocations before claiming savings.
Coverage: seven new complete files PNXBlockType, PNXBiomeDelegate, PNXChunkDelegate, PNXProtoChunk, PNXAdapter, BlockStatePropertyBridge, WaterLayerPolicy; completed previously partial PNXBlockStateDelegate. 45/84 touched, 55 findings. Thin biome/chunk delegates no independent material finding. No runtime changes or benchmark results.

## Deep review: configuration parsing and staged containers
- A56 Medium: PNXWorldHandle.createBlockState reconstructs complete native property-name/value sets and calls registerSchemaAliases on every invocation, even for previously registered schemas and property-free states. Constructor registration cache does not protect this explicit call. Reuse validated immutable schema descriptors (A52/A53), optionally bounded pack-scoped parsed state cache after proving wrapper immutability and registry lifecycle. Frequency during runtime versus pack load not established; do not classify as per-block terrain bottleneck without profiling.
- A57 Low: CanonicalBlockState.parse builds TreeMap then constructor copies and validates another TreeMap; property-free parse also allocates two empty maps. SpongeBlockStateSanitizer allocates a two-element array even without NBT. Use validated ownership transfer and shared immutable empty map, preserving strict grammar. Secondary to A56; existing ASCII identifier validation already optimized.
- A58 Medium: SpongeSnbtParser.readScalar uses String.matches with two regexes for unsuffixed tokens, recompiling patterns, and readArray retains all token strings before allocating primitive array. Precompile patterns or equivalent tested scanner, bounded primitive accumulation. A23 template caching remains primary improvement; no evidence large typed arrays common in pinned pack. Preserve accepted grammar and limits.
- Staged inventory/container/base entity examined: cloning protects detached ownership and toNbt serializes bounded slot array; repeated update serialization covered by A45, no independent high-priority finding. Do not remove defensive copies without ownership proof.
Coverage: seven new complete files CanonicalBlockState, SpongeBlockStateSanitizer, SpongeSnbtParser, PNXWorldHandle, PNXStagedInventory, PNXStagedContainerDelegate, PNXStagedBlockEntityDelegate. 52/84 touched, 58 findings. No runtime changes or benchmark results.

## Deep review: spatial bounds
- A59 Medium: Bounds3i.rotate allocates an outer array and four coordinate arrays even for NONE; PlacementRuntimeGuard constructor calls it twice per root, including singleton placements. Direct quarter-turn min/max formulas or immutable precomputed rotated boxes remove these allocations; preserve exact inclusive bounds and integer overflow behavior. StructureFootprint.rotate has same implementation, but production frequency not established. Guard per-block contains checks already allocation-free.
- A60 High investigation: runtime fallback profiles allow up to 2 million writes and 2 million reads per root. These are operation ceilings, not heap admission: a large root may accumulate substantial staging data before journal admission (A18/A32). Establish actual peak staging memory and bounded transaction admission/backpressure, without reducing audited operation limits or splitting atomic structures unsafely. No evidence a current root reaches ceiling. PinnedPackReach 64 proof limits horizontal write reach, not operation count or vertical extent.
- PinnedPackReach capture is bounded and deliberately checks file identity/content across pack load; no recommendation to remove proof checks. BoundsCatalogValidator is startup-only. ScriptBoundsProfile dependency list lookup is not established as a material bottleneck.
Coverage: six new complete files ScriptBoundsProfile, HorizontalFootprintProjection, StructureFootprint, Bounds3i, PinnedPackReach, BoundsCatalogValidator; OrigenBoundsCatalog partially examined (generated entries not fully inspected), revisited PlacementRuntimeGuard. 59/84 touched including partial files, 60 findings. No runtime changes or measured gains.

## Deep review: lifecycle and diagnostics
- A61 High investigation: PnxGenerationJournalRuntime.close checks its deadline only after draining the Level executor and iterating all pending targets with synchronous persistence, and skips deadline check on persistedAny. Thus the timeout is not a bound on shutdown duration; slow synchronous I/O or continuous progress can overrun it. Measure per-phase shutdown latency, use bounded drain batches and deadline checks between operations, preserve WAL and fail-closed ownership on timeout. Do not interrupt an atomic durable write or claim this proves the historical smoke shutdown cause.
- A62 Medium: close rebuilds a filtered list of pending finalizations each loop, including timed 100ms polling when no progress. Maintain a ready-to-drain queue or versioned notifications with bounded fallback polling; preserve target ownership and retry behavior. Shutdown-only overhead, subordinate to A61.
- RuntimeCloseSequence, DiagnosticSink, GenerationDiagnostic, GenerationStageGuard, LevelLifecycleHooks, TerraPlugin and PNXPlatform reviewed in full. Diagnostics allocate on failures, not ordinary successful calls; lifecycle hook list and platform proof checks are infrequent, no independent material performance finding. PNXPlatform.dependencyReach is called at generator construction, not per block; no new hot-path finding. 
Coverage: seven new complete files above, revisited runtime close and TerraGenerator constructor. 66/84 touched including prior partial catalog, 62 findings. No runtime changes or benchmark results.

## Deep review: item and entity delegates
- A63 Medium: PNXItemDelegate.newItemStack clones the prototype then PNXItemStack constructor clones again; getItemMeta clones then PNXItemMeta constructor clones again. Use internal ownership-transfer factory for freshly detached items or remove redundant first clone where constructor already guarantees isolation; preserve prototype and metadata isolation. Loot path, not terrain hot path.
- A64 Low: PNXItemStack.setItemMeta constructs a map of enchantment delegates via getEnchantments, each delegate re-resolves native enchantment, then iterates map to reconstruct candidate enchantments. Internal native snapshot transfer could avoid intermediate map/wrappers while retaining detached ownership, candidate atomicity and damage validation. PNXItemHandle.getEnchantment scans registered enchantments on each lookup; immutable registry-scoped name index may help if repeated runtime lookups are measured. Preserve alias precedence and registry lifecycle.
- Remaining entity delegates examined: no independent material bottleneck. Staged entity stableId recomputation covered by A13; staged block entity serialization covered by A45. Spawner and sign state parsing is bounded by actual input, no measured hot-path evidence.
Coverage: twelve new complete files PNXItemDelegate, PNXItemMeta, PNXItemStack, PNXDamageableItemMeta, PNXEnchantmentDelegate, PNXItemHandle, PNXEntityType, PNXBlockEntityDelegate, PNXBlockEntityState, PNXStagedEntityDelegate, PNXStagedMobSpawnerDelegate, PNXStagedSignDelegate. 78/84 touched including prior partial files, 64 findings. No runtime changes or benchmark results.

## Initial adapter coverage completion
Reviewed BoundsViolationException, ChunkPos, PhysicsIntent, JournalEvent, JournalFileSystem, JournalCompactionMarker in full. No independent material performance findings: coordinate allocations already covered by A02/A14/A51; filesystem probes preserve fail-closed semantics; compaction marker is a small infrequent durable operation. Do not weaken atomic publication or integrity checks. Coverage 84/84 source Java files touched, 64 findings; prior partial reviews (OrigenBoundsCatalog generated entries and possible PNXServerWorld range gap) still require completion. This is not full generator audit or runtime acceptance. Next: complete partial reviews and audit Core/Terra patch chain, prioritizing demand propagation, lighting and generation ownership. No runtime changes.

## Core patch audit: generation demand and asynchronous stages
- A65 High investigation: patch 51 driveDemand always calls reevaluateAround after retainDriven, even if retention made no change. Worker handoff deduplicates only until scheduled callback begins. Repeated forced requests may repeat frontier scans and Level tasks; inspect pinned retainDriven and reevaluateAround implementation before changing. Coalesce by demand revision/frontier changes while preserving worker-origin wakeup fix and target upgrades. Related A02/A04, Core side.
- A66 High investigation: patch 53 releases inFlight on incomplete async execution but retains generation task ownership until completion. This avoids worker deadlock, but inFlight alone no longer bounds retained suspended chunks/contexts/futures. Audit independent suspended-target admission and dependency priority; never reoccupy worker slots while waiting for dependencies. No proof of unbounded actual retention until base manager and adapter admission are traced. Related A49.
- A67 Medium: patch 52 wraps every synchronous stage in completedFuture and thenCompose, including vanilla generation; patch 53 adds result mapping and completion callback. Consider synchronous fast path until first genuinely asynchronous barrier, preserving stage ordering, exceptions and executor ownership. Allocation cost not measured.
Reviewed patches 51,52,53,53d in full. 53d stops refilling when server stops; retain this fix. Lighting COMPLETE promotion remains an investigation, not confirmed by these diffs alone. Need pinned upstream ChunkGenerationManager and InitialLightingManager plus preceding patches to establish effective call chain. Adapter coverage unchanged 84/84 touched, partial reviews still outstanding. Total 67 findings. No runtime changes.

## Core source audit: scheduler refill and dependency frontier
- A68 High: root src ChunkGenerationManager.refill drains entire pending queue, validates each request under repeated queue locks, resolves chunks, computes priorities, sorts all candidates, then launches only dispatchAllowance and requeues remainder. Repeated O(N log N) work for small dispatch batches; bounded priority queue or revision-aware priority buckets, preserve stable ties, moving player priorities, stale identity and dependency checks. Confirm effective overlay parity before implementation.
- A69 High investigation: tryEnqueueStableState checks isCurrentChunk (any retained view, demand or driven owner), not whether any owner needs progress beyond current state. driveDependencies filters owners by required target, but ready enqueue does not. Dependency-only retained chunks may advance beyond required boundary when neighborhood is ready. Trace Level retention and completion paths and Terra task split; enforce explicit stage demand without breaking player-view/vanilla semantics. This supports A01 investigation but does not prove lighting requests COMPLETE directly.
- A70 Medium: driveDependencies snapshots owner array then invokes driveChunk for every missing neighbor and every owner; retainDriven deduplicates per owner, not physical acquisition across owners. Overlapping demand frontiers repeat acquireGenerationChunk/onChunkViewAcquired for same coordinate. Coalesce acquisition per physical chunk while retaining per-owner target and failure accounting; inspect Level implementation before changing.
- A65 confirmed in root source: retainDriven returns false for unchanged target; driveDemand ignores result and schedules reevaluation, dirtyCenters already deduplicates pending centers. A66 confirmed worker admission is separate from retained async ownership in launch/runTask; adapter/global caps still need tracing.
Reviewed relevant ranges of root ChunkGenerationManager (1527 lines, partial), full InitialLightingManager, InitialLightingTask and ChunkGenerationState. Root source differs from patch baseline in places; effective applied source equivalence not yet established. InitialLightingManager itself does not request COMPLETE. Total 70 findings. No runtime changes or benchmark results.

## Core ownership follow-up
- A69 strengthened: Level generationTaskReferences are distinct from chunkViewReferences; manager isCurrentChunk explicitly accepts isDriven independently of view ownership. Both enqueueStableState and tryEnqueueStableState lack a maximum required stage check, and launch only checks identity/current ownership and CAS. finishTaskExecution releases direct demand on target reached, but other driven owners may retain chunk. Terra task at NEEDS_POPULATION enters CrossChunkApplyStage.registerTarget(...,true) unconditionally, so an overadvanced retained anchor can create a new barrier. This is a concrete conditional path, not proof of historical runtime frequency. Test dependency-only anchor with overlapping owners, no view, target NEEDS_POPULATION; verify no finalization until explicit upgrade. Gate enqueue and launch by effective demand, preserve physical retention and vanilla behavior. Do not count as a new finding.
- A71 High investigation: Terra Anchor Population starts at NEEDS_STRUCTURE_PP and ends NEEDS_POPULATION, but Core requiredNeighborState/dependenciesSatisfied use hardcoded native state IDs rather than task dependency descriptor. Terra finalization starts at NEEDS_POPULATION with NONE yet Core applies vanilla parity population neighborhood requiring states 4/6. State 6 NEEDS_CFRD is skipped by fresh Terra finalization (ends at 8 NEEDS_LIGHTING), so neighbors required at 6 may need full crosschunk projection rather than merely anchor population. This can block or expand dependency frontier. Audit effective task registration and loaded-from-storage path; implement generator-specific dependency contracts only with vanilla parity and deterministic Terra read/write tests. Related A01/A69, distinct hardcoded dependency mismatch.
- A70 strengthened: Level.acquireGenerationChunk calls provider.acquireChunk and isChunkInUse for each invocation, not merely manager lookup; retainGenerationTask also cancels unload request for each owner. Provider cost still unmeasured.
Reviewed relevant Level and manager ownership/completion ranges and TerraGenerator task declarations. Total 71 findings; no runtime changes. Effective patch-chain equivalence and runtime reproduction remain outstanding.

## Core lighting audit
- A72 Medium: InitialSubChunkLighter allocates two 3072-long work bitsets (49152 bytes total), 48 queues with 128-int initial arrays (24576 bytes), 27 slots and lazy 4096-byte light arrays per instance. InitialLightingTask creates a second full workspace if a skipped neighbor starts lighting. Reuse bounded worker-owned scratch with explicit reset/rebind and no retained chunk references; preserve concurrent isolation. Existing reuse across sections within one chunk is good. Measure allocation and retained queue capacities before pooling.
- A73 Medium: InitialLightingTask fallback repeats full processSection for every previously processed section when any skipped neighbor starts lighting, including clearing/reseeding block light although the skip optimization concerns sky light only. Separate verified sky reconciliation from block propagation, track affected borders/sections, preserve concurrent light correctness and compare byte-identical results. No evidence of fallback frequency.
- A74 Medium investigation: InitialLightingManager retries DirectSkyInitializer.prepare across all sections on each failed attempt, while InitialLightingTask clears needsInitLighting per successfully processed section. Repeated direct-sky reset may redo work and requires checking partial retry correctness (already processed sections skipped). Use versioned initialization/retry state only after proving light equivalence and failure recovery. No claim that retries occur frequently.
DirectSkyInitializer and InitialSubChunkLighter reviewed in full, InitialLightingTask/Manager revisited. Uniform sky shortcuts, primitive queues, cached combined properties and lazy light buffers already present; preserve them. Root source effective overlay equivalence remains unverified. Total 74 findings. No runtime changes or benchmark results.

## Core storage audit
- A75 Medium investigation: BlockPalette disables generic threshold index and uses linear identity search on every last-value cache miss, even large diverse palettes. Benchmark adaptive reference-to-int index for large palettes, preserve first identity match and copy/read lifecycle; small palette linear scan and existing last-value cache should remain.
- A76 Medium: BlockPalette.ensureLightingPropertiesCache reallocates exact palette-size int array and copies/fills on each growth observed by lighting reads. Geometric bounded capacity or append-aware cache, preserve invalidation on clear/copy and concurrent publication. Only relevant when lighting cache is queried during palette growth.
- A77 Medium: LevelDBChunkSerializer.deserializeBlock copies each db.get byte array into allocated ioBuffer before parsing; deserializeHeightAndBiome already uses Unpooled.wrappedBuffer. Use read-only ownership-compatible wrapped buffer for section bytes if parser does not require direct memory; preserve release and malformed-input handling. No native DB zero-copy claim.
- A78 Medium investigation: Palette.writeToStoragePersistent repeatedly serializes canonical block state NBT per section save, despite read-side PaletteEntryHashCache. Bounded registry-scoped encoded persistent NBT cache for immutable canonical states, unknown-state preservation and version-specific invalidation; exact byte parity and memory budget required. Do not cache arbitrary unknown states unboundedly.
Reviewed BlockPalette and Palette fully; relevant ChunkSection and LevelDBChunkSerializer ranges partially. Existing last-value cache, non-air count, pre-sizing, combined light cache and read-side hash cache are not new findings. Total 78 findings. Effective overlay parity remains unverified. No runtime changes or benchmarks.

## Core storage: autosave and acquisition
- A79 High investigation: LevelDBProvider.saveChunks materializes all dirty COMPLETE chunks, serializes all into shared WriteBatchHelper before transferring to actual WriteBatch. No byte bound inside method; helper retains arrays during transfer, close is no-op, approximate size counts PUT entries not bytes. Peak memory scales with entire save collection. Inspect caller batch limits and DB batch implementation; bounded byte-aware batches, preserve actor metadata consistency and dirty-version/failure semantics. Autosave distinct from synchronous journal persistence.
- A80 Medium: WriteBatchHelper uses concurrent hash map/set with byte[] identity keys for every serialized operation, then replays all entries. Per-worker ordered operation buffers and bounded merge could reduce shared map contention and node allocation. Preserve current key ordering/conflict semantics and prove no duplicate logical keys across workers. No measured contention.
- A81 Medium investigation: LevelDBProvider.acquireChunk constructs empty placeholder before getOrPutChunk, so competing misses may allocate discarded full placeholders. Audit Chunk.Builder.emptyChunk and contention frequency; coordinate per-key creation without holding map locks across storage I/O. Existing loaded fast path and identity checks must remain.
Reviewed WriteBatchHelper fully and relevant LevelDBProvider/LevelDBStorage ranges. Durable writeChunk uses sync(true), autosave uses false intentionally; do not weaken journal durability. No confirmed leak from close/no-op alone. Total 81 findings. Effective overlay parity and benchmarks outstanding. No runtime changes.

## Core unload audit
- A82 High: Level.unloadChunksAndCount scans unloadQueue from beginning each batch; isChunkInUse precedes maxUnload check and age check, so retained or immature entries can consume unbounded scan work even when no unload succeeds. Use deadline-ordered eligible queue with bounded scan and ownership-change notifications; revalidate ownership before unload. Related A68 but separate queue.
- A83 High investigation: unloadChunks time budget 16ms is checked only between batches of up to 16 chunks (256 forced). Each batch snapshots entity NBT and waits for provider.saveChunks before unload. A single batch may exceed tick budget. Bound by bytes/time and separate preparation from commit with safe ownership/version checks; do not interrupt writes. Actual tick latency unmeasured.
- A84 Medium: direct synchronized Level.unloadChunk holds Level monitor across plugin event, entity snapshot and provider.saveChunk; clean chunks containing entities still serialize whole chunk. Trace monitor contention and use explicit unload reservation and versioned entity dirty tracking before narrowing lock or skipping writes. Preserve plugin cancellation and entity persistence.
A79 qualification: normal unload caller batches up to 16, forced up to 256; public maxUnload and other autosave callers still require inspection. LevelDBStorage default cache is 80MiB above 2GiB reported OS memory, write buffer 4MiB, block 160KiB; no evidence of excessive cache or container misreporting, so no separate finding. Reviewed Level unload/ownership ranges and storage options, not entire files. Total 84 findings. No runtime changes, effective overlay parity unverified.

## Core chunk lifecycle audit
- A85 Medium: persistent loading constructs a detached full Chunk with maps, locks, schedulers and network cache slots, then applyPersistentData copies arrays and reconstructs pending scheduled/random block updates into existing placeholder. Decode into detached storage DTO with validated ownership transfer and bind schedulers once; preserve placeholder identity and atomic hydration. A81 strengthened: empty placeholder eagerly allocates biome palettes, maps and schedulers, not just coordinates.
- A86 Medium: getSectionNetworkPayload serializes and allocates byte array before cache admission; replacement reserves entire new array before releasing old cache entry. At budget saturation this can reject replacement even when final retained size fits, causing repeated serialization. Use atomic replacement accounting and bounded scratch admission, preserve section/version checks and in-flight ownership. Cache-disabled serialization itself is necessary.
- A87 Medium investigation: network cache budget counts section byte arrays and tail only, releases accounting on eviction even if packet consumers or blob cache retain bytes. This is a retained-cache budget, not total network live-set limit. Trace packet/blob ownership and aggregate in-flight budget before changing; no demonstrated leak. Existing 60-second idle expiration and configurable cap <=10% heap are useful.
Reviewed Chunk constructor, hydration, unload and network payload ranges (partial 2408-line file). No new claim about dependency release without manager trace. Total 87 findings. No runtime changes or benchmarks; effective overlay parity unverified.

## Core dependency lifetime follow-up
- A88 High investigation: retainDriven retains one Level generation reference per demand/chunk pair; releaseDriven releases the entire accumulated set only when demand is released. Reaching an intermediate required stage does not itself release that pair in these methods. Long-lived demands may retain completed dependencies and overlapping ownership metadata. Trace all releaseDriven callers and subsequent neighbor reads before introducing stage-scoped leases; do not unload required Terra anchors or break deterministic reads. Measure retained chunks by owner and stage.
- A89 Medium: releaseDriven copies all driven keys into long[] and removes owner from ArrayList for each key under global drivenChunks monitor. demandsDrivingPast also scans owners and allocates array, potentially copies it again. Large overlapping frontiers amplify lock work. Consider compact owner indexes and bounded release batches preserving reference balance and cancellation atomicity; related A70 but release/snapshot path. No measured contention.
DensityCommon.ChunkCache reviewed: array-indexed marker state and lazy spline cache already optimized; no new finding without proving Terra uses native density path. Partial manager and DensityCommon review only. Total 89 findings. No runtime changes, effective overlay parity unverified.

## Pinned Terra biome pipeline
- A90 Medium: SmoothStage.apply evaluates noise before checking opposite neighbor equality. When neither pair matches, noise is unused; when exactly one pair matches both ternary outcomes are equal by equals (identity equivalence must be verified). Defer sampling at least until needed; preserve exact biome identity and deterministic pure sampler contract. No measured frequency.
- A91 Medium investigation: BiomeChunkImpl creates ViewPoint per grid cell per stage, unchanged by patch59. Escape analysis may eliminate allocations; profile before introducing reusable cursor, prove no stage retains view and preserve snapshot isolation. Existing two-array swapping avoids per-stage copies.
- A92 Medium investigation: PipelineBiomeProvider performs two sequential coordinate-warp noise samples and allocates SeededVector2Key per lookup, even repeated same x/z/seed. Cache is 64 entries by count, not weight. Measure exact-coordinate repeated calls and grid retained size; bounded seed/provider-scoped reuse or weighted cache only with output parity and measured hit rate. Do not change sequential warp or integer rounding.
Pinned PolyhedralDev/Terra 016961c19c41c2501737599175937ae40699beb1: BiomeChunkImpl, PipelineBiomeProvider, SmoothStage, FractalExpander fully read; patches59/60 fully read. Findings account for patch59 grid changes. Actual Fantasy stage usage and full effective patch parity not yet verified. Total 92 findings; no runtime changes or benchmarks.

## Pinned Terra terrain interpolation
- A93 High investigation: ElevationInterpolator mixed-biome branch evaluates the same elevation sampler at identical seed/x/z for every occurrence of a BiomeNoiseProperties in smoothing window. Cache sample per distinct properties identity within each output point, retain original accumulation order for bit parity. Uniform fast path already exists; mixed-window frequency unmeasured. Uniform detection only breaks inner loop on mismatch, can exit both loops.
- A94 Medium: ChunkInterpolator constructs 16*size Interpolator3 objects plus nested arrays per cached sampler (1536 objects for min=-64,max=320). Adjacent cells duplicate corner inputs at construction. Inspect Interpolator3 representation before replacing with flat primitive coefficient/grid storage; preserve exact interpolation arithmetic and boundary behavior. SamplerProvider bounds entry count not bytes; measure retained size and actual configured count.
- A95 High investigation: ChunkInterpolator blend loop repeatedly calls noiseHolder.getNoise with identical absolute sample coordinates for repeated properties across neighbor columns. Inspect noiseHolder caching before claiming repeated actual noise evaluation; reuse per-point properties/sample if beneficial while preserving summation order, vertical biome extrusion and provider semantics.
SamplerProvider, Sampler3D, ElevationInterpolator, ChunkInterpolator fully reviewed at pinned Terra SHA. Actual effective patch parity, noiseHolder behavior and Fantasy usage still need verification. Total 95 findings; no runtime code changes or benchmarks.

## Pinned Terra terrain fill follow-up
- A94 strengthened: each Interpolator3 owns two Interpolator objects, so 1536 cells actually retain 4608 interpolator objects (excluding arrays). Flat shared corner grid with identical lerp order is a candidate.
- A95 downgraded to medium: ThreadLocalNoiseHolder already caches last seed/x/y/z per holder, so repeated calls do not necessarily recompute noise. Remaining cost is repeated biome/property lookup, ThreadLocal access and weighted accumulation. Verify holder ownership and profile before changing.
- A96 Medium: LazilyEvaluatedInterpolator stores boxed Double[] and allocates Double per first sampled cell; primitive double[] plus initialized BitSet preserves NaN and lazy first-sample semantics. Do not alter sampling coordinates or traversal order as part of optimization.
- A97 Medium investigation: NoiseChunkGenerator3D.generateChunkData resolves biome context and palette properties on every Y of every column, even repeated identical biome; cache previous biome identity and properties locally, defer palette-specific lookups where unused. 98304 iterations for 384-height chunk. Inspect Column implementations and profile; preserve extrusion and palette depth semantics.
- A98 High investigation: NoiseChunkGenerator3D.getBlock scans from world top to requested Y for every positive density query to compute palette depth. Repeated queries on same column can repeat hundreds of samples. Inspect production callers before prioritizing; bounded per-column depth cache with exact existing semantics (not equivalent to carved generated blocks). No runtime frequency established.
Six pinned Terra files fully read: ThreadLocalNoiseHolder, Interpolator3, Interpolator, NoiseChunkGenerator3D, LazilyEvaluatedInterpolator, BiomeNoiseProperties. Total 98 findings; no runtime changes or benchmarks. Effective patch parity remains unverified.

## Pinned TerraScript block access
- A99 High investigation: BlockFunction.setBlock reads current world state before evaluating overwrite, even for constant true overwrite. This incurs adapter reads and guard accounting for every such placement. Specialize constant true only after proving read has no required guard/transaction semantics; preserve evaluation order for dynamic expressions and audited bounds. Do not bypass guard checks.
- A100 Medium: CheckBlockFunction constructs rotated vectors and full block-state string then strips properties using substring; use equivalent canonical ID access if adapter/API guarantees identical string semantics, preserve rounding and guarded read. Related A52/A53 but script string conversion path.
- A101 Medium investigation: dynamic BlockFunction has per-AST-node unbounded ConcurrentHashMap of state strings; constant variant already pre-resolves state. Measure dynamic cardinality in pinned scripts, consider bounded pack-scoped cache with registry lifetime and immutable state semantics. No demonstrated leak.
Four pinned Terra files fully read: CheckBlockFunction, BlockFunction, StructureFunction, StructureScript. Relevant StructureFunction hunks of patches01/55 inspected, nested guard already exists. Script getBlock uses WritableWorld.getBlockState, not direct NoiseChunkGenerator3D.getBlock; A98 production call chain remains unverified. Full applied patch parity pending. Total 101 findings; no runtime changes or benchmarks.

## Pinned TerraScript interpreter
- A102 Medium: Block.apply allocates immutable ReturnInfo(NONE,null) on every normal block completion, including each loop iteration; ForKeyword and WhileKeyword allocate same result on exit. Shared immutable NONE sentinel preserves control flow; JIT escape elimination may already help, profile allocations.
- A103 Medium: ForKeyword calls generic Item.apply for initializer/incrementer, NumAssignmentNode.apply boxes primitive double result although discarded; Block.apply also uses generic apply. BlockFunction and CheckBlockFunction coordinate expressions use apply().doubleValue despite primitive applyDouble support. Introduce typed statement/coordinate fast paths preserving numeric conversions, evaluation order and side effects; measure JIT behavior.
- A104 Medium investigation: Executable keeps ThreadLocal<Scope> per parsed script, initializer captures ScopeBuilder (including symbol map and parent chain). Runtime scopes retain arrays per touched script/thread and string values between invocations. Capture only immutable slot counts, assess bounded frame reuse and recursion semantics before changing lifetime. No proven leak. Scope already uses primitive indexed arrays; ScopeBuilder map copies are parse-time, not runtime.
Ten pinned Terra files fully read: Block, Scope, ForKeyword, WhileKeyword, NumberAdditionOperation, NumberVariable, Executable, Returnable, NumAssignmentNode, NumVariableReferenceNode. Applied patch parity and actual allocation profile pending. Total 104 findings; no runtime changes or benchmarks.

## Pinned Terra feature placement and locators
- A105 Medium: FeatureGenerationStage resolves biome context/stage feature list inside each subcolumn loop although biome and stage are invariant for the range; creates world column even for empty feature list or no matching distributors. Hoist invariant list, skip empty ranges and lazily construct column on first match, preserve traversal/seed/guard order. Relevant patch55 and 16-17 hunks retain these loops.
- A106 Medium investigation: SurfaceLocator and TopLocator read adjacent vertical blocks repeatedly during scans; rolling previous air-state can avoid duplicate reads in a stable scan. SurfaceLocator also allocates full clamped column boolean array even when search range is narrow/empty. Restrict representation only after verifying BinaryColumn composition semantics and guard accounting, no stale reuse across placements. Do not substitute heightmap for cave surfaces.
- A107 Medium: BinaryColumn.or/xor creates two capturing BooleanSupplier instances per evaluated height through generic operator; direct short-circuit OR and direct XOR predicates avoid intermediate suppliers, preserving evaluation order and current range semantics. JIT may eliminate allocations; profile. BinaryColumn.forEach deliberately snapshots all matches before structure generation, do not fuse scanning with writes.
Nine pinned Terra files fully read: FeatureGenerationStage, PatternLocator, SurfaceLocator, TopLocator, AdjacentPatternLocator, Sampler3DLocator, BinaryColumn and both Column interfaces/classes. Relevant feature-stage hunks of patches55 and 16-17 inspected; full applied parity and actual Fantasy locator frequencies pending. Total 107 findings. No runtime changes or benchmarks.

## Pinned Terra distributors and schematic traversal
- A108 High investigation: PaddedGridDistributor.matches recomputes cell hash, constructs Random and draws same two coordinates for every tested position in a cell. Bounded per-distributor/thread last-cell cache keyed by seed and cell coordinates or exact Java Random-compatible primitive computation; preserve rejection sampling, overflow and negative coordinates. Actual Fantasy usage and hit rate pending.
- A109 Medium: ProbabilityCollection stores one reference per unit of weight and reallocates/copies entire array on each add. Large weights increase retained memory and pack-load cost; map invokes mapper per weighted slot. Consider compact ordered cumulative runs with exact original index selection and adaptive small-table fast path. Preserve insertion order, RNG consumption, null handling and mapper invocation semantics (do not deduplicate arbitrary mapper calls). Actual weights pending.
- A110 Medium investigation: SpongeStructure retains nested BlockState[][][] and traverses every slot including nulls on each placement, creates rotated vector per XZ column. Sparse ordered non-null entries or compact dense palette representation chosen by occupancy; preserve x/z/y write order, explicit air, offsets, rotation and guarded writes. Verify loader and all applied patches before implementation. No measured sparsity.
Five pinned Terra files fully read: PaddedGridDistributor, PointSetDistributor, SamplerDistributor, ProbabilityCollection, SpongeStructure. PointSetDistributor temporary Point is minor and not separately counted. Patch54 checked for SpongeStructure hunk (none); full applied parity pending. Total 110 findings. No runtime changes or benchmarks.

## Pinned Terra schematic decoding and pack startup
- A111 High investigation: SpongeSchematicAddon.convert calls createBlockState for every non-void voxel, even identical palette entries. Patch54 retains this loop and adds position-specific BE state replacement. Resolve ordinary palette entries once per schematic, share only immutable state wrappers, keep BE payloads separate; verify adapter mutability and loader parity. Reduces startup allocations and retained duplicates, actual schematic volume pending. Related A56/A110 but distinct loader call site.
- A112 Medium: FolderLoader/ZIPLoader eagerly open all matching streams into LoaderImpl map, close only after consumer completes. Peak open descriptors/ZIP inflater resources scale with file count; sequential or bounded scoped opening with guaranteed cleanup, preserve consumer ordering and error semantics. ZIPLoader.get also scans all entries per named lookup; indexed lookup with duplicate-name semantics verified. Startup/resource path, not chunk hot path.
- A113 Medium investigation: ConfigPackImpl retains selfLoader and abstractConfigLoader, registers five meta preprocessors holding discovered Configuration map (MetaPreprocessor confirms strong reference). Parsed source configuration may remain alongside compiled runtime objects. Trace post-load consumers, reload/events/shortcuts before releasing source graph; measure retained heap. No proven leak or safe unconditional clear.
Seven pinned Terra files fully read: SpongeSchematicAddon, ConfigPackImpl, FolderLoader, ZIPLoader, LoaderImpl, MetaStringPreprocessor, MetaPreprocessor. Patch54 fully reviewed including test. Actual pack format, schematic counts and effective full patch parity pending. Total 113 findings. No runtime changes or benchmarks.

## Pinned Terra registries and caches
- A114 High investigation: CachingBiomeProvider allocates per-thread 3D caches with initial and maximum capacity 981504; verify actual use and aggregate heap.
- A115 High investigation: CacheSampler repeats that capacity per 3D sampler/thread and boxes results; verify configured use.
- A116 Medium investigation: CacheUtils single-thread executor has unbounded queue and no local shutdown API; trace lifecycle.
- A117 Medium: OpenRegistryImpl replacement retains old entries in objectIDs.
- A118 Medium: registry access increments atomic counter even for shared missing sentinel; only zero test observed.
- A119 Medium: getMatches builds stream and map for single-ID lookup.
- A120 Medium: LockedRegistryImpl.keys exposes mutable backing key set, allowing index divergence.
- A121 Low: RegistryKey.hashCode uses varargs for immutable fields; measure escape elimination.
Nine pinned Terra files reviewed in preceding pass.

## Pinned Terra cache keys, palette and diagnostics
- A122 High investigation: DoubleSeededVector2Key/3Key truncate double bits to low 32 bits; integer coordinates collide heavily for fixed seed. Use full-bit mixing, verify cache workload.
- A123 High correctness investigation: CachingBiomeProvider multiplies coordinates by resolution on miss without dividing incoming coordinates; verify delegate resolution and callers before changing.
- A124 Medium: PaletteImpl expands layer references by thickness, with temporary ArrayList and final array; compact runs for large thickness, preserve depth selection.
- A125 Medium: OpenRegistryImpl.getItemsFormatted and Registry.getByID ambiguity diagnostic use repeated string concatenation in reduce, quadratic copying on large registries.
- A126 Medium: ProfilerImpl retains every timing as boxed Long in unbounded lists while profiling enabled; bounded or streaming statistics with equivalent reporting contract.
- A127 Medium: ProfilerImpl.getTimings copies every timing list and replays every sample; aggregate incrementally if exact reporting permits.
- A128 Medium correctness investigation: profiler writers mutate HashMap/ArrayList without the monitor used by getTimings; concurrent snapshots/reset may race.
- A129 Medium: profiler reset clears maps but retains accessibleThreadMaps entries; next sample adds same map again, duplicating reporting and retained references across resets.
- A130 Medium correctness investigation: profiler stop only resets SAFE for calling thread; push/pop gated by running can leave stale stack/depth across stop/start. Test cross-thread lifecycle.
- A131 Medium investigation: EventManagerImpl iterates mutable HashMap while registerHandler mutates it without synchronization; verify registration freeze before concurrent dispatch.
Eleven additional pinned Terra files read (Registry, PaletteTemplate, PaletteImpl, four vector keys, BiomeColumn, FunctionalEventHandler, EventManagerImpl, ProfilerImpl). OpenRegistryImpl and CachingBiomeProvider revisited from preceding pass. No runtime source changes or measurements. Actual Fantasy usage and effective patch parity pending. Total 131 findings. Latest pre-documentation CI run 50813779516 success at 3f1d846; no local build access. Findings are static candidates, not measured acceptance.

## Pinned Terra diagnostics, collections and optional samplers
- A132 Medium: Timings.toString traverses samples separately for min/average/max/sum and repeats parent sum per child; one-pass statistics per report, preserve public raw samples and numeric semantics. Distinct from A127 snapshot copying.
- A133 Low correctness: EventContextImpl.compareTo subtracts int priorities, overflowing for extreme values; Integer.compare preserves ordering.
- A134 Low: every EventContextImpl.priority call sorts the entire handler list; batch startup ordering if registration/dispatch contract permits.
- A135 Medium correctness: Lazy.value sets got before supplier returns, without synchronization; concurrent caller or failed supplier can observe null permanently or transiently. Define publication and retry contract.
- A136 Medium investigation: ImageCache has no size/weight bound, default timeout zero; decoded image heap scales with distinct paths. Optional addon usage unverified.
- A137 Medium: ImageCache.loadImage passes loader stream to ImageIO.read(InputStream) without closing it; ImageIO does not close supplied InputStream. Verify loader ownership, use scoped close where caller owns stream. Distinct from A112 eager multi-file opening.
- A138 Medium investigation: GaborNoiseSampler recomputes identical cell impulse sequence and envelope exp for every point/impulse; reuse invariant envelope and bounded cell data with exact arithmetic/RNG parity. Optional sampler usage unverified.
- A139 Medium correctness: ProbabilityCollection.map fills only weighted array, leaving cont and size empty; mapped collection reports inconsistent membership and size. Preserve mapper invocation order and rebuild metadata.
- A140 Medium correctness: ProbabilityCollection.clear does not reset size; subsequent size remains stale. Singleton also needs separate mutation contract review.
- A141 Medium correctness: ProbabilityCollection.add increments per-item count by one rather than supplied weight; getProbability reports insertion count instead of weight. Verify consumers before changing; preserve selection array semantics.
Reviewed 16 new pinned Terra files: CacheSamplerTemplate, GaborNoiseSampler, GaussianNoiseSampler, CubicSplineNoiseSampler, PaletteLayerHolder, ImageCache, TypeKey, Timings, FunctionalEventHandlerImpl, EventContextImpl, CubicSpline, NoiseFunction, ImageLibraryPackConfigTemplate, WhiteNoiseSampler, BufferedImageWrapper, SuppliedImage, plus Lazy (17 total); ProbabilityCollection revisited. No runtime changes or benchmarks. Optional addon usage and effective patch parity pending. Total 141 findings.

## Pinned Terra distance transform and noise normalizers
- A142 High correctness: DistanceTransform.calculateDistance2D row pass uses height as x bound instead of width; rectangular images can crash or yield incomplete distances.
- A143 Medium: DistanceTransform always builds binary and edge masks even for Channel cost; Threshold also does not need edge mask.
- A144 Medium: DistanceTransform allocates full output matrix then replaces every column with newly allocated arrays.
- A145 Medium: calculateDistance1D allocates three scratch/output arrays per row and column; reuse bounded scratch buffers with ownership preserved.
- A146 Medium: DistanceTransform.normalize(None) still traverses entire matrix and rescans range; skip no-op normalization.
- A147 Medium: DistanceTransform repeatedly queries image dimensions in pixel loops; SuppliedImage may perform cache lookup each time. Capture stable dimensions per operation.
- A148 Medium correctness: PosterizationNormalizer steps=1 produces infinite step and NaN output; validate configuration before generation.
- A149 Medium correctness: NormalNormalizer accepts zero buckets then indexes empty lookup; validate positive size and bound allocation.
- A150 Medium correctness: LinearMapNormalizer divides by zero when source endpoints equal; reject invalid range at load.
- A151 Medium investigation: BrownianMotionSampler derivative path requests a fresh result array per octave and allocates accumulator; investigate caller-owned scratch API and exact derivative parity.
12 new pinned Terra files reviewed: ExpressionNormalizer, ImageSamplerTemplate, PosterizationNormalizer, NormalNormalizer, LinearMapNormalizer, BrownianMotionSampler, ProbabilityNormalizer, PingPongSampler, RidgedFractalSampler, FractalNoiseFunction, DistanceTransformNoiseSamplerTemplate, DistanceTransform. Optional image module usage unverified; static findings only. Total 151 findings. No source changes or new build requested.

## Pinned Terra locators and distributors
- A152 Medium investigation: PointSetDistributor creates Point per membership probe; packed primitive coordinate set could avoid allocation (measure escape analysis).
- A153 Medium: Point hash 31*x+z produces systematic collisions for diagonal coordinate sets; mix full coordinates.
- A154 Medium: RandomLocator and GaussianRandomLocator create Random per column; investigate reusable exact Java RNG state, preserving Gaussian reset and seed sequence. Distinct from A108 grid distributor.
- A155 Medium correctness: both random locators seed with 31*x+z, so (x+1,z-31) has identical random sequence for fixed world seed/salt; assess content compatibility before changing.
- A156 Medium correctness: AdjacentPatternLocator uses raw search range instead of intersecting clamped column bounds, unlike PatternLocator; can evaluate outside allowed vertical range.
- A157 Medium: composed Pattern default world overload constructs a column per neighbor probe; direct world-coordinate composition may avoid allocation while preserving short circuit.
- A158 Medium investigation: MatchPattern repeatedly scans overlapping vertical windows for consecutive candidate heights; sliding-window optimization only for stable pure predicates and read semantics.
- A159 Medium: SlantLocator retrieves invariant world, generator, provider and coordinates inside per-height predicate; hoist stable values per column.
- A160 Medium correctness: generation util Column.forEach ignores its clamped min/max and iterates entire world height; verify callers before fixing.
- A161 Medium correctness: api util Column.forRanges accepts zero/negative resolution (nontermination or invalid reads), and reads first element even for empty range; validate inputs.
21 pinned Terra files reviewed (13 locator/distributor/structure implementations plus 8 API/pattern files). Static findings; effective patch parity, actual Fantasy usage and benchmarks pending. Total 161 findings. No runtime source changes.

## Loot and ranges
- A162 LootTableImpl allocates items before slot validation.
- A163 Loot merging ignores metadata differences.
- A164 Loot merging lacks stack limit check.
- A165 Ten attempts per stack can discard loot despite free slots.
- A166 EnchantFunction shuffle ignores supplied RNG.
- A167 Zero enchant level can call nextInt(0).
- A168 Disabled enchantments use linear membership lookup.
- A169 Loot amount and roll ranges lack validation.
- A170 ConstantRange.intersects uses exceptions for disjoint ranges.
- A171 ConstantRange iterator boxes its counter.
Nine pinned Terra files reviewed; static candidates, effective usage pending. Total 171.

## Biome pipeline and extrusion
- A172 PipelineImpl recomputes invariant grid origin during sizing.
- A173 Grid sizing lacks integer overflow validation.
- A174 Pipeline resolution lacks positive validation.
- A175 ReplaceListStage and BorderListStage duplicate map lookups.
- A176 BorderListStage possible biome set includes SELF.
- A177 Stage biome enumeration creates intermediate lists (cold path).
- A178 SetExtrusion captures lambda per query; measure allocation.
- A179 Patched ReplaceExtrusion checks tag before height.
- A180 BiomeExtrusionProvider retains mutable rule list.
- A181 BiomeExtrusionProvider exposes mutable biome set.
Static candidates; runtime relevance pending. Total 181.

## Biome tags and image providers
- A182 Duplicate tags retained in flattener.
- A183 Per-biome boolean arrays sized by duplicate-inclusive tag count.
- A184 Linear tag index lookup.
- A185 Missing tag indexes array at -1.
- A186 Query index cached without pack identity.
- A187 Duplicate context lookup on first query.
- A188 Unsynchronized lazy tag index (assess shared use).
- A189 Image provider zero resolution division.
- A190 Negative coordinate truncation (verify intended semantics).
- A191 Legacy image provider scans palette per query.
Image provider applicability unverified. Total 191.

## Context and utilities
- A192 Context.create unsynchronized static map.
- A193 Context.put writes after atomic array update; concurrent resize can lose writes.
- A194 Context.get late key can exceed array bounds.
- A195 Context eagerly allocates map, atomic reference and array.
- A196 Context exact-size growth copies arrays on successive key registrations.
- A197 Vector3Int identity equality; verify value-key consumers.
- A198 Vector2Int systematic coordinate hash collisions (distinct from Point).
- A199 hashToLong temporary char array.
- A200 fileName fails for directory path without extension.
- A201 ReflectionUtil recursive stream/array allocation (cold path).
Static candidates; verify concurrency contracts and actual usage. Total 201.

## Engineering disposition — 2026-12-21

The original A01–A201 findings above are hypotheses, including follow-up lines with reused IDs. The table uses zero-padded IDs for the same findings. A group links related rows with a shared component, target risk and verification plan. Priority reflects potential impact on a two-CPU, 4096 MiB server. PENDING means applicability and impact have yet to be verified against the patched path. A status applies to the stated finding only, never to full server acceptance.

**Smoke8 evidence correction** (supersedes the interpretation in 42550ea). At 10:12:30 the saved server log records both apply ready and target prepared for (0,0). An earlier partial count cannot explain the remaining wait. Its lighting neighbourhood lacked (0,-1) among the targets entering apply before stop. Distinguish the 21 prepared targets, the 11 apply failures after shutdown began, and the unfinished callbacks. The runner interrupted close after its own 30 s grace. A thread sample inside the 60 s runtime wait does not establish that this deadline elapsed. The exact Fantasy 0.9.56 reach certificate limits write-source selection to 64 blocks. Reads, unrecognized packs and the general 256 fallback are unchanged.

|Group|Component|Impact|Checks|
|---|---|---|---|
|A|Core generation / adapter barriers|completion, worker starvation, retained references|owner ceilings, promotion races, shutdown, 5 durable targets|
|J|WAL / indexes|disk, heap and recovery|byte equality, fsync, admission, crash and restart|
|T|adapter transactions|placement cost and world integrity|canonical writes, rollback, intent order, projection digest|
|D|adapter delegates|conversion cost and fidelity|state registry round trip, layers, metadata and malformed input|
|S|adapter sampling / climate|level tick latency|bounded loaded-only sampling, climate parity|
|L|Core lighting / palette|heap and light propagation|lighting edges, storage byte parity, reload|
|W|Core storage / level|save and unload stalls|dirty ordering, unload fairness, reload and network payload|
|N|Terra noise / pipeline|terrain CPU and allocation|fixed-seed output and allocation comparison|
|F|Terra features / script|feature cost and determinism|script result, range and adjacency oracles, parallel replay|
|P|Terra pack / collections|loading, retained heap and selection|pack load, resources, weighted iteration and boundaries|
|K|Terra cache|cache correctness and capacity|resolution, thread confinement, key equality, eviction|
|R|Terra properties / registry|aliasing and data races|parallel mutation, missing keys, snapshot, failure retry|
|E|Terra profiler / events|races, unbounded samples|concurrent reset, dispatch and order|
|I|Terra image / normalizers|invalid config and edge coordinates|usage, non-square image, invalid domains|
|O|Terra loot|reward integrity and seed parity|inventory boundaries, metadata and seeded draws|
|B|Terra biome pipeline|invalid sizing or palette results|invalid grid inputs, immutable snapshots, seed parity|
|G|Terra tags|cross-pack leakage and lookup cost|missing, duplicate, reordered and concurrent tags|
|U|Terra utility|key behavior and cold paths|usage, negative coordinates, equality and file names|

|ID|Priority|Group|Status|Evidence / disposition|
|---|---|---|---|---|
|A001|P0|A|FIXED|983948e. 53e + TerraGenerator. Target registration now belongs only to apply. Smoke9 exercised 21 lighting projections with exactly the necessary 165 sources. Earlier duplicate registration alone was not the cause.|
|A002|P1|A|PENDING| |
|A003|P1|A|PENDING| |
|A004|P1|A|PENDING| |
|A005|P0|A|FIXED|983948e. 53e + PnxCrossChunkFinalizer. Only lit chunks stage actors and schedule a sync save after COMPLETE. Stage18/25/27 and Smoke9 WAL + DB matched 5/5. Tick latency remains a separate measurement.|
|A006|P4|S|PENDING| |
|A007|P1|J|PENDING| |
|A008|P1|J|PENDING| |
|A009|P1|J|PENDING| |
|A010|P2|J|PENDING| |
|A011|P1|J|PENDING| |
|A012|P2|J|PENDING| |
|A013|P1|J|PENDING| |
|A014|P2|J|PENDING| |
|A015|P2|J|PENDING| |
|A016|P1|T|PENDING| |
|A017|P1|T|PENDING| |
|A018|P1|T|PENDING| |
|A019|P1|T|PENDING| |
|A020|P1|T|IN_PROGRESS|Smoke8 vs Smoke9 differed at 65 of 165 shared anchor fingerprints, often on boundary reads. Isolate neighbour terrain and staged water layers before declaring deterministic parity.|
|A021|P2|T|PENDING| |
|A022|P0|T|IN_PROGRESS|Smoke8 vs Smoke9 differed at 65 of 165 shared anchor fingerprints, often on boundary reads. Isolate neighbour terrain and staged water layers before declaring deterministic parity.|
|A023|P2|T|PENDING| |
|A024|P2|T|PENDING| |
|A025|P3|T|PENDING| |
|A026|P2|T|PENDING| |
|A027|P2|S|PENDING| |
|A028|P3|S|PENDING| |
|A029|P3|S|PENDING| |
|A030|P1|J|PENDING| |
|A031|P1|J|PENDING| |
|A032|P1|J|PENDING| |
|A033|P1|J|PENDING| |
|A034|P1|J|PENDING| |
|A035|P0|J|PENDING| |
|A036|P1|J|PENDING| |
|A037|P1|J|PENDING| |
|A038|P1|J|PENDING| |
|A039|P1|J|PENDING| |
|A040|P1|J|PENDING| |
|A041|P1|J|PENDING| |
|A042|P1|J|PENDING| |
|A043|P1|J|CONFIRMED|restart71 worker stack reaches forceDirectory while rebuilding derived shards from 72103 frames. Need byte-identical bounded rebuild and validated interrupted recovery.|
|A044|P0|J|PENDING| |
|A045|P2|T|PENDING| |
|A046|P2|T|PENDING| |
|A047|P3|T|PENDING| |
|A048|P0|A|FIXED|af20cf3. PnxLevelExecutor now hands off at four FIFO commands or 2 ms between commands. PnxLevelExecutorLifecycleTest passed rejection, thrown command, re-arm and close. Live tick latency still requires measurement.|
|A049|P1|A|FIXED|983948e. ChunkFinalizationCoordinator releases records before the owner queue, retaining only resolved intents and digest. Stage18 stale/replaced handle rejection and Stage25/27 physics, rollback and replay passed.|
|A050|P2|T|PENDING| |
|A051|P2|T|PENDING| |
|A052|P1|D|PENDING| |
|A053|P1|D|PENDING| |
|A054|P1|D|PENDING| |
|A055|P2|D|PENDING| |
|A056|P2|D|PENDING| |
|A057|P3|D|PENDING| |
|A058|P2|D|PENDING| |
|A059|P3|D|PENDING| |
|A060|P1|T|PENDING| |
|A061|P0|A|FIXED|af20cf3. PnxGenerationJournalRuntime checks its deadline between writes and bounded closing batches. Expired-batch and blocked-save/reopen lifecycle tests passed. In-flight atomic I/O can still outlast the budget. Smoke8 attribution unproven.|
|A062|P3|A|FIXED|af20cf3. PnxGenerationJournalRuntime selects one eligible handle without rebuilding a filtered list. Runtime lifecycle passed concurrent save, incomplete deferral and durable replay.|
|A063|P3|D|PENDING| |
|A064|P4|D|PENDING| |
|A065|P1|A|FIXED|983948e. 53e driveDemand reevaluates on ownership expansion. Atomic upgrade/removal and worker scheduling tested by BoundedGenerationDemandTest and Smoke9.|
|A066|P0|A|IN_PROGRESS|53e counts suspended tasks separately. One-worker test dispatched a source with a suspended light dependency. Smoke9 stayed within 21 projected targets. Multiple player views and sustained admission remain to test.|
|A067|P3|A|PENDING| |
|A068|P1|A|PENDING| |
|A069|P0|A|FIXED|983948e. 53e opt-in checks direct, view and maximum driven ceiling at enqueue, selection and launch. BoundedGenerationDemandTest verified passive neighbours, overlapping requests and balanced release, Smoke9 had no extraneous sources.|
|A070|P1|A|FIXED|983948e. 53e reuses physical neighbours after retaining generation ownership. BoundedGenerationDemandTest counted nine acquisitions for the separate 3x3 population source and none for the loaded lighting ring.|
|A071|P0|A|FIXED|983948e. 53e honours NONE only at opt-in projection and resume. Normal retains parity and Terra still requires generated terrain and the lighting ring. One-worker and Smoke9 tests passed.|
|A072|P1|L|PENDING| |
|A073|P1|L|PENDING| |
|A074|P1|L|PENDING| |
|A075|P2|L|PENDING| |
|A076|P2|L|PENDING| |
|A077|P2|L|PENDING| |
|A078|P2|L|PENDING| |
|A079|P1|W|CONFIRMED|LevelDBProvider clears dirty flags before parallel serialization without failure restoration. Chunk.batchProcess also catches serializer exceptions. Test failed batch publication before acknowledgement.|
|A080|P0|W|PENDING| |
|A081|P2|W|PENDING| |
|A082|P1|W|PENDING| |
|A083|P1|W|PENDING| |
|A084|P1|W|PENDING| |
|A085|P2|W|PENDING| |
|A086|P2|W|PENDING| |
|A087|P1|W|PENDING| |
|A088|P1|A|PENDING| |
|A089|P2|A|PENDING| |
|A090|P2|N|PENDING| |
|A091|P2|N|PENDING| |
|A092|P2|N|PENDING| |
|A093|P2|N|PENDING| |
|A094|P2|N|PENDING| |
|A095|P2|N|PENDING| |
|A096|P2|N|PENDING| |
|A097|P2|N|PENDING| |
|A098|P2|N|PENDING| |
|A099|P2|F|PENDING| |
|A100|P2|F|PENDING| |
|A101|P1|F|PENDING| |
|A102|P2|F|PENDING| |
|A103|P2|F|PENDING| |
|A104|P1|F|PENDING| |
|A105|P2|F|PENDING| |
|A106|P2|F|PENDING| |
|A107|P2|F|PENDING| |
|A108|P2|F|PENDING| |
|A109|P2|P|PENDING| |
|A110|P2|P|PENDING| |
|A111|P2|P|PENDING| |
|A112|P1|P|PENDING| |
|A113|P1|P|PENDING| |
|A114|P1|K|PENDING| |
|A115|P1|K|PENDING| |
|A116|P1|K|PENDING| |
|A117|P0|R|FIXED|f2ad203. Terra 62 OpenRegistryImpl indexes keys once and resolves their current values. TerraRegistryTest verified one retained key after 1000 equal-key replacements, fresh access state, clear and checked rejection.|
|A118|P3|R|FIXED|f2ad203. Terra 62 OpenRegistryImpl drops the global miss sentinel and per-read counter. Only first access matters to getDeadEntries. TerraRegistryTest verified misses, replacements and first use through wrappers.|
|A119|P3|R|FIXED|f2ad203. Terra 62 uses direct empty and single-key lookup through Open, Checked and Locked registries. TerraRegistryTest verified qualified names, namespace collisions and custom reducers. No server speedup inferred.|
|A120|P0|R|FIXED|f2ad203. Terra 62 protects live key views in LockedRegistryImpl and OpenRegistryImpl. TerraRegistryTest reproduced mutation through the old wrapper, then verified rejection without index divergence in the patched jar.|
|A121|P3|R|NOT_REPRODUCIBLE|f2ad203. JDK 21 warmed -Xbatch, 4096 keys, 3 x 2000000 RegistryKey.hashCode calls. ThreadMXBean measured zero allocated bytes in both original and arithmetic versions, equal checksums. Retained original. TerraRegistryTest checks hash parity.|
|A122|P1|K|PENDING| |
|A123|P0|K|PENDING| |
|A124|P2|P|PENDING| |
|A125|P4|R|FIXED|f2ad203. Terra 62 Registry and OpenRegistryImpl use joining with unchanged separators, sort policy and empty-list branch. TerraRegistryTest verified both candidates and exactly three diagnostic lines for ambiguity.|
|A126|P1|E|PENDING| |
|A127|P1|E|PENDING| |
|A128|P0|E|PENDING| |
|A129|P1|E|PENDING| |
|A130|P0|E|PENDING| |
|A131|P0|E|PENDING| |
|A132|P4|E|PENDING| |
|A133|P3|E|PENDING| |
|A134|P4|E|PENDING| |
|A135|P0|R|FIXED|1c5d78e. Terra 61 Lazy publishes after success, drops its captured supplier and handles null. TerraContextTagTest raced six readers and recovered from a throwing factory.|
|A136|P1|I|PENDING| |
|A137|P1|I|PENDING| |
|A138|P3|N|PENDING| |
|A139|P2|P|PENDING| |
|A140|P2|P|PENDING| |
|A141|P2|P|PENDING| |
|A142|P2|I|PENDING| |
|A143|P3|I|PENDING| |
|A144|P3|I|PENDING| |
|A145|P3|I|PENDING| |
|A146|P3|I|PENDING| |
|A147|P3|I|PENDING| |
|A148|P2|I|PENDING| |
|A149|P2|I|PENDING| |
|A150|P2|I|PENDING| |
|A151|P2|N|PENDING| |
|A152|P3|F|PENDING| |
|A153|P3|F|PENDING| |
|A154|P2|F|PENDING| |
|A155|P2|F|PENDING| |
|A156|P2|F|PENDING| |
|A157|P2|F|PENDING| |
|A158|P2|F|PENDING| |
|A159|P2|F|PENDING| |
|A160|P2|F|PENDING| |
|A161|P0|F|PENDING| |
|A162|P2|O|PENDING| |
|A163|P2|O|PENDING| |
|A164|P2|O|PENDING| |
|A165|P2|O|PENDING| |
|A166|P0|O|PENDING| |
|A167|P2|O|PENDING| |
|A168|P3|O|PENDING| |
|A169|P2|O|PENDING| |
|A170|P3|P|PENDING| |
|A171|P3|P|PENDING| |
|A172|P3|B|PENDING| |
|A173|P0|B|PENDING| |
|A174|P0|B|PENDING| |
|A175|P2|B|PENDING| |
|A176|P2|B|PENDING| |
|A177|P4|B|PENDING| |
|A178|P2|B|PENDING| |
|A179|P2|B|PENDING| |
|A180|P1|B|PENDING| |
|A181|P1|B|PENDING| |
|A182|P2|G|FIXED|1c5d78e. Terra 61 BiomeTagFlattener snapshots the first unique occurrence in a pack-local map. TerraContextTagTest reduced six input entries to three stable boolean slots and changed the source list.|
|A183|P2|G|FIXED|1c5d78e. Terra 61 BiomeTagFlattener snapshots the first unique occurrence in a pack-local map. TerraContextTagTest reduced six input entries to three stable boolean slots and changed the source list.|
|A184|P2|G|FIXED|1c5d78e. Terra 61 BiomeTagFlattener snapshots the first unique occurrence in a pack-local map. TerraContextTagTest reduced six input entries to three stable boolean slots and changed the source list.|
|A185|P0|G|FIXED|1c5d78e. Terra 61 SingleTagQuery reads one holder, handles unknown tags and has no shared index. TerraContextTagTest passed 100000 mixed queries across differently ordered packs, a missing tag and a pre-index biome.|
|A186|P0|G|FIXED|1c5d78e. Terra 61 SingleTagQuery reads one holder, handles unknown tags and has no shared index. TerraContextTagTest passed 100000 mixed queries across differently ordered packs, a missing tag and a pre-index biome.|
|A187|P2|G|FIXED|1c5d78e. Terra 61 SingleTagQuery reads one holder, handles unknown tags and has no shared index. TerraContextTagTest passed 100000 mixed queries across differently ordered packs, a missing tag and a pre-index biome.|
|A188|P0|G|FIXED|1c5d78e. Terra 61 SingleTagQuery reads one holder, handles unknown tags and has no shared index. TerraContextTagTest passed 100000 mixed queries across differently ordered packs, a missing tag and a pre-index biome.|
|A189|P2|I|PENDING| |
|A190|P2|I|PENDING| |
|A191|P4|I|PENDING| |
|A192|P0|R|FIXED|1c5d78e. Terra 61 Context uses concurrent key creation, serialized resize and published slot writes. TerraContextTagTest passed late keys and six writers across 2000 contexts. Keyed and class-based properties remain independent.|
|A193|P0|R|FIXED|1c5d78e. Terra 61 Context uses concurrent key creation, serialized resize and published slot writes. TerraContextTagTest passed late keys and six writers across 2000 contexts. Keyed and class-based properties remain independent.|
|A194|P0|R|FIXED|1c5d78e. Terra 61 Context uses concurrent key creation, serialized resize and published slot writes. TerraContextTagTest passed late keys and six writers across 2000 contexts. Keyed and class-based properties remain independent.|
|A195|P3|R|FIXED|1c5d78e. Terra 61 Context starts with shared empties, grows on the requested key with geometric spare capacity, and has no wrapper per array. TerraContextTagTest verified absent keys, independent registrations and growth. No JVM allocation claim.|
|A196|P3|R|FIXED|1c5d78e. Terra 61 Context starts with shared empties, grows on the requested key with geometric spare capacity, and has no wrapper per array. TerraContextTagTest verified absent keys, independent registrations and growth. No JVM allocation claim.|
|A197|P3|U|PENDING| |
|A198|P3|U|PENDING| |
|A199|P3|U|PENDING| |
|A200|P4|U|PENDING| |
|A201|P4|U|PENDING| |
