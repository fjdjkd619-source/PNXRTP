# Stage 1.2 — WAL Capacity, In-Memory Bounds and Storage Policy Audit

**Status:** IN PROGRESS — source-level audit and preliminary policy recorded; measurement and targeted verification remain.
**Audit date:** 2026-12-03 UTC
**Repository:** fjdjkd619-source/PNXRTP
**Working branch:** pnx-terra-standalone-integration
**Audited HEAD:** 77f30b001bda7022b3d95619e050f78795979f67
**Protected refs rechecked:** pnx-core-standalone @ 94366754702c88cdeea4a2f6316a6785c1099251; R16 @ b2a0b05aba07e1a467d41e6ab6782edcef14bbc0. Neither was modified.

## 1. Scope and evidence

This pass audits the WAL implementation actually present in the active branch. The following source files were read at the audited HEAD:

- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java
- JournalShardedIndex.java
- JournalEventSpool.java
- JournalEventExternalCompactor.java
- JournalCheckpoint.java
- JournalCompactionMarker.java
- runtime/PnxGenerationJournalRuntime.java
- lifecycle/RuntimeCloseSequence.java

Relevant source blob SHAs:
- PlacementJournal: 4f515a66a63ef7eb93ed038491ed271472614b2d
- JournalShardedIndex: b3c08541e19036070a79efebf0d217b4097a164a
- JournalEventSpool: b6ac039f084c1854dd48a3b23d188b1e9142f780
- JournalEventExternalCompactor: 28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956
- JournalCheckpoint: 23bd52ad6ce3bc28630ec0bb50fbf16359a0c101

Existing journal tests and prior WAL review/retention notes were also inspected. This is a static source audit. No heap profile, disk-pressure experiment, stress test, restart benchmark or live PNX runtime test has been performed in this mini-stage.

## 2. Main finding — no single unbounded authoritative heap map

The current implementation is materially different from a design that keeps every placement and identity in a permanent Java HashMap:

1. The authoritative event log is the append-only WAL plus a validated checkpoint.
2. Placement/anchor/applied-chunk lookup projections are stored in a disk-backed JournalShardedIndex.
3. The index is derived and is deleted/rebuilt from WAL/checkpoint history on journal open.
4. Retained event history is stored in a disk-backed JournalEventSpool.
5. The external compactor uses bounded sorted runs and a bounded merge fan-in.
6. Committed identity records are not silently evicted to make room; capacity exhaustion is intended to fail closed.

Therefore the concern should be stated precisely: the checked-in source has explicit per-journal bounds for retained authoritative state and bounded shard materialization, but it does not yet demonstrate a globally bounded resource policy or practical endless-world capacity. There is no basis to claim unlimited growth has been solved.

## 3. Current limits found in source

### 3.1 PlacementJournal retained-state limits

| Resource | Current hard limit |
|---|---:|
| Retained placements | 25,000 |
| Aggregate encoded placement payload | 64 MiB |
| Started anchor identities | 100,000 |
| Completed anchor identities | 100,000 |
| Applied chunk identities | 100,000 |
| Entity UUID ownership records | 100,000 |
| Placement-to-target index links | 250,000 |
| Retained event history | 450,000 |
| Aggregate retained identity/world-key bytes | 32 MiB |
| UTF-8 world-key length | 256 bytes |
| Individual WAL frame payload | 64 MiB |

The limits are checked during normal append and replay/recovery. The code does not use TTL/LRU eviction for committed identities. A new append that cannot fit a retained-state ceiling is rejected with IOException; the error explicitly describes generation as paused fail-closed.

The 450,000 event ceiling is an outer guard, not a promise that 450,000 arbitrary unique events can be retained. The independent placement/anchor/applied identity ceilings impose lower combined bounds depending on event mix.

### 3.2 Disk-backed shard index

| Resource | Current hard limit |
|---|---:|
| Hash shards per index family | 4,096 |
| Entries per shard | 4,096 |
| Encoded bytes per shard | 80 MiB |
| Encoded value per entry | 64 MiB |
| Key bytes | 4,096 |
| Aggregate index-directory disk quota | 64 GiB |

