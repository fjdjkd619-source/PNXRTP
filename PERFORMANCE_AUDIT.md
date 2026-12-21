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
