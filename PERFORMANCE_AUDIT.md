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