Only one shard is materialized by an individual index operation. However, each get/put reads the complete shard into a TreeMap; writes serialize the complete replacement shard to a byte array and publish it through a temporary file, fsync, atomic move and directory fsync. The 80 MiB shard cap is a file-size bound, not an 80 MiB Java-heap peak bound: reading/decoding or serializing can temporarily retain the file byte array, entry objects/values and a second serialized copy. The exact peak must be measured.

The 64 GiB quota is local to one JournalShardedIndex root. It is not a process-wide or disk-volume-wide reservation and does not include WAL, checkpoint, spool, compactor runs, other worlds/dimensions, backups or unrelated server files.

### 3.3 Event spool, compactor and checkpoint

| Component | Current limit / behavior |
|---|---|
| Event spool | 5,000,000 events; 16 GiB per spool; 64 MiB per event |
| External compactor | 5,000,000 input events; 16,384 records or 64 MiB per in-memory run; merge fan-in 2 |
| Checkpoint | 5,000,000 events; 256 MiB encoded payload |
| Checkpoint fields | Per-field caps for writes, block entities, physics, entity spawns, strings, block state and intent payloads |
| Publication | Temporary payload/file, SHA-256 integrity and atomic move; unsupported atomic move fails rather than silently degrading |

The spool is scratch data and is deleted on close; it is not the authoritative recovery source. The compactor creates identity-sorted runs, a deduplicated spool, sequence-sorted runs and a final compacted spool. Intermediate files are cleaned up on normal completion/failure paths. The current code has per-file/per-run limits but no explicit aggregate scratch-directory byte quota or free-space reservation spanning all intermediate runs, temporary checkpoint files and concurrent worlds.

### 3.4 Recovery and compaction lifecycle

- Opening a journal clears scratch residue and deletes the derived index directory before rebuilding it from checkpoint and WAL.
- Checkpoint replay uses a two-pass streaming validator/replayer (readEach) rather than requiring the full checkpoint event list in heap.
- WAL recovery skips the checkpoint-covered prefix, replays newer events and only truncates a provably incomplete final frame. Complete corruption fails closed.
- Compaction builds a deduplicated event spool using external sorting, publishes the checkpoint, publishes a compaction marker, truncates/forces the WAL and removes the marker. An interrupted marker sequence is handled on reopen.
- The append path invokes compaction when retained event history reaches its event ceiling; if compaction cannot create a valid checkpoint or retained unique state still cannot fit, append is rejected.
- WAL append forces the frame before the event is exposed as successfully appended.

These are valuable safety properties. They do not prove acceptable recovery time, disk headroom or capacity under a large multi-world workload.

## 4. In-memory growth and amplification risks

### Finding A — transient collection APIs can materialize complete retained history

Production checkpoint writing and recovery have streaming paths, but public/compatibility paths still materialize lists:
- checkpointSnapshot() copies the entire spool into an ArrayList and then List.copyOf.
- events() similarly builds and copies a complete event list.
- JournalCheckpoint.read() allocates an ArrayList sized to checkpoint event count; readEach() avoids this.
- incompleteAnchors() materializes all matching incomplete anchors in a TreeSet.
- placementsFor() materializes target IDs and matching placement records.

These are finite under current per-journal ceilings, but can still create substantial transient heap peaks and should not be used on hot paths without caller-side bounds. A per-journal bound also multiplies when multiple world/dimension runtimes are open.

### Finding B — shard rewrite and recovery write amplification

Every shard put reads and rewrites the complete shard and forces the replacement file and parent directory. Journal construction clears the derived index and replays authoritative history to repopulate it. Startup rebuild can therefore cause repeated whole-shard rewrites and durability operations for each recovered index mutation. Worst-case latency and write amplification are not measured.

### Finding C — shard byte cap does not equal a safe heap cap

The implementation can simultaneously hold the full shard bytes, decoded map entries and the serialized replacement payload. The 80 MiB file limit therefore cannot be translated directly into an 80 MiB memory guarantee. No measured peak-heap result exists.

### Finding D — no global multi-world/process budget

PnxGenerationJournalRuntime.open() derives a separate journal path from world name, seed and dimension. Each journal instance owns its own index, history spool, WAL and scratch directory. Per-instance limits therefore multiply with open worlds/dimensions. No shared admission controller or global accounting exists for total live shard materialization, aggregate retained state, aggregate WAL/checkpoint bytes, aggregate compaction scratch, disk reserve or concurrent rebuild/compaction work.

The per-journal ReentrantLock serializes operations within one journal/index, but does not impose a process-wide limit across independent journal instances.

### Finding E — compaction scratch peak is not explicitly budgeted

The external compactor is bounded in RAM by run sizes/fan-in, but creates several generations of run files plus deduplicated/final spools. Checkpoint publication also uses temporary files. Per-file quotas do not prove that the filesystem has enough free space for the simultaneous peak. A disk-full or quota failure should leave authoritative WAL/checkpoint recoverable, but may stop generation and leave cleanup work. The exact peak scratch multiplier must be calculated from measured fixtures and failure injection.

### Finding F — capacity is intentionally finite

No safe eviction/retention protocol exists for forgetting committed placements, anchor completions, applied digests or UUID ownership. Deleting such identities without durable proof that they can never be replayed could permit duplicate application. As currently implemented, the journal has finite retained-state ceilings and fail-closed behavior. This is a deliberate safety ceiling, not a scalable endless-world retention solution.

## 5. Preliminary safe storage policy recommendation

This is the recommended design direction for Stage 1.2/1.3; it is not yet implemented or certified.

1. Keep WAL/checkpoint authoritative. Never evict committed identity records using LRU/TTL or merely because a chunk is far away. The derived shard index remains disposable and rebuildable.
2. Use explicit per-world and process-wide budgets. Keep existing per-journal count/byte ceilings as defensive inner limits, and add a global budget manager for total open-journal count, active shard materialization, aggregate retained bytes, aggregate scratch bytes and concurrent recovery/compaction.
3. Reserve disk before mutation. Validate the next frame and spool/index effects before appending the authoritative WAL frame. Require a configurable free-space reserve for WAL growth, checkpoint publication, compaction runs and rollback/recovery. Do not rely only on a post-write failure that poisons the journal after the WAL frame is already durable.
4. Bound temporary heap explicitly. Replace whole-shard byte-array serialization/readback with streaming or bounded page/segment operations, or lower shard byte limits based on measured peak heap. Provide streaming iteration APIs for events and large query results; keep list-returning compatibility APIs behind strict documented caps.
5. Make index rebuild batch-oriented. Rebuild derived indexes by accumulating bounded per-shard batches and publishing each shard once (or in bounded batches), rather than rewriting/fsyncing the same shard for every replayed index mutation. Preserve WAL/checkpoint as source of truth.
6. Serialize expensive maintenance globally. Permit at most a configured number of compactions/rebuilds process-wide; avoid simultaneous scratch amplification across world journals.
7. Fail closed before durable partial progress. If capacity or disk reserve is unavailable, reject the operation before writing its WAL frame. If I/O fails after the frame is durable, poison the runtime, retain authoritative data and require deterministic reopen/replay; never acknowledge a partially indexed event.
8. Do not promise an infinite world. State a tested operational envelope (world/dimension count, retained placement/anchor/event limits, disk budget, recovery time and heap peak). Expand it only after benchmark and fault-injection evidence. Any future identity retirement must be a separate transactional protocol with proof that no old operation can be replayed.

No arbitrary production numbers for process-wide budgets are declared here: those values require target-host disk/heap measurements and a workload envelope. Existing per-journal limits are recorded as current facts, not endorsed as final production sizing.

## 6. Required follow-up evidence before mini-stage 1.2 can be closed

- [ ] Trace every write/recovery path against every retained count/byte ceiling, including pre-WAL versus post-WAL mutation ordering.
- [ ] Prove the maximum encoded retained checkpoint size from all current field/count limits, and verify that it cannot exceed 256 MiB for valid source state.
- [ ] Measure shard read/write peak heap at maximum shard size and test the aggregate effect of multiple open journals.
- [ ] Measure clean-open and restart-rebuild time, shard rewrite count/bytes and fsync count at representative and upper-bound fixtures.
- [ ] Measure compaction temporary disk peak, including simultaneous identity runs, dedup spool, sequence runs, output spool and checkpoint temporary files.
- [ ] Review all list-materializing APIs and establish caller constraints or streaming replacements.
- [ ] Add/identify focused tests for disk-full/preflight behavior, global budget admission, compaction scratch exhaustion, restart after interrupted compaction and large bounded shard operations.
- [ ] Record measured capacity envelope and exact test/CI evidence. Static reasoning alone is not certification.

## 7. Mini-stage 1.2 interim result

**Status remains IN PROGRESS.** The source-level audit disproves the narrow claim that all authoritative WAL indices are unbounded Java heap maps: the current implementation uses disk-backed derived shards and finite per-journal limits. It also exposes material gaps in global resource budgeting, transient heap bounds, shard rebuild amplification and compaction scratch accounting. The recommended policy is recorded above. No source code was changed, no build was started for this audit, and no server was launched.

Mini-stage 1.3 (source stabilization) and later mini-stages have not been started by this report.


## 8. Additional audit — mutation ordering, shard quota and existing test coverage

This follow-up traced the append paths and inspected the existing tests in the active branch.

### Finding G — shard quotas are enforced after the authoritative WAL append

PlacementJournal performs count/byte preflight for several logical limits before appendFrame(). However, the physical shard limits (per-shard entry count, per-shard encoded bytes and aggregate index-root bytes) are enforced inside JournalShardedIndex.publishShard(), which is reached only after appendFrame() has forced the WAL frame. The same ordering applies to the derived-index writes for placements, anchors and applied-chunk acknowledgements.

If a shard quota or total index quota is reached:
1. the WAL event may already be durable;
2. publishing the derived projection throws;
3. PlacementJournal poisons the in-process journal;
4. reopen clears the derived index and tries to rebuild it from the authoritative WAL/checkpoint;
5. if the same deterministic shard quota is still exceeded during rebuild, construction fails closed again.

The WAL remains authoritative and is not discarded, so this is not silent data loss. It is nevertheless an availability/recovery blocker: a capacity failure can become a journal that cannot reopen without changing the quota/layout or performing a safe migration. Existing logical count checks do not preflight these physical shard quotas.

### Finding H — the 80 MiB shard output limit is checked after serialization allocation

JournalShardedIndex.publishShard() first serializes every key/value into ByteArrayOutputStream, calls toByteArray(), and only then calculates and checks MAX_SHARD_BYTES. The entry-count and individual-value checks happen before/inside the loop, but the aggregate byte ceiling is not enforced incrementally. Therefore a shard with many individually valid values can allocate a payload much larger than 80 MiB before it is rejected. This defeats the intended heap bound on the write path and can cause excessive allocation or OutOfMemoryError before the IOException quota path.

Required correction: maintain a running encoded-byte counter and reject before each write that would exceed MAX_SHARD_BYTES minus header/trailer; preferably stream into a bounded temporary file rather than building a second full shard byte array. This belongs to source stabilization in mini-stage 1.3, after mini-stage 1.2 policy is closed.

### Existing test coverage reviewed

- JournalShardedIndexTest covers 6,000-entry round-trip/update, reopen, temporary-file cleanup and CRC corruption. It does not exercise maximum shard bytes, shard entry quota, total index quota, oversized aggregate serialization or measured heap peaks.
- PlacementJournalRetentionLimitTest checks UTF-8 world-key and aggregate identity-byte rejection before WAL append. It does not test physical shard quotas.
- PlacementJournalCompactionTest covers external merge fan-in/cleanup, checkpoint/WAL recovery, a derived-index publish failure followed by successful rebuild, compaction event-cap recovery and interrupted marker recovery. The injected publish failure is recoverable because the cause is removed before reopen; it does not simulate a persistent capacity condition that repeats during rebuild.
- PlacementJournalPoisonedFailClosedTest checks that a poisoned journal rejects subsequent operations.
- PlacementJournalEncodingLimitTest checks bounded WAL payload encoding.
- These tests were inspected, not executed in this audit. Their presence is not reported as TESTS PASSED.

### Revised risk priority

1. **High — post-WAL shard quota failure can recur during recovery.** Physical shard limits need preflight or a recovery-safe capacity migration path.
2. **High — shard output can allocate beyond its configured byte cap before rejection.** Enforce the aggregate cap incrementally and/or stream publication.
3. **High — process-wide resource budget is absent.** Independent worlds/dimensions multiply per-journal caps and transient work.
4. **Medium/High — restart rebuild rewrites and fsyncs shards repeatedly.** Batch rebuild and measure recovery time/write amplification.
5. **Medium — list-returning compatibility APIs can materialize large collections.** Restrict call sites or provide streaming APIs.
6. **Medium — aggregate scratch/free-space reservation is absent.** Measure and reserve worst-case compaction/checkpoint headroom.

### Added required follow-up checks

- [ ] Add a test that forces a persistent per-shard entry/byte quota failure after WAL append and verifies deterministic documented recovery behavior; the preferred design should reject before WAL append.
- [ ] Add a test proving aggregate shard serialization stops at the byte ceiling before oversized heap allocation.
- [ ] Add tests for index-root disk quota preflight and journal reopen after quota exhaustion.
- [ ] Add a bounded rebuild benchmark that counts shard publications, bytes rewritten and fsyncs.
- [ ] Add a multi-journal resource-budget test once the process-wide admission policy is implemented.


## 9. Checkpoint-size upper-bound derivation

A conservative source-derived upper bound can be established for a valid current PlacementJournal retained history:

- Total retained placement event encoding is bounded by MAX_RETAINED_PLACEMENT_BYTES = 64 MiB. The checkpoint placement encoding omits the WAL-only version byte, so using the WAL aggregate as the bound is conservative.
- Every non-placement event is at most 345 bytes under the current format and validation:
  - event type: 1 byte;
  - sequence: 8 bytes;
  - world-key length: 4 bytes;
  - world key: at most 256 UTF-8 bytes;
  - chunk coordinates: 8 bytes;
  - applied digest length: 4 bytes and digest: 64 ASCII bytes.
  Anchor events are smaller; the applied-chunk event is the largest non-placement event.
- The retained event count is capped at 450,000. This is intentionally conservative because the placement aggregate is added separately even though placement events also consume the event count.
- Checkpoint payload prefix is 12 bytes (watermark + event count).

Conservative maximum:
64 MiB + (450,000 × 345 bytes) + 12 bytes = 222,358,876 bytes ≈ 212.06 MiB.

The configured checkpoint payload ceiling is 256 MiB, leaving approximately 43.94 MiB of headroom under this source-derived bound. The complete checkpoint file adds a 12-byte header and 32-byte SHA-256 trailer, which does not materially change the result. Thus, for valid events accepted by the current PlacementJournal limits and format, the 256 MiB checkpoint ceiling is not expected to be the first capacity limit.

This is a static derivation, not a generated maximum-size fixture. It depends on the current 256-byte world-key validation, fixed 64-character applied digest validation, 64 MiB aggregate placement payload cap and 450,000 retained-event cap remaining in force. Any future event type or larger identity/digest field must update this proof and the test suite.

The spool record framing adds 8 bytes per event (length + CRC), so its corresponding conservative size bound is approximately 215.5 MiB, far below its 16 GiB configured per-spool ceiling. The 5,000,000 event limits in spool/compactor/checkpoint are also looser than PlacementJournal's 450,000 retained-event ceiling for the current journal path. These loose component limits should be documented as internal defensive limits, not interpreted as actual journal capacity.

**Checklist update:** the source-derived checkpoint payload bound is now addressed by static arithmetic. A max-bound fixture/test remains desirable to guard against future format drift.
