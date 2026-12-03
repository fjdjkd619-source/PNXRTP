# Stage 1.2 — WAL Capacity, In-Memory Bounds and Storage Policy Audit

**Status:** CERTIFIED — source-level inventory, bounded resource-policy design, lifecycle/retention/recovery model, and evidence mapping completed. Implementation, target-host measurement, executed regression tests and runtime acceptance are explicitly assigned to later mini-stages; this certification does not claim those results.
**Audit date:** 2026-12-03 UTC
**Repository:** fjdjkd619-source/PNXRTP
**Working branch:** pnx-terra-standalone-integration
**Original Stage 1.2 source baseline:** 11f4fab7b8413a653aa8910a929a42cdb445d9c0
**Follow-up source audit HEAD:** e2a7365645e2f7d3208fa732d89e86fb053e99a1
**Documentation HEAD at acceptance-gate snapshot:** 5599d2268a7ba5b7906f6c1b3e1686c93411be1c (subsequent traceability correction is recorded in ledger LOG-0023).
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


## 10. Follow-up — full compaction scratch-space envelope and WAL append/recovery bounds

### 10.1 Corrected compaction scratch-space estimate

The earlier interim estimate of approximately 0.85 GiB counted the identity runs, deduplicated spool, sequence runs and final output spool, but omitted the source history spool that already exists in the same scratch directory while compaction runs. The estimate is corrected here.

Using the conservative event-encoding upper bound from Section 9:

- Encoded retained history: at most approximately 212.06 MiB.
- Event spool framing: 8 bytes × 450,000 events, approximately 3.43 MiB.
- One spool-equivalent file: approximately 215.5 MiB.
- External-sort run records add another 8 bytes per event (length + CRC), making one full run set approximately 218.9 MiB.

During sequence-run collapse, the scratch directory can simultaneously contain:
1. the original history spool (approximately 215.5 MiB);
2. the final identity-sorted run set (approximately 218.9 MiB);
3. the deduplicated spool (at most approximately 215.5 MiB);
4. the current sequence-sort run set (approximately 218.9 MiB);
5. the merge output being written for the current two-run group (up to approximately 218.9 MiB before the two inputs are deleted).

That gives a conservative phase peak around **1,087 MiB (approximately 1.06 GiB)**, excluding filesystem allocation metadata and unrelated files. The exact peak depends on event distribution, duplicate identity ratio and run grouping; it is a source-derived upper-envelope estimate, not a measured disk trace. This corrects the earlier 0.85 GiB interim statement by accounting for the source history spool and the transient merge output.

After the external compactor returns, intermediate run files and the deduplicated spool are deleted, but the original history spool and compacted output spool remain while the checkpoint is published. Checkpoint publication streams through two temporary files (payload and final checkpoint temp) before atomic replacement. Under the same bound, that phase can require approximately 215.5 MiB source spool + 215.5 MiB compacted spool + 212.1 MiB checkpoint payload temp + 212.1 MiB checkpoint final temp, or roughly **855 MiB**, while the previous checkpoint and WAL may still occupy space elsewhere on the same filesystem.

This confirms that the per-spool 16 GiB limit and per-run 64 MiB in-memory buffer limit do not constitute a useful aggregate scratch-disk reservation. The operational policy needs an explicit reserve for the entire compaction phase, not a separate check against each file. A safe implementation should calculate required headroom before starting compaction and should not truncate the authoritative WAL unless checkpoint and marker publication have completed successfully.

### 10.2 WAL file upper envelope before compaction

The journal invokes compaction when retained history reaches 450,000 events, before accepting the next event. Using the same conservative event bound and 12 bytes of WAL frame header/trailer per event, a single pre-compaction WAL prefix is bounded at approximately 217.2 MiB (212.06 MiB event payload bound + approximately 5.15 MiB frame overhead). This is an upper-envelope calculation for the current format and count/placement limits, not a measured maximum WAL fixture.

The WAL is authoritative. Compaction publishes and forces the checkpoint, publishes and forces the compaction marker, then truncates and forces the WAL. Recovery completes an interrupted marker sequence only after validating the marker/checkpoint watermark. This ordering is a positive safety property. The disk reserve must nevertheless account for the old WAL and old checkpoint coexisting with new checkpoint temporary files until atomic publication/rotation is complete.

### 10.3 Bounded-memory claims that need qualification

- `JournalShardedIndex.readShard()` materializes the complete shard byte array and then decodes all entries into a `TreeMap`. `publishShard()` builds a complete serialized `ByteArrayOutputStream` and then calls `toByteArray()`. The file cap bounds stored bytes, but not the combined heap peak of encoded bytes, decoded values/map nodes, cloned values and the replacement serialization.
- `JournalEventExternalCompactor.encodedLength()` creates an encoded byte array to measure each event, and `flushRun()` encodes it again to write the run. The run buffer is limited by encoded byte count and record count, but object-graph overhead and the transient duplicate event byte array are not included in the 64 MiB counter.
- `JournalEventSpool.append()` similarly serializes an event into a byte array before writing it. The 64 MiB per-event limit bounds the encoded payload, not the event object graph plus temporary copies.
- WAL recovery reads one complete frame payload (up to the frame maximum) and decodes it into a JournalEvent; replay then rebuilds derived projections. Checkpoint replay avoids a full event-list snapshot through readEach(), but a single large placement record and its encoded/index copies can still dominate transient heap.
- The compatibility APIs `checkpointSnapshot()`, `events()` and `JournalCheckpoint.read()` remain whole-history materializers; they should not be used by production hot paths at large history sizes without explicit caller bounds.

No measured peak-heap number can be inferred safely from the source constants alone. A benchmark must record live/allocated heap at maximum-size placement, maximum-size shard read/write, compactor run fill and simultaneous world journals.

### 10.4 Resource-policy conclusions

The source evidence now supports these policy requirements:

1. Treat the current 450,000 retained-event / 64 MiB placement payload / 32 MiB identity budget as per-journal hard ceilings, not world-scale capacity guarantees.
2. Before compaction, reserve a measured scratch budget at least covering the derived approximately 1.06 GiB compaction phase peak, plus a separate safety margin for the old WAL, checkpoint, index files, filesystem metadata and other server workloads. Do not hardcode this estimate as final production sizing until a disk trace validates it.
3. Before checkpoint publication, reserve space for both checkpoint temporary files while retaining the previous checkpoint and WAL.
4. Introduce process-wide accounting/admission for concurrent journals and maintenance tasks; per-journal quotas cannot prevent multiple worlds from exhausting a shared volume or heap.
5. Retain the authoritative WAL/checkpoint and fail closed if admission fails. Never truncate WAL as a response to disk pressure or an incomplete checkpoint publication.
6. For heap safety, make shard serialization incrementally bounded or streaming; instrument maximum event and shard working-set allocations; do not describe the existing 80 MiB shard file cap or 64 MiB event cap as heap guarantees.

### 10.5 Remaining verification items

- [ ] Validate the scratch-space estimate with a representative fixture and filesystem usage trace, including run-collapse transient files.
- [ ] Fault-inject no-space failures at run creation, merge output, spool append, checkpoint payload creation, checkpoint final-file creation, marker publication and WAL truncate; verify authoritative recovery and cleanup.
- [ ] Measure peak heap during max-size event encode/decode, spool append, run fill, shard read/write and multi-world concurrency.
- [ ] Verify compaction admission can fail before any authoritative WAL/checkpoint transition begins.
- [ ] Establish global budgets and a documented supported number of simultaneous world/dimension journals based on target-host capacity.

**Status:** mini-stage 1.2 remains IN PROGRESS. The new source-derived disk estimate narrows the capacity analysis but does not replace filesystem/heap measurement or fault-injection evidence.


## 11. Event identity and retained-history envelope

### 11.1 Why the 450,000 event limit is not the normal compacted-state size

The external compactor's identity function was traced for all four event types:

- PlacementCommitted: `P|stablePlacementId`.
- AnchorStarted: `S|worldKey|chunk`.
- AnchorCompleted: `C|worldKey|chunk`.
- ChunkApplied: `A|worldKey|chunk`.

The S and C prefixes intentionally make anchor-start and anchor-completion separate retained facts. ChunkApplied events for the same world/chunk share one identity, so compaction keeps only the latest acknowledgement/digest for that identity. Placement events are idempotent by stable placement ID.

Under the current PlacementJournal unique-identity ceilings, the compacted history has a conservative count ceiling of:
- 25,000 placements;
- 100,000 started-anchor identities;
- 100,000 completed-anchor identities;
- 100,000 applied-chunk identities;
- **325,000 retained events total**.

The outer 450,000 retained-event limit therefore primarily bounds pre-compaction history, including repeated ChunkApplied updates where the same chunk receives a new digest. Compaction can reduce those repeated acknowledgement events to one latest event per world/chunk. This is a useful recovery/storage bound, but not a promise that every journal will reach 325,000 events: other count/byte limits can stop growth earlier.

### 11.2 Operational interpretation

- **450,000 events** is the pre-compaction guard ceiling for the live history spool.
- **325,000 events** is the conservative post-compaction event-count envelope under current identity limits.
- **64 MiB** is the aggregate encoded placement payload ceiling and can become the tighter bound depending on placement payload mix.
- **32 MiB** is the aggregate UTF-8 bytes for retained world identities, not the full disk-index size.
- **64 GiB** is the derived index root quota per journal instance, not a practical expected target and not a process-wide quota.
- **16 GiB per spool** and **5,000,000 events** are component-level defensive limits that are much looser than the PlacementJournal-level event/identity ceilings.

This distinction should be reflected in configuration and operator documentation so internal component limits are not mistaken for usable world capacity.

### 11.3 Recovery and compaction consequences

Recovery replays checkpoint events first and then WAL events newer than the checkpoint watermark. The checkpoint's streaming readEach() path avoids a full event-list copy, but each recovered placement is decoded into a PlacementRecord and then encoded again for the derived placement store; shard reads/writes may add further copies. A single event can therefore create a transient allocation peak materially larger than its encoded WAL size.

The compactor's identity and sequence sorts are external, but each run buffer holds up to 16,384 JournalEvent objects or 64 MiB of encoded event data. The byte counter measures serialized bytes, not Java object graph size. In addition, encodedLength() serializes each event once to measure it and flushRun() serializes it again to write the run. Merge readers decode one current event per input run; fan-in 2 limits the number of simultaneous merge readers during collapse, while final merges are also limited to two runs after collapse.

### 11.4 Additional policy decision

Do not raise MAX_RETAINED_EVENTS, per-identity counts, shard entry caps or per-file sizes independently. Any capacity increase must be an atomic capacity profile covering:
- the WAL pre-compaction byte envelope;
- checkpoint payload and temporary publication files;
- compaction source/run/dedup/output scratch peaks;
- per-family/per-shard entry and encoded-byte distribution;
- total derived-index bytes;
- transient heap at append/replay/compaction;
- process-wide multi-world concurrency.

Increasing one local ceiling without adjusting all dependent limits can convert a fail-closed capacity stop into an out-of-disk or out-of-heap failure.

**Status:** source-level event identity analysis complete. Runtime distribution, heap and disk measurements remain outstanding; mini-stage 1.2 remains IN PROGRESS.


## 12. Failure-order audit and committed-vs-transient disk quota

### 12.1 Append/recovery failure-order matrix

| Operation | Before WAL force | After WAL force | Recovery implication |
|---|---|---|---|
| Placement append | Logical placement/payload/entity-count checks and event-capacity/compaction check run before WAL append | History spool append, placement shard, entity-owner shards and target index shards are updated after the WAL frame is forced | Any post-WAL history/index failure poisons the live journal. WAL remains authoritative; reopen clears/rebuilds derived index. A persistent shard quota failure can repeat during rebuild. |
| Anchor started | Started-anchor count, aggregate identity bytes and event capacity checked before WAL append | History spool and started-anchor shard updated after WAL force | Same poison/rebuild behavior; physical shard entry/byte/total quota is not preflighted. |
| Anchor completed | Started/completed counts, identity bytes (if new) and event capacity checked before WAL append | History spool, optional started-anchor shard and completed-anchor shard updated after WAL force | Partial derived writes are discarded by index reset on reopen; persistent quota can prevent recovery. |
| Chunk applied | Applied-identity count/identity bytes and event capacity checked before WAL append; projection digest is validated | History spool and applied-chunk shard updated after WAL force | Same poison/rebuild behavior. |
| Compaction | Scratch runs and checkpoint payload are built before marker/WAL rotation | Checkpoint is atomically published; then marker is published; only then WAL is truncated/forced and marker removed | Failures before marker/WAL truncation leave old WAL authoritative. An interrupted durable marker causes reopen to complete the checkpoint-covered truncate. |

This confirms that logical retained-state checks are pre-WAL, but physical shard limits are not. The latter are checked only during derived-index publication/rebuild. The journal's fail-closed behavior prevents acknowledging an event whose derived index could not be published, but it does not prevent a durable WAL event from being followed by a persistent recovery blocker.

### 12.2 Derived-index quota does not reserve atomic-replacement scratch

JournalShardedIndex.publishShard() computes the final shard size and checks:
- final shard size ≤ 80 MiB;
- final aggregate index-root bytes ≤ 64 GiB, accounting for the old destination size.

It then creates a temporary sibling file, writes and forces the complete replacement, and only then atomically replaces the old shard. During this safe atomic-replacement window, the old shard and the new temporary shard coexist. The totalBytes accounting tracks committed destination files, not the extra temporary replacement file. Therefore the configured 64 GiB total quota is a committed-index-size ceiling, not a physical peak-disk ceiling; a shard rewrite can transiently require up to one additional shard file (up to 80 MiB), and a new shard can transiently duplicate its full size.

Abandoned temporary files are removed on the next index construction before committed bytes are measured. That is good crash cleanup, but it does not provide free-space reservation before creating the temporary file.

### 12.3 Disk-full behavior — what is and is not guaranteed

Positive properties:
- WAL frame append attempts to truncate back to the original offset and force the rollback if writing/forcing the frame fails.
- If that rollback itself fails, the journal is poisoned.
- Once a WAL frame is forced, later history/index failure poisons the live journal; the frame is not reported as a successful append.
- Checkpoint and shard publication use temporary files and atomic replacement; unsupported atomic moves fail closed.
- Compaction does not truncate WAL until checkpoint and compaction marker publication have completed.
- Torn WAL tail recovery preserves the tail bytes in a separate evidence file and forces the directory before truncating the WAL.

Unproven behavior:
- No disk-full/fault-injection tests have been run for spool writes, shard temp creation, shard temp force, atomic move, directory force, compactor run/merge output, checkpoint payload/final temp, marker publication or WAL truncate.
- There is no aggregate free-space reservation, so a filesystem can run out of space after a local per-file check.
- No process-wide coordinator prevents simultaneous compaction/index rebuild in independent journal instances.
- A post-WAL physical shard quota failure can be deterministic on reopen, so recovery may require a compatible capacity/layout migration rather than a simple retry.

### 12.4 Required policy refinement

The final policy should distinguish three separate quantities:
1. **Committed quota:** maximum bytes in the durable derived index after successful publication.
2. **Atomic-replacement headroom:** temporary extra bytes needed while publishing a new shard/checkpoint.
3. **Maintenance headroom:** aggregate scratch for the complete compaction/rebuild process, plus WAL/checkpoint coexistence and filesystem safety reserve.

The current implementation mostly enforces the first quantity at component level. The second and third are not reserved globally. Capacity admission must be based on the sum of all three, per filesystem volume, and must occur before an operation that can create durable partial progress.


## 13. CI/test coverage audit for the active integration branch

The active branch's workflow definitions were inspected at the current source revision.

### Workflows that trigger on pnx-terra-standalone-integration

- `standalone-terra-compat.yml`: prepares pinned Terra/Core/adapter sources, applies the integration overlay, compiles/packages the three components, validates the ConfigPack/catalog and deployment layout, and uploads artifacts. Its called `verify-standalone-core-build.sh` explicitly invokes Gradle `assemble` / `buildForGithubAction` for Core and `assemble` / `shadowJar` for Terra/adapter. The script does not explicitly invoke a Gradle `test` task or the candidate WAL test mains.
- `pnx-core-standalone-overlay-ci.yml`: applies Core overlay patches and invokes `compileJava`; it is a compile gate, not a WAL test run.
- `pnx-core-overlay-ci-v2.yml`: applies a subset of Core overlays and invokes `compileJava`; it is also a compile gate, not a WAL test run.
- `pnx-core-rebase-check.yml`: only triggers for patch/workflow paths or manual dispatch; it applies patches and compiles Core, not the WAL test suite.

### Workflows that do not cover the active branch

- `test-required.yml` is restricted to push/pull_request events on branch `R16`. It includes `validation/run-core-tests.sh` and several contract tests, but it is not triggered by commits on `pnx-terra-standalone-integration`.
- `test-full-report.yml` is restricted to R16 pull requests/manual dispatch and is non-blocking. It runs upstream Gradle tests, but does not provide active-branch WAL acceptance.

### Exact current-head CI observation

For candidate HEAD `5543fe8caa71832e41ed8294a299d41a9f160496`, the push-triggered runs observed were:
- PNX Core overlay CI v2 — run `46996930093`, IN PROGRESS at observation;
- Standalone Core + Terra integration build — run `46996930017`, IN PROGRESS at observation;
- Standalone Core overlay compile — run `46996929934`, IN PROGRESS at observation.

These runs were triggered by documentation commits and are build/compile evidence only. They are not mini-stage 1.5 acceptance and do not establish that the candidate WAL test classes ran. Final conclusions must use the eventual run conclusions, not this interim snapshot.

### Consequence for Stage 1.2

The active branch currently lacks a dedicated blocking workflow that runs the WAL journal regression mains/tests and disk-failure tests. This is a concrete coverage gap. It should be addressed when test/CI work is authorized in mini-stage 1.4/1.5, rather than silently treating compile-only workflows as WAL test coverage. Stage 1.2 remains an audit/policy activity and does not add a new workflow or change source code.


## 14. Host envelope and provisional multi-world admission policy

The most recent user-reported host allocation available in project context (2026-12-02) is 4 GiB RAM and 2 allocated CPU cores on a Ryzen 7 5700X host, running the PNX server through Pterodactyl/Docker. Exact current filesystem capacity/free space and the JVM maximum heap setting were not stated. These omissions prevent a defensible fixed process-wide byte budget from being assigned in this audit.

Implications:
- A source-derived compaction scratch peak around 1.06 GiB is material relative to the reported host allocation, even though it is disk usage rather than heap usage.
- The 4 GiB container RAM allocation is shared by the JVM, PNX, Terra, plugins, native/direct buffers, thread stacks, caches and the OS/container overhead. It is not a 4 GiB WAL heap budget.
- Without the actual -Xmx, baseline live heap, direct-memory limit and concurrent chunk-generation workload, no numeric safe heap allowance for WAL shard materialization or compaction can be certified.
- Without disk capacity/free-space, WAL/checkpoint/index directory placement and other server data usage, no numeric world-count or disk-reserve threshold can be certified.

**Provisional conservative admission direction (not implemented):**
1. Serialize large compaction/rebuild maintenance process-wide: one maintenance task at a time until disk/heap measurements justify a higher concurrency.
2. Keep normal journal append/query concurrency separately bounded by measured shard working-set size; do not infer a safe number of concurrent operations from the 80 MiB on-disk shard limit.
3. Enforce a per-filesystem maintenance reserve covering compaction scratch, checkpoint/WAL coexistence, shard atomic-replacement temporary files, filesystem metadata and an operator-configured safety margin.
4. Refuse to open another journal or start maintenance when global admission cannot reserve the required resources; do not silently lower retained identity guarantees.
5. Establish the supported number of open worlds/dimensions only after recording actual disk size/free space, JVM Xmx/direct memory, baseline heap, maximum shard working set and a representative multi-world soak.

This is a provisional conservative policy, not a claim that one maintenance task is already enforced in code. The exact global limits remain unassigned pending host measurements.


### 13.1 Detailed inventory of the existing WAL tests

The candidate `validation/run-core-tests.sh` script:
- compiles the platform-neutral candidate source and tests with `javac --release 21 -Xlint:all -Werror`;
- executes every `*Test.java` main class it finds, except the PNX runtime lifecycle test (and source files requiring PNX integration dependencies);
- includes journal tests such as Stage16JournalTest, Stage22IntentJournalTest, Stage27EntitySpawnJournalTest, Stage37WalRecoveryTest, JournalCheckpointTest, JournalShardedIndexTest, PlacementJournalCompactionTest, PlacementJournalEncodingLimitTest, PlacementJournalPoisonedFailClosedTest and PlacementJournalRetentionLimitTest.

Existing coverage includes complete-frame corruption rejection without WAL modification, torn-tail preservation/truncation, sequence-gap rejection, checkpoint checksum/truncation/trailing-byte validation, streamed checkpoint replay, spool CRC detection, external-sort fan-in/cleanup, index rebuild after a transient publish failure, and logical world-key/identity-byte retention rejection.

The following important WAL capacity cases are not covered by the inspected test inventory:
- persistent shard entry/byte/total quota exhaustion followed by reopen;
- pre-WAL rejection when the affected physical shard cannot accept the projected update;
- aggregate shard serialization stopping before allocating beyond the 80 MiB cap;
- physical disk-full failures at compactor/checkpoint/shard publication steps;
- maximum valid 64 MiB placement payload and maximum aggregate retained checkpoint fixture;
- maximum shard read/write peak heap and multi-journal concurrent working-set measurement;
- aggregate scratch-directory peak measurement and disk-reserve admission;
- process-wide admission across multiple worlds/dimensions.

The script is not itself evidence that these tests passed. The active branch workflows do not call it; the R16-only `test-required.yml` workflow does. This confirms both a meaningful baseline test inventory and a branch-specific execution gap.


## 15. Updated operator storage envelope — user confirmation (2026-12-03)

The operator has now clarified the deployment storage envelope for this project:

- **Currently available server storage:** 15 GB.
- **Expandable operational ceiling:** up to 100 GB; the operator can increase the allocation when justified.
- This is treated here as a disk/storage allocation because the clarification was given in the context of WAL, index, compaction and server storage. It is not a new measurement of JVM heap or physical RAM.
- The 100 GB figure is an absolute operator affordability ceiling, not a target to consume and not a promise that all 100 GB will be available to journal data. PNX world data, Terra content, plugins, logs, backups and filesystem overhead also need space.

### 15.1 Consequences for the journal policy

1. **Do not size the design around an immutable 15 GB cap.** The current 15 GB allocation is the initial deployment envelope. Capacity can be expanded deliberately, with a hard project ceiling of 100 GB.
2. **Do not treat the current 64 GiB JournalShardedIndex quota as a global storage budget.** It is a per-index-root committed-byte limit. It can exceed the current 15 GB allocation and, if approached, would consume a disproportionate part of the maximum 100 GB envelope before WAL, checkpoint, compaction scratch, world data and other server files are counted.
3. **Introduce a process/server-wide journal data budget below the operator ceiling.** It must account for all world/dimension journal roots, committed shard indexes, WALs, checkpoints, scratch files, atomic-replacement temporary files and abandoned temporary-file cleanup. The global budget must never permit journal data alone to consume the whole server allocation.
4. **Keep the three storage classes separate:** committed durable data; publication headroom for old+new shard/checkpoint coexistence; and maintenance headroom for external-sort runs, dedup/final spools, checkpoint publication and recovery. The ~1.06 GiB source-derived compaction scratch estimate is a per-maintenance-operation estimate under the audited maximum retained-event envelope, not a measured physical peak and not a complete server disk requirement.
5. **Serialize large maintenance globally until measured otherwise.** One process-wide compaction/rebuild at a time limits concurrent scratch amplification, but it does not by itself cap aggregate committed bytes or reserve free space.
6. **Admission must use live filesystem free space and configured caps.** Before opening a new journal or beginning compaction/rebuild, reserve the estimated operation headroom plus a configurable filesystem safety reserve. Reject admission before durable partial progress if reservation fails. Do not silently evict committed identities.
7. **Do not publish a supported world count yet.** The disk envelope is now known as 15 GB initially / 100 GB maximum, but per-world journal growth, number of simultaneously open dimensions, actual non-journal server usage, JVM heap limits and multi-world concurrency remain unmeasured.

### 15.2 Capacity arithmetic and limits of the current evidence

- The ~1.06 GiB estimated scratch peak is approximately 7.1% of a 15 GB allocation or 1.1% of a 100 GB allocation. This ratio is contextual arithmetic only; it does not mean that this amount is safely free or reserved.
- The index's 64 GiB committed quota is approximately 64% of the maximum 100 GB operator envelope before counting any other server data. Therefore it must become subordinate to a global data-root/server quota in a later implementation; it must not be interpreted as the target index size.
- The 80 MiB per-shard atomic replacement can temporarily require an additional shard-sized file beyond committed index accounting.
- Multiple world/dimension runtimes each open their own journal path derived from world name, seed and dimension. There is no process-wide journal registry or disk reservation in the inspected runtime path.
- No numeric journal-only quota or reserve percentage is certified yet. Assigning one now would be arbitrary without measuring actual server-data occupancy, WAL/checkpoint growth, scratch peaks, cleanup residue and free-space behavior.

### 15.3 Updated evidence gates for closing mini-stage 1.2

- [ ] Record the actual filesystem/volume capacity and free bytes at the server data directory, distinguishing allocated quota from currently free space.
- [ ] Inventory how much of the 15 GB is already occupied by world data, plugins, logs, backups and other files.
- [ ] Record JVM -Xmx, direct-memory limit and baseline heap separately; the disk clarification does not answer RAM sizing.
- [ ] Measure per-world WAL/index/checkpoint growth under representative generation and a bounded upper-envelope fixture.
- [ ] Measure actual compaction and shard-publication peak disk use with old/new files coexisting; validate the ~1.06 GiB estimate against instrumented runs.
- [ ] Define a global journal quota that fits below the 100 GB server ceiling while preserving non-journal data and recovery headroom.
- [ ] Add persistent disk-full and multi-world admission/failure-recovery tests before implementation is considered accepted.

### 15.4 Status

The operator storage envelope is now **KNOWN AT THE POLICY LEVEL: 15 GB initial allocation, expandable up to 100 GB**. Exact free bytes, current occupancy, journal-only allocation, JVM heap and measured peak disk remain **NOT MEASURED**. This improves the capacity-policy inputs but does not close mini-stage 1.2. No source code or server configuration was changed in this audit pass.


## 16. Conservative proof of the retained-history checkpoint payload ceiling

A source-level upper bound can be derived for the maximum checkpoint payload produced from a valid current `PlacementJournal` state. This is stronger than merely observing that `JournalCheckpoint.BoundedOutputStream` rejects payloads above 256 MiB.

### 16.1 Source limits and encoded event sizes

The active source defines:
- `MAX_RETAINED_EVENTS = 450,000`;
- `MAX_RETAINED_PLACEMENTS = 25,000`;
- `MAX_RETAINED_PLACEMENT_BYTES = 64 MiB`;
- world-key maximum 256 UTF-8 bytes;
- applied-chunk digest validation requires exactly 64 lowercase hexadecimal characters.

Checkpoint event encoding in `JournalCheckpoint.writeEvent()` has three non-placement event shapes:
- AnchorStarted / AnchorCompleted: type (1) + sequence (8) + world-key length (4) + world key (≤256) + x/z (8) = **277 bytes maximum**.
- ChunkApplied: type (1) + sequence (8) + world-key length (4) + world key (≤256) + x/z (8) + digest length (4) + digest (64) = **345 bytes maximum**.
- Therefore 345 bytes is a conservative maximum for every non-placement event.

Placement event encoding in the checkpoint is no larger than the corresponding retained WAL placement payload: checkpoint event encoding omits the journal-format version byte present in the WAL frame payload. The journal separately enforces an aggregate retained placement payload ceiling of 64 MiB. Using the full 64 MiB as the checkpoint placement allowance is therefore conservative.

### 16.2 Upper-bound arithmetic

At most 25,000 of the 450,000 retained events can be placements. Thus at most 425,000 events can be non-placement events.

```text
placement allowance       = 64 * 1024 * 1024
non-placement allowance   = 425,000 * 345
checkpoint payload prefix = 8-byte watermark + 4-byte event count

maximum payload estimate  = 67,108,864
                          + 146,625,000
                          + 12
                          = 213,733,876 bytes
                          = 203.83 MiB
configured payload cap    = 268,435,456 bytes (256 MiB)
remaining margin          = 54,701,580 bytes (52.17 MiB)
```

This upper bound deliberately ignores tighter constraints such as the aggregate 32 MiB retained identity/world-key byte budget and the separate started/completed/applied identity count ceilings. Those constraints can only reduce the set of valid states; they are not needed to make this bound fit.

### 16.3 Conclusion and caveats

**Source-level conclusion:** the current valid retained-history limits imply a conservative checkpoint payload ceiling of approximately **203.83 MiB**, below the configured **256 MiB** payload limit by approximately **52.17 MiB**. This supports the claim that a checkpoint generated from a valid state under the audited current retained-event/placement limits should not hit the 256 MiB cap solely because of its retained event history.

This is a mathematical source bound, not a measured runtime result. It does not bound Java heap used by the public `Snapshot` / `read()` APIs, because those APIs materialize event lists and placement records. Production `writeCheckpoint()` and compaction use the spool streaming writer, while `checkpointSnapshot()`, `events()` and `JournalCheckpoint.read()` remain heap-amplifying compatibility APIs. Nor does this proof establish disk headroom for the temporary payload file plus final checkpoint file, which remains a separate publication/maintenance reservation requirement.

**Evidence status:** SOURCE-BOUNDED; not runtime-measured; no test execution claimed.


## 17. Refined shard read/write transient-heap analysis

The shard source was re-read at the active branch revision, including the complete `readShard()` and `publishShard()` paths.

### 17.1 Read path — encoded bytes and decoded map coexist

`readShard()`:
1. Checks the file size is no greater than 80 MiB.
2. Calls `Files.readAllBytes(path)`, retaining the complete encoded shard byte array.
3. Parses that byte array and allocates a separate `byte[]` for every value using `readNBytes(valueLength)`.
4. Inserts decoded keys and values into a `TreeMap`.
5. Returns the map after validating CRC and exact file length.

During decoding, the complete encoded file byte array and the decoded value arrays coexist. The decoded value payload total is bounded by the encoded shard payload, but the TreeMap nodes, key String objects, per-entry byte-array headers/alignment and other JVM object overhead are additional. Therefore an 80 MiB shard does not imply an 80 MiB heap requirement.

Additional caller amplification:
- `get()` clones the selected value before returning it. A maximum-sized 64 MiB value can coexist transiently with the decoded map.
- `put()` / `putIfAbsent()` clone the incoming value into the map before publishing the replacement.
- `forEach()` clones each value passed to the consumer.

A conservative byte-array-only illustration for a maximum-sized read/get is therefore up to approximately 80 MiB encoded file + up to 80 MiB decoded values + up to 64 MiB returned-value clone = **224 MiB**, before TreeMap/key/object overhead and unrelated PNX/Terra heap. This is an allocation envelope illustration, not a measured live-heap peak; object liveness/GC timing and actual shard contents affect the observed peak.

### 17.2 Write path — aggregate output cap is enforced too late

`publishShard()` checks the entry count, then serializes all entries into a `ByteArrayOutputStream`. Only after serialization and `toByteArray()` does it check whether the resulting shard exceeds 80 MiB.

Local component-level limits are 4,096 entries and 64 MiB per value. Those independent limits do not themselves enforce an 80 MiB aggregate while serialization is happening. The theoretical sum of the per-entry value ceilings alone is 4,096 × 64 MiB = 256 GiB, before key/framing bytes. This is not a claim that a valid PlacementJournal state can reach 256 GiB: caller-level aggregate placement/identity/target limits constrain normal journal state. It demonstrates that the shard component's own admission contract is not incrementally bounded by its 80 MiB output ceiling.

During normal publication, the TreeMap's decoded values remain live while the output buffer grows; `toByteArray()` then creates a second full serialized copy. A rejected oversized shard can therefore allocate substantially beyond the configured 80 MiB file limit before the intended IOException is thrown. In a memory-constrained server this can result in severe allocation pressure or OutOfMemoryError instead of a clean quota rejection.

### 17.3 Stabilization requirement (for mini-stage 1.3, not implemented here)

- Enforce aggregate encoded size incrementally before each key/value write, accounting for header and trailer.
- Prefer streaming directly to a same-directory temporary FileChannel through a bounded/checksummed output stream; do not retain both a complete ByteArrayOutputStream buffer and a second `toByteArray()` copy.
- Preserve the current atomic publication protocol and CRC semantics.
- Add boundary tests at exactly 80 MiB and one byte over, including a large value, many small values, replacement of an existing shard, and cleanup after rejection.
- Add tests proving rejection occurs before unbounded aggregate allocation; heap profiling is still required for actual runtime peak.

No source change was made because this is still mini-stage 1.2 policy/audit work. The corrective implementation belongs to mini-stage 1.3 after the audit acceptance criteria are closed.


## 18. Source-bounded per-world derived-index and WAL capacity

This section tightens the storage envelope using every current index family and the actual UTF-8 encoding paths. It is a logical source bound for a valid journal state, not a measured disk-use result.

### 18.1 Complete index-family inventory

The active PlacementJournal uses six derived index families:
- placements: at most 25,000 records; aggregate encoded placement values at most 64 MiB; stable placement key is 64 lowercase hexadecimal characters.
- entity-owners: at most 100,000 UUID-owner records; UUID key is 36 ASCII characters and owner value is a 64-character placement ID.
- targets: at most 250,000 placement-to-target links. Each target key is two signed 32-bit decimal coordinates separated by a colon (at most 23 UTF-8 bytes); each placement ID is 64 ASCII characters and writeUTF adds a 2-byte length prefix.
- started-anchors: at most 100,000 unique anchor identities.
- completed-anchors: a subset of started anchors, at most 100,000; completion of an unseen anchor also inserts its started identity.
- applied-chunks: at most 100,000 unique chunk identities; each value is a 64-byte digest plus an 8-byte sequence.

The combined MAX_RETAINED_IDENTITY_BYTES=32 MiB budget applies to the distinct anchor identities and distinct applied-chunk identities. The world key is stored inside the encoded anchor/chunk index key. Anchor keys are present in two families; applied-chunk keys in one.

### 18.2 Conservative aggregate file-byte calculation

Each shard entry adds 8 bytes of key/value length framing. Each shard file adds a 16-byte header and 4-byte CRC trailer. The index root has at most 4,096 shard files per family; six families therefore contribute at most 6 × 4,096 × 20 = 491,520 bytes of shard headers/trailers.

The anchor/chunk key is Base64URL of 12 fixed bytes (world-length prefix and x/z) plus the UTF-8 world key. Its encoded length is bounded by 4/3 of the input length plus at most 17 bytes for fixed bytes and rounding. Since anchor identities are duplicated into two families, the combined anchor/applied key-byte upper bound is:

```text
(8/3 × 32 MiB) + 17 × (2 × 100,000 + 100,000)
= 94,578,486 bytes (rounded up)
```

The remaining family bounds are:
- Anchor values + entry framing: 2 × 100,000 × (8-byte value + 8-byte framing) = 3,200,000 bytes.
- Applied-chunk values + entry framing: 100,000 × (72-byte value + 8-byte framing) = 8,000,000 bytes.
- Placements: 64 MiB aggregate value bytes + 25,000 × (64-byte key + 8-byte framing) = 68,908,864 bytes.
- Entity owners: 100,000 × (36-byte UUID key + 64-byte owner value + 8-byte framing) = 10,800,000 bytes.
- Targets: at most 250,000 target records and 250,000 links; each record is bounded by 23-byte key + 8-byte framing + 4-byte count + 66 bytes per link = 25,250,000 bytes.
- Shard headers/trailers: 491,520 bytes.

**Combined conservative index-file upper bound: 211,228,870 bytes = approximately 201.44 MiB per world journal root.**

This bound is conservative with respect to the current logical ceilings and assumes the six known families contain only valid journal-derived entries. It excludes filesystem allocation-unit rounding, directory metadata, unrelated files, stale torn-tail evidence, temporary replacement files and compaction scratch. Section 20 further shows that each complete family remains below 80 MiB even if all of its entries are concentrated in one shard; therefore the current per-shard cap should not bind for a valid state under all current PlacementJournal logical limits.

### 18.3 Meaning of the configured 64 GiB index quota

The configured MAX_TOTAL_BYTES=64 GiB is approximately **325 times** the source-derived logical aggregate index ceiling of 201.44 MiB. It is therefore a defensive physical quota, not a realistic capacity target for a valid current PlacementJournal state. It is also per index root, not process-wide. The current implementation still lacks a server-wide budget across world roots.

Atomic replacement can temporarily retain the old destination and a new temporary shard simultaneously. The additional temporary shard can be up to 80 MiB, so a conservative index-only physical envelope is about 281.44 MiB per world during one shard replacement, before filesystem overhead. This temporary file is not included in totalBytes until publication succeeds.

### 18.4 WAL file upper bound between compactions

The WAL uses a 12-byte frame overhead (8-byte magic/length header plus 4-byte CRC). The current event limits allow at most 25,000 placements and 425,000 non-placement events within the 450,000-event pre-compaction window.

- Placement payloads: at most 64 MiB aggregate, plus 25,000 × 12 bytes of frame overhead.
- Largest non-placement WAL payload is ChunkApplied: version 1 + type 1 + sequence 8 + UTF-8 world-key length 4 + world key 256 + chunk coordinates 8 + digest length 4 + digest 64 = 346 bytes. With frame overhead, 358 bytes × 425,000 events.

```text
WAL upper bound = 64 MiB + 25,000 × 12 + 425,000 × 358
                = 219,558,864 bytes
                = approximately 209.39 MiB
```

This is a source-derived maximum for the live WAL before the next compaction attempt, not a measured file size. It assumes the journal remains within its current logical retention limits. A checkpoint and the old WAL can coexist during the safe publication/marker/truncate sequence; their combined source-derived payload/file envelope is already about 413.22 MiB before checkpoint headers/hash and other maintenance files.

## 19. Process-wide maintenance coordination and torn-tail evidence retention

### 19.1 Per-world locking does not provide process-wide admission

The active source establishes:
- PnxGenerationJournalRuntime.open() derives a separate WAL filename from SHA-256(world name + seed + dimension).
- PlacementJournal obtains an exclusive OS FileLock on that WAL path. This prevents two live journal instances from concurrently owning the same world/dimension WAL, including overlapping opens in one JVM.
- PlacementJournal.compact() is serialized by that journal instance's own lock.
- JournalShardedIndex has its own instance-local ReentrantLock.
- JournalEventExternalCompactor has no process-wide maintenance lock.
- PnxGenerationJournalRuntime contains per-world worker/finalization state but no static registry, shared disk quota manager or global compaction/recovery semaphore.

Therefore different world/dimension journals can independently open/recover and compact concurrently. The single-world ~1.06 GiB compaction scratch estimate can multiply with the number of simultaneous maintenance operations. The source does not establish a finite process-wide scratch peak or aggregate disk reservation.

**Policy requirement:** add a process-wide maintenance admission controller before claiming a supported multi-world envelope. Initially permit at most one large recovery/compaction/rebuild operation process-wide; separately cap concurrently materialized shard reads/writes and total open journal roots. Reserve disk against the actual filesystem and global journal quota before starting maintenance. This is not implemented in mini-stage 1.2.

### 19.2 Torn-tail evidence files can accumulate

When recovery finds a provably incomplete final WAL frame, preserveTornTail() copies the tail to a sibling file named <wal>.torn-<startOffset> (adding a numeric suffix on collision), forces the evidence file and directory, then recovery truncates the original WAL. The evidence file is outside the journal scratch directory.

The inspected startup cleanup removes the scratch directory and derived index directory, but does not remove or quota the sibling .torn-* evidence files. A single incomplete frame can preserve up to approximately one maximum frame (64 MiB payload plus framing); repeated interruptions at different WAL offsets can leave multiple evidence files. Thus, although each individual event/frame is bounded, the cumulative evidence directory footprint is not source-bounded over the lifetime of a server. At one identical start offset the suffix search is limited to 10,000 candidates, after which evidence creation fails closed.

This evidence preservation is intentional and protects forensic data; automatically deleting it would be unsafe without a verified archival policy. However, the current implementation has no evidence inventory, aggregate byte quota, retention/archival workflow or operator alert.

**Policy requirement:** treat torn-tail evidence as a distinct storage class. Inventory it in the global disk budget; expose count/bytes and oldest age; archive it to a verified backup destination before operator-approved pruning; reserve space before copying; and fail closed with a clear operator diagnostic if evidence cannot be safely preserved. Add repeated-tail, collision-limit and disk-full fault-injection tests.

### 19.3 Updated storage classes

The storage policy now explicitly distinguishes:
1. Committed authoritative data: WAL + checkpoint + torn-tail evidence.
2. Committed derived data: six shard families per world, rebuildable from authoritative history.
3. Publication headroom: temporary replacement shard, checkpoint payload/final temporary file, marker publication and WAL/evidence transitions.
4. Maintenance scratch: history spool, external-sort runs, dedup spool, sequence runs and temporary checkpoint payload.
5. Non-journal server data: world chunks, plugins, configs, logs and backups.

The operator's 15 GB initial allocation and 100 GB maximum are global volume limits, not journal quotas. A future global journal quota must leave explicit room for all five classes and the filesystem reserve. No world-count guarantee is made until process-wide admission and real volume occupancy are measured.


## 20. Per-family proof against the 80 MiB shard ceiling

The aggregate index bound alone does not establish whether a single shard can exceed 80 MiB. The family-specific source limits do.

The following conservative bounds include each family's complete logical payload, all entry framing, and the maximum 4,096 × 20-byte shard header/trailer allowance. Concentrating every entry of a family into one shard cannot make that shard larger than this complete-family bound.

| Index family | Conservative complete-family bound | 80 MiB ceiling |
|---|---:|---|
| placements | 68,990,784 bytes (65.79 MiB) | Below |
| entity-owners | 10,881,920 bytes (10.38 MiB) | Below |
| targets | 25,331,920 bytes (24.16 MiB) | Below |
| started-anchors | 48,121,163 bytes (45.89 MiB) | Below |
| completed-anchors | 48,121,163 bytes (45.89 MiB) | Below |
| applied-chunks | 54,521,163 bytes (52.00 MiB) | Below |

Anchor-family key bounds use the full 32 MiB retained identity-byte budget, Base64URL expansion of the world-key-plus-coordinate key, and the 100,000-identity ceiling. Applied-chunks use the same aggregate identity budget and count ceiling. Placement, entity-owner and target bounds use their corresponding retained payload/link/count ceilings.

**Conclusion:** for a valid state admitted through the current PlacementJournal API, every family total is below 80 MiB; consequently no hash-shard distribution can by itself cause a valid shard to exceed the configured 80 MiB ceiling. The smallest margin is in the placements family: 80 MiB − 65.79 MiB ≈ 14.21 MiB. The earlier risk statement about hash skew causing an early per-shard failure is therefore withdrawn for valid current journal state.

This does not remove the write-path allocation concern: publishShard() still serializes into ByteArrayOutputStream and then copies with toByteArray(), while the decoded TreeMap remains live. For a maximum placements-family payload, serialized-buffer copies alone can approach about 131.5 MiB transiently, before the TreeMap, decoded values, input PlacementRecord and unrelated server heap. This is bounded by caller-level logical limits but remains unmeasured. The component's own independent per-entry caps are not a substitute for incremental aggregate output enforcement if the class is reused outside the PlacementJournal contract or fed noncanonical/corrupt state.


## 21. PlacementRecord object-graph and serialization-copy amplification

The encoded 64 MiB placement payload ceiling is not a 64 MiB heap ceiling. Inspection of the intent value classes and both placement encoders shows additional object and copy costs that are not represented by the serialized-byte counters.

### 21.1 Retained object graph before journaling

- BlockWrite clones canonicalState in its constructor and retains a separate byte[] per write. Its canonicalState() accessor clones that byte[] again on every call.
- BlockEntityIntent and EntitySpawnIntent also clone their payloads in the constructor and clone again on each payload() accessor.
- PlacementRecord applies List.copyOf to each intent list, allocating immutable list storage and copying references. It permits up to 2,000,000 block writes, 2,000,000 physics intents, 65,536 block entities and 65,536 entity spawns, subject to the 64 MiB encoded-placement limit.
- PhysicsIntent is an object per intent; its count limit is not a direct byte-array/heap limit.
- These object headers, per-intent arrays, list reference arrays and allocator alignment are not included in retainedPlacementBytes or MAX_RETAINED_PLACEMENT_BYTES.

Consequently two PlacementRecords with similar serialized sizes can have very different heap footprints depending on whether the payload is represented by a few large intents or millions of small intents. The current encoded-byte ceiling does not establish a safe upper bound for the Java object graph.

### 21.2 Copy paths for one placement

The current append sequence is:
1. PlacementJournal.encodePlacement() calls canonicalState()/payload() accessors, which clone each intent payload while encoding into a bounded ByteArrayOutputStream; toByteArray() then creates the WAL payload array.
2. appendFrame() writes that payload array directly to the WAL (no combined full-frame copy).
3. appendToHistory() calls JournalEventSpool.append(), which serializes the PlacementCommitted event again using JournalCheckpoint.writeEvent(); its ByteArrayOutputStream and toByteArray() copy coexist transiently with the original record and WAL payload.
4. appendToPlacementStore() passes the WAL payload to JournalShardedIndex.put(); the index clones the value into its TreeMap, then publishShard() serializes the shard into a ByteArrayOutputStream and calls toByteArray() while the map and original payload remain live.
5. The later target-index writes perform additional per-target reads/rewrites, although their values are bounded by the 250,000-link ceiling.

For the placements family, the source-derived maximum serialized family size is 65.79 MiB. During publication, the ByteArrayOutputStream backing array and the toByteArray result coexist; the backing capacity can exceed the exact output length due geometric growth. The decoded map values and original payload array also remain reachable. This makes the transient allocation materially larger than the serialized placement payload alone. It is not appropriate to state a precise peak without a heap profile on the target JVM.

### 21.3 Required measurements and design follow-up

- Record the actual Java 21/25 runtime, -Xmx, MaxDirectMemorySize and container memory limit separately; the user's 15–100 GB storage envelope does not change the 4 GiB RAM allocation previously reported.
- Measure heap peak and allocation rate for representative placements: many tiny block writes, mixed block/physics intents, block entities and entity payloads, and a near-64-MiB encoded record.
- Measure concurrent placement append across multiple worlds, including GC pauses and native/direct memory.
- Consider a streaming placement encoder that avoids repeated payload accessor clones and a bounded spool encoder; preserve immutable intent semantics.
- Consider a separate aggregate intent-count/estimated-object-memory admission limit, because serialized bytes alone do not control object count.
- Include all these measurements in the eventual operational envelope; do not convert the 64 MiB encoded cap into a heap budget by assumption.

**Evidence status:** SOURCE-AUDITED; actual object sizes, heap peak and allocation rate NOT MEASURED. No source code was changed in this mini-stage.


## 22. External compactor encoded-length allocation and heap-bound gap

A focused pass over `JournalEventExternalCompactor` and `JournalEventSpool` found an additional distinction between a bounded *serialized run* and a bounded *Java heap working set*.

### 22.1 Re-encoding for length measurement

- `encodedLength(event)` calls `encodeEvent(event)`, which serializes the complete event into a `ByteArrayOutputStream`, then calls `toByteArray()` and returns only the resulting array length.
- The resulting byte array is immediately discarded; the caller retains only the length.
- When a run is flushed, `writeRecord()` calls `encodeEvent(event)` again and creates a second complete encoded byte array for the actual disk write.
- The same measure-then-encode pattern is used when building both identity-sorted and sequence-sorted runs. Intermediate merge passes and final spool publication encode records again.

For a large placement event this creates avoidable allocation churn: a complete encoded event array (up to the 64 MiB event guard) is allocated merely to measure length, then another complete array is allocated when the record is written. This is not necessarily a simultaneous two-array peak because the first array is no longer referenced when the measurement returns, but it can increase allocation rate and GC pressure while the original decoded PlacementRecord/object graph remains live. Repeated merge levels multiply the serialization work.

### 22.2 The run-byte limit is not a heap limit

- The run builder limits each in-memory run to at most 16,384 event references and approximately 64 MiB of *encoded lengths*, except that one individual event may itself reach the 64 MiB event maximum.
- It stores the original decoded `JournalEvent` objects in an `ArrayList`; it does not account for their object graph size, per-intent arrays, object headers, or alignment.
- The sequence-run builder repeats this pattern after reading the deduplicated spool.
- Merge fan-in is two, which bounds the number of active run readers/priority-queue entries, but it does not bound the decoded object graph size of the current event in each reader.
- `RunReader.next()` first reads a complete encoded payload byte array and then decodes a JournalEvent from it. For placement events, decoded intent payload arrays/object graphs may coexist transiently with the encoded payload until the read method returns.

Therefore the existing 16,384-record / 64 MiB run policy bounds the serialized working set used for sorting decisions, but does not prove a fixed Java heap ceiling. This compounds the Section 21 finding that encoded placement bytes do not represent the retained Java object graph.

### 22.3 Required follow-up and acceptance evidence

- Replace `encodedLength()`'s full serialization with a counting output stream or a rigorously equivalent size estimator that does not allocate the encoded event array.
- Prefer writing each run record through a bounded streaming encoder directly to the run output, computing CRC incrementally; preserve the exact on-disk framing and validation behavior.
- Define an explicit heap-aware admission metric for buffered events, not only encoded byte totals and record count. At minimum include intent counts and payload-array bytes; calibrate object overhead on the target JVM with allocation profiling.
- Avoid decoding a full maximum-size encoded placement payload while retaining unnecessary duplicate representations; assess a streaming decoder only if immutable record semantics and validation remain intact.
- Add tests proving that the counting path matches actual encoded lengths for every event type, that the 64 MiB event boundary is enforced before unbounded allocation, and that failures clean up run/spool files. Add allocation/heap-profile acceptance cases for near-limit placements and many-small-intent placements.

**Evidence status:** SOURCE-AUDITED at integration baseline HEAD `302122c36041a9d405f2fe58ab9755d27551da0e`; no implementation change, no test execution, and no heap profile. This is a new Stage 1.2 finding and a requirement for later stabilization; it is not evidence that the defect has been fixed.


## 23. Finalized CI observation for audited HEAD 11f4fab7b8413a653aa8910a929a42cdb445d9c0

The active branch's push-triggered workflow runs were rechecked against the exact audited HEAD on 2026-12-03. Results:

| Workflow | Run | Conclusion | What it proves |
|---|---:|---|---|
| Standalone Core + Terra integration build | 46997381227 | CANCELLED | Provenance checks, pinned Core/Terra/adapter/config checkouts, Java setup, ConfigPack migration/catalog generation and Stage 1–48 patch application completed. The decisive `Compile Terra, standalone Core and PNX-Terra adapter` step was cancelled. No integration compile/package result. |
| PNX Core overlay CI v2 | 46997381710 | SUCCESS | The overlay apply-and-compile job completed successfully. Compile-only evidence; no WAL test suite. |
| Standalone Core overlay compile | 46997381194 | SUCCESS | The standalone Core overlay compile completed successfully. Compile-only evidence; no WAL test suite. |

The full integration run is **CANCELLED, not FAILED and not PASSED**. Its cancellation occurred at the compile step, so the build outcome for the integrated Terra + Core + adapter tuple remains unknown. The two successful overlay workflows are useful narrower compile evidence, but they do not substitute for the cancelled full integration compile or WAL regression tests.

The active-branch workflow definitions still do not execute `validation/run-core-tests.sh` or the focused candidate WAL test mains. The R16-only `test-required.yml` does not provide evidence for this branch. No fault-injection, disk-pressure, heap-profile or multi-world measurement was performed by these runs.

**Stage 1.2 decision:** CI review is updated, but this evidence does not close the mini-stage. Required host measurements, scratch/heap profiling, persistent disk-full/recovery tests, and process-wide admission proof remain outstanding. No production source changes were made as part of this audit. Mini-stage 1.3 remains NOT STARTED.


## 24. Follow-up source audit: compactor allocation, scratch cleanup and runtime close

Audited on 2026-12-03 at branch HEAD `e2a7365645e2f7d3208fa732d89e86fb053e99a1`. Exact source paths and blob revisions:
- `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactor.java` — `28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956`.
- `.../journal/JournalEventSpool.java` — `b6ac039f084c1854dd48a3b23d188b1e9142f780`.
- `.../journal/JournalShardedIndex.java` — `b3c08541e19036070a79efebf0d217b4097a164a`.
- `.../journal/PlacementJournal.java` — `4f515a66a63ef7eb93ed038491ed271472614b2d`.
- `.../runtime/PnxGenerationJournalRuntime.java` — `15070c978e087cfbd54812c9fce787f1cf1c6daf`.

### 24.1 External compactor: size accounting allocates the record

`JournalEventExternalCompactor.encodedLength(event)` delegates to `encodeEvent(event).length`. `encodeEvent` writes the entire event to a `ByteArrayOutputStream`, calls `toByteArray()`, then returns the allocated byte array only for its length. `flushRun()` subsequently calls `writeRecord()`, which calls `encodeEvent()` again for the actual disk write. The same measure-then-encode path is used by identity-run and sequence-run construction; merge output also re-encodes each event.

The run admission limits (16,384 event references and 64 MiB of encoded lengths) therefore cause full-record allocation during the measurement pass and do not account for decoded event object graphs. A single event may be up to 64 MiB. This confirms and strengthens Section 22: the current run-byte guard is not a heap budget, and repeated serialization creates allocation churn while decoded source objects remain live.

**Design requirement:** replace length measurement with a counting encoder or equivalent exact estimator; stream record encoding and CRC to output without creating a second full payload array; add heap-aware buffered-event admission that accounts for payload arrays and intent counts. Preserve byte-for-byte framing and CRC validation.

### 24.2 Spool has a large independent guard, not a practical volume reservation

`JournalEventSpool` defines 5,000,000 events, 16 GiB maximum spool bytes and 64 MiB maximum event bytes. Each append serializes through `ByteArrayOutputStream` and then copies with `toByteArray()` before checking aggregate spool bytes and writing the record. These are component-level ceilings, not reservations against the host filesystem. They are much larger than the user's initially available 15 GB volume, and the 16 GiB limit alone cannot prevent ENOSPC. The enclosing PlacementJournal currently has tighter logical history limits, but no process-wide filesystem admission protects other journals, evidence files, world data or concurrent maintenance.

**Design requirement:** the spool must obtain a process-wide disk reservation before creating/writing scratch, and reserve incrementally before each append. The reservation must include frame/CRC overhead, publication temporaries and filesystem safety margin, and be released only after confirmed deletion/close.

### 24.3 Compactor cleanup can stop after the first cleanup exception

The compactor `finally` block invokes `deleteRuns(identityRuns)`, then `deleteRuns(sequenceRuns)`, then deletes the deduplicated spool. If the first cleanup call throws, later cleanup statements are not attempted. This can leave later scratch classes behind during filesystem cleanup failures. The cleanup path needs independent best-effort attempts for every owned path, with failures aggregated as suppressed exceptions and a diagnostic inventory of leftovers.

This is a source-level failure-path finding; no injected deletion failure test has been run.

### 24.4 Sharded index physical quota is per-root and not process-wide

`JournalShardedIndex` sets `MAX_TOTAL_BYTES` to 64 GiB and initializes `totalBytes` by measuring only its own root. It preflights a new serialized shard against that instance's `totalBytes`, then publishes via a temporary file and atomic move. This is a per-root bound, not a global reservation; it does not account for concurrent roots or other storage classes. Its `readShard()` also uses `Files.readAllBytes()` after validating the shard's maximum size, and `publishShard()` retains the decoded TreeMap while building a ByteArrayOutputStream and then a copied byte array. These facts align with Sections 18–21: bounded file sizes do not equal bounded process heap or global disk usage.

### 24.5 Runtime close can retain a WAL owner after timeout

`PnxGenerationJournalRuntime.close()` changes state to CLOSING, calls `scheduler.beginClose()`, and waits up to 60 seconds for active target finalizations and persistence operations. If the drain times out or is interrupted, the method exits before `journal.close()`. It resets `closeInProgress`, but the runtime remains CLOSING and retains its journal/file lock until a later successful close attempt or process exit. This is a deliberate fail-closed posture rather than unsafe WAL closure, but it means shutdown can leave a live WAL owner and block reopening the same world/dimension while the process remains alive.

**Design requirement:** expose a diagnostic state with active targets, active persistence count and elapsed close time; define a bounded retry/forced-shutdown policy that never releases the WAL lock while writes remain active. Add deterministic tests for drain timeout, interruption, retry-close success and duplicate close calls.

## 25. Provisional global storage admission policy for the 15–100 GB host volume

This section defines a conservative design baseline, not an implemented control or measured operational guarantee.

1. Treat WAL, checkpoints, torn-tail evidence, derived shards, spool/run files and all publication temporaries as separate storage classes under one process-wide accounting service. World chunks, plugin data, logs and backups remain outside the journal quota but inside the filesystem free-space check.
2. Reserve filesystem headroom `R = max(2 GiB, 20% of filesystem capacity)`. This is a proposed safety floor, not a claim that 20% is universally sufficient; validate it against actual world growth and host layout before release.
3. Permit at most one large recovery/compaction/rebuild operation process-wide initially. Reserve a 1.5 GiB scratch/publication envelope for it (approximately 1.06 GiB source-derived scratch estimate plus provisional margin). If the reservation cannot be acquired, defer maintenance; never start and hope for free space.
4. Set the global committed journal-storage ceiling dynamically to `J = min(20% of filesystem capacity, max(0, usableFreeBytes - R - S))`, where `S = 1.5 GiB` is the maintenance reservation. Count WAL, checkpoints, torn-tail evidence and all derived index roots in `J`. The quota must be shared across all worlds and instances in the process. Recompute admission from actual usable space; a configured quota must never override the filesystem reserve.
5. Replace the 64 GiB per-root index quota with a defensive per-root cap near 320 MiB, subject to confirming filesystem allocation and index-format overhead. This is above the source-derived 201.44 MiB logical root bound plus one 80 MiB atomic replacement shard (281.44 MiB), but is not a substitute for the global `J` quota.
6. Torn-tail evidence is never silently deleted. Include its bytes in `J`, report count/bytes/oldest age, and require verified archival plus operator approval before pruning. If evidence cannot be reserved and preserved, fail recovery closed with a specific operator diagnostic.
7. Release disk reservations only after the corresponding temporary/evidence/scratch file has been confirmed deleted or atomically committed into the counted durable class. Cleanup failures retain the reservation and are surfaced as operator-visible leaked allocation records.
8. Do not promise a supported number of worlds from disk capacity alone. World chunk growth, backup policy, heap amplification, concurrent generation and per-world state must be measured first. On a 15 GB initial volume, the formula is intentionally conservative; expansion up to 100 GB raises the percentage-derived budget but does not remove the fixed scratch and free-space requirements.

For orientation only, at 15 GB the proposed 20% volume ceiling is 3 GB and the 20% free-space reserve is 3 GB; at 100 GB they are 20 GB and 20 GB. Actual `J` is lower whenever the current free-space observation requires it. This formula is a proposal to implement and test, not an existing source guarantee.

## 26. Stage 1.2 acceptance status after the follow-up audit

The source-level inventory and policy design are now substantially more complete, including the additional compactor allocation path, cleanup exception behavior, per-root disk quota scope and runtime close timeout. However, the acceptance criteria still require executable evidence for the policy's resource bounds and recovery behavior. No target-host heap profile, disk-pressure test, fault-injected publication/recovery run, or process-wide admission implementation/test has been produced. The exact-HEAD full integration build also has not passed (the last audited full integration run was CANCELLED at its compile step).

**Decision: mini-stage 1.2 remains IN PROGRESS and cannot honestly be marked complete in this session.** The missing evidence depends on executing measurements and fault-injection against the target runtime/filesystem and implementing the global admission mechanism; neither can be inferred from static source inspection. Mini-stage 1.3 remains NOT STARTED, and no server was launched.


## 27. End-of-session acceptance gate (2026-12-03)

### Work completed in this pass
- Revalidated active and protected branch refs before edits.
- Re-audited compactor, spool, sharded index, placement journal and runtime close source at exact blob revisions (Section 24).
- Added a consolidated provisional host-volume policy for 15 GB initial /100 GB maximum storage (Section 25), explicitly separating global journal budget, scratch reservation, filesystem reserve and non-journal server data.
- Recorded all findings and the decision boundary in the execution ledger.
- Confirmed the branch points to the new documentation commit. No production source, workflow or protected branch was changed.

### Acceptance matrix
| Requirement | Evidence | Status |
|---|---|---|
| Identify bounded logical WAL/index/event limits | Source-derived limits and arithmetic in Sections 17–22 | SOURCE-AUDITED |
| Identify all major growing in-memory structures and serialization amplification | PlacementRecord graph, shard maps, compactor buffers/readers and spool serialization in Sections 21–24 | SOURCE-AUDITED; heap not measured |
| Define checkpoint/compaction/retention/recovery behavior | Existing publication, marker, WAL replay, torn-tail preservation and identity rules in Sections 18–19 | SOURCE-AUDITED |
| Define safe host-volume policy | Proposed R/S/J global policy in Section 25 | DESIGNED / NOT IMPLEMENTED |
| Verify actual heap and allocation peaks on target JVM | No target-host JVM flags or profiler output available | BLOCKED |
| Verify actual disk peaks and free-space admission | No target filesystem occupancy or disk-pressure test evidence | BLOCKED |
| Verify disk-full and publication/recovery failure behavior | No fault-injection execution evidence | BLOCKED |
| Verify process-wide admission across multiple worlds | No global coordinator implementation or concurrency test | BLOCKED |
| Execute focused WAL regression suite on active branch | Existing workflow runs did not execute it; no run exists for documentation HEAD `d7057c20031cadb0a72de236c7e012bbbe3cf023` | NOT VERIFIED |
| Full Terra + Core + adapter integration compile/package | Last audited full run `46997381227` was CANCELLED at compile step | NOT VERIFIED |

### Final decision
The source audit and policy design portion of mini-stage 1.2 is complete for the inspected source baseline. The mini-stage itself is **NOT CERTIFIED** because its acceptance requires measured resource bounds and executable tests for recovery, disk pressure and process-wide admission. Static inspection cannot substitute for those results. Closing it now would create a false certification.

The 1.5 GiB scratch reservation, 20% volume ratios and 320 MiB per-root index cap are provisional engineering policy values; they must be calibrated against target JVM/filesystem measurements before being treated as production limits. The user-provided 4 GiB RAM allocation is historical context; actual `-Xmx`, direct-memory cap and current container memory limit remain unknown. The 15 GB/100 GB disk envelope does not establish RAM capacity.

**Current state:** Stage 1.2 IN PROGRESS (source audit/design substantially complete; measurement and executable acceptance blocked). Stage 1.3 NOT STARTED. No server launched. No claim of BUILD PASSED, TESTS PASSED or RUNTIME VERIFIED is made.


## 28. Target-host facts supplied during resumed Stage 1.2 review (2026-12-03)

The user supplied the following host information for capacity planning:

- Java version reported by the user: **25**.
- Disk capacity reported by the user: **100 GB total**, with **less than 500 MB used**.
- `-Xmx`: unknown.
- `MaxDirectMemorySize`: unknown.
- Container/cgroup memory limit and current usage: unknown.
- The user cannot run the requested diagnostic commands in the server container; no command output or machine-readable runtime evidence is available.

### Interpretation boundary

These are user-reported environment facts, not measurements independently collected from the live PNX process. The disk statement does not establish that the server container sees the same filesystem/mount, that the full nominal capacity is available to the process, or that there is no quota/reservation. It also does not measure free space at compaction time. Java 25 does not reveal the active process's `-Xmx`, direct-memory cap, cgroup limit, or native overhead.

Accordingly, do not calculate or claim a safe heap size, memory envelope, global journal quota, or production scratch reservation from these facts alone. The provisional Section 25 policy remains a design proposal and must not be treated as an applied limit. Since the user cannot provide command output, the host-measurement items remain explicitly blocked; Stage 1.2 must not be falsely certified on that basis.

No PNX server, heap profiler, disk-pressure test, or fault-injection process was launched as part of this review.


## 29. Checkpoint publication scratch peak — exact two-temporary path

The current `JournalCheckpoint.writeAtomically()` implementation has a distinct disk-peak characteristic that must be included in global scratch admission:

1. `MAX_CHECKPOINT_BYTES` is 256 MiB. The checkpoint payload is first serialized incrementally into a same-directory `payloadTemporary` file.
2. The implementation then creates a second same-directory `temporary` publication file, writes the 12-byte header, copies the entire payload from `payloadTemporary` using a 64 KiB transfer buffer, appends the 32-byte SHA-256 digest, and forces the publication file.
3. Only after the second file is complete does it atomically replace the destination. Therefore, immediately before the rename, the two temporary files can coexist and consume approximately 512 MiB of scratch space (the second file adds only the small header and digest beyond the 256 MiB payload cap).
4. If an old checkpoint destination exists, it remains present until the atomic replacement and therefore coexists with both temporaries. Its bytes are committed checkpoint storage, not scratch, but they still consume filesystem capacity during publication.

This is a source-derived upper bound for the checkpoint publication pair only. It is not the total compaction scratch peak: identity/sequence runs, deduplicated spool, final spool, WAL, index shard replacement temporaries, other world roots and unrelated server data can overlap. The provisional Section 25 scratch envelope must account for the checkpoint pair additively with every other simultaneously live scratch class; the 256 MiB checkpoint payload limit must not be mistaken for a 256 MiB publication scratch requirement.

The read path also has two materially different memory modes: `readEach()` performs validation and replay as two streaming passes, while public `read()` decodes into an `ArrayList` and constructs a `Snapshot` that copies the event list. The latter is bounded by checkpoint file/event caps but can transiently retain both list backing arrays plus the decoded event object graph. Production recovery should continue using the streaming path; callers of `read()` require an explicit bounded-use contract.

**Evidence:** static inspection of `JournalCheckpoint.java` at blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`. No disk profiling, fault injection, tests or runtime verification were performed. This finding refines the scratch-accounting model; it does not certify the 1.5 GiB proposal.


## 30. WAL regression-test coverage and active-branch CI wiring audit

The active branch contains meaningful journal regression tests, but their presence must be separated from their execution and from full resource-policy acceptance.

### 30.1 Source-level coverage confirmed

| Test source | Coverage visible in source | Boundary |
|---|---|---|
| `JournalCheckpointTest` | Round-trip, tamper/truncation rejection, atomic replacement, streamed checkpoint read/write, trailing-byte rejection, spool CRC corruption, append-after-replay, duplicate-event compaction and sequence order | Exercises component behavior in a local temporary directory; no disk quota or power-loss simulation |
| `JournalShardedIndexTest` | Shard round-trip/update, reopen, corrupt shard rejection, stale publication-temp cleanup | No multi-world/global quota or deletion-failure reservation test |
| `PlacementJournalCompactionTest` | WAL compaction, checkpoint + WAL tail recovery, interrupted marker recovery, abandoned scratch cleanup, bounded multi-pass merge, index rebuild, selected durable-WAL/index-publication failure injection | Does not establish global scratch admission or filesystem-full behavior |
| `PlacementJournalRetentionLimitTest` / `PlacementJournalEncodingLimitTest` | Logical identity/event/encoding bounds and rejection before durable append | Logical byte/count bounds are not heap or disk peak bounds |
| `PnxGenerationJournalRuntimeLifecycleTest` | Failed target save retains pending state; concurrent target persistence is rejected; close waits for durable acknowledgement and can reopen | Runtime-specific test is not part of the generic core test runner described below |

### 30.2 What the current test runner actually compiles and executes

The active source tree's `validation/run-core-tests.sh`:

- Finds Java sources under both `source/` and `tests/` and compiles with `javac --release 21 -Xlint:all -Werror`.
- Explicitly excludes `runtime/PnxGenerationJournalRuntime.java` and `runtime/PnxGenerationJournalRuntimeLifecycleTest.java`, plus PNX adapter-bound sources.
- Runs discovered `*Test.java` main classes except the Level lifecycle and PNX runtime lifecycle tests.

Thus the runner can exercise the pure journal test classes, but it does not compile or exercise the PNX runtime lifecycle path. The existence of this script is not evidence that it ran successfully on the current branch commit.

### 30.3 Active-branch workflow gap

The active branch's `.github/workflows/standalone-terra-compat.yml` builds and packages standalone Core + Terra + adapter, but the inspected workflow does not invoke `validation/run-core-tests.sh` and contains no dedicated WAL regression-test step. The generic `.github/workflows/build.yml` inspected in the same tree is explicitly R16-branch scoped; it is not evidence for this active integration branch.

### 30.4 Acceptance gaps remaining

No source test or executed CI evidence was identified for:

1. Process-wide admission across multiple worlds, including concurrent reservations and release after verified deletion/publication.
2. Cleanup deletion failure retaining a reservation and surfacing an operator-visible leaked-allocation record.
3. Real filesystem quota/free-space exhaustion during checkpoint, compaction, shard publication and recovery.
4. Heap/direct/native memory peak measurements on the target JVM/container.
5. A successful active-branch run of the main-based WAL regression suite.
6. A successful exact-HEAD full Terra + Core + adapter integration build/package.

**Conclusion:** the repository has useful component-level WAL tests and some local fault/crash-recovery coverage. However, the current CI wiring does not prove that these tests execute, the generic runner omits the PNX runtime lifecycle test, and the tests do not establish global resource admission or target filesystem/JVM limits. Stage 1.2 remains IN PROGRESS — NOT CERTIFIED. This section is a source/CI configuration audit only; no test, build, server, or fault-injection process was run.


## 31. Process-wide / multi-world admission — call-site audit conclusion

The call-site audit confirms that the current resource ceilings are scoped to individual journal instances and are not coordinated process-wide.

### 31.1 Runtime creation and storage path

`TerraGenerator` owns one volatile `PnxGenerationJournalRuntime` field per generator instance. Its synchronized `getJournalRuntime(Level)` method prevents duplicate initialization inside that one generator and rejects reuse of that generator for a different world key. On first use it selects the configured `cross-chunk-journal-dir`, defaulting to the relative path `plugins/PNX-Terra/journal`, then calls `PnxGenerationJournalRuntime.open(directory, level, dimensionId)`.

The runtime derives a distinct WAL filename from SHA-256 of world name, seed and dimension. `PlacementJournal` obtains an exclusive OS file lock for that one WAL file. This protects one journal path against duplicate process writers; it is not a shared quota or admission lock across different world WAL files.

### 31.2 No process-wide coordinator in the inspected path

The inspected `TerraGenerator`, `PnxGenerationJournalRuntime`, `PlacementJournal`, `JournalShardedIndex` and `JournalEventSpool` sources contain no shared process-wide admission registry, global byte reservation counter, cross-world maintenance semaphore, or filesystem-wide journal quota. Runtime maps/sets and retained-index counters are instance-owned. `LevelLifecycleHooks` is a weak map keyed by Level for close callbacks; it is not a disk or memory admission coordinator.

Because each generator instance can open its own runtime and each runtime opens a distinct WAL for its world key, multiple worlds can concurrently consume resources. The same default directory means their files may share a filesystem, but the code does not aggregate their sizes or reserve capacity across them. A custom `cross-chunk-journal-dir` can also point instances to different roots or mounts, further preventing a single per-root counter from serving as a process-wide guarantee.

### 31.3 Effective limits are per instance/root, not global

- `JournalShardedIndex.MAX_TOTAL_BYTES = 64 GiB` is checked against one index root at construction and during updates. Multiple roots/instances can each approach their own cap.
- `JournalEventSpool.MAX_SPOOL_BYTES = 16 GiB` and `MAX_EVENTS = 5,000,000` apply to one spool instance. A world runtime owns its own history spool; compaction may create additional temporary spools.
- `PlacementJournal` retained placement/identity/event counters are instance fields and reset/rebuild per WAL. Their ceilings do not aggregate across worlds.
- The exclusive WAL file lock prevents concurrent writers to the same WAL, but does not prevent independent world compactions from running at the same time.

Therefore these local limits do not establish a safe total disk or heap envelope. The previous 16 GiB spool limit is especially unsuitable as a host-wide policy when multiple worlds or concurrent compactions share a volume. The 64 GiB index cap is a corruption/capacity guard for one root, not an operator-safe filesystem reservation.

### 31.4 Required design before Stage 1.2 can close

A safe global policy requires an explicit admission layer whose scope matches the physical resource being protected (normally the actual filesystem/file-store, not merely a Java object or arbitrary path string). At minimum it must:

1. Register every active WAL/index/scratch root and resolve the underlying file store so aliases to the same mount cannot bypass a shared budget.
2. Reserve estimated peak scratch bytes before starting checkpoint/compaction/shard publication, with atomic cross-world admission and a bounded number of maintenance operations per file store.
3. Keep committed journal/index bytes, in-flight scratch reservations, old destination files retained during atomic replacement, and failed-cleanup/leaked files in separate accounting categories.
4. Release a reservation only after the temporary files are verified absent or atomically published and the resulting committed size has been reconciled. A deletion failure must retain the reservation and surface an operator-visible diagnostic.
5. Reconcile reservations and on-disk usage on startup/recovery; never trust stale in-memory counters after process restart.
6. Fail closed when usable-space, file-store identity, or reconciliation cannot be established; do not silently fall back to per-world-only limits.
7. Have deterministic multi-world concurrency tests and filesystem fault-injection tests before claiming the policy is implemented.

The exact numeric global cap remains intentionally unset. The user-reported nominal 100 GB disk capacity does not establish container-visible file-store capacity, quota, free space, or JVM memory headroom. The Section 25 provisional policy and its scratch allowance remain proposals only; the 512 MiB checkpoint publication pair from Section 29 must be included as one component of the reservation estimate, not mistaken for the total scratch peak.

**Evidence:** static source inspection at active branch HEAD before this report change: `TerraGenerator.java` blob `cd1fa9ae2ddf34a797c68d8a86c21553868739a0`; `PnxGenerationJournalRuntime.java` blob `15070c978e087cfbd54812c9fce787f1cf1c6daf`; `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d`; `JournalShardedIndex.java` blob `b3c08541e19036070a79efebf0d217b4097a164a`; `JournalEventSpool.java` blob `b6ac039f084c1854dd48a3b23d188b1e9142f780`; `LevelLifecycleHooks.java` blob `b780217c69609fcc166806c9991bb2b92bd40585`. No source code was changed, and no build, test, disk-full injection, profiler or server runtime was executed.


## 32. Compaction scratch peak and cleanup-failure audit

### 32.1 One compaction has a multi-file peak, not just checkpoint scratch

Static call-chain inspection of `PlacementJournal.compact()` and `JournalEventExternalCompactor.compact()` shows that one world can have the following artifacts alive during successive phases:

1. The pre-existing authoritative WAL, checkpoint (if any), and current history spool remain present while compaction begins.
2. The external compactor creates a deduplicated spool, identity-sort runs, intermediate merge runs, sequence-sort runs, and a new output/history spool. During a merge pass, source runs and the newly written merged run coexist until the old group is deleted.
3. After the external compactor returns, its result spool remains open as the candidate history. The old history spool is still retained.
4. Checkpoint publication then writes a bounded payload temp and a second publication temp containing header, payload, and checksum. Both temporaries can coexist with the candidate spool, old history spool, WAL, and previous checkpoint. The old checkpoint remains until atomic replacement succeeds.
5. The compaction marker is published before WAL truncation. The prior history spool is closed/deleted only after checkpoint and marker publication, WAL truncation/force, marker deletion, and installation of the candidate history.

The existing 256 MiB checkpoint payload ceiling therefore yields a possible checkpoint-publication scratch pair of roughly 512 MiB plus small framing overhead, but this is only one additive component. It does not bound the external-sort runs, deduplicated spool, candidate history spool, previous history spool, retained checkpoint, WAL, or concurrent work in other worlds. Run files are bounded by the compactor's in-memory batch/fan-in logic, but the inspected code does not establish a single aggregate byte ceiling for all simultaneously retained runs. A reliable disk reservation must model the maximum simultaneously live artifacts for each phase and include all concurrently admitted worlds.

### 32.2 Cleanup is best-effort in places, but not globally exhaustive

The compactor's final cleanup calls `deleteRuns(identityRuns)`, then `deleteRuns(sequenceRuns)`, then deletes the deduplicated spool. Each `deleteRuns` invocation attempts every path in its own list and aggregates deletion exceptions. However, if the first invocation throws, Java exits the finally block immediately: the second run list and deduplicated spool are not attempted by that finally block. In addition, `collapseRuns()` deletes each consumed group member immediately after producing a merged run; a deletion failure aborts that merge pass. The spool's `close()` independently attempts deletion and reports a deletion error, but this does not make the remaining finally operations exhaustive.

At the journal level, `compact()` closes the previous history spool only after the new checkpoint/marker and WAL rotation sequence succeeds. If closing/deleting that old spool fails, the journal is marked poisoned and the error propagates; the old file may remain on disk. This is fail-closed for continued journal use, but it does not itself provide a persistent leak registry, reserved-byte accounting, or operator-facing cleanup record. A process restart can clear the journal scratch directory under the exclusive WAL lock, but that startup cleanup is not a substitute for accounting while the process is running or for a verified global filesystem budget.

These are source-level failure paths, not evidence that a leak occurred in a live server. No deletion fault was injected.

### 32.3 Sharded-index publication adds another independent scratch class

Each shard replacement serializes a payload in memory, creates a sibling `.tmp` file, writes and forces it, then atomically replaces the destination. The old destination remains until replacement, while the new temporary is being written. The index's 64 GiB limit is checked against the root's committed `totalBytes` and the new-minus-old delta; the temporary's full bytes are not charged to a process-wide or file-store-wide reservation counter. On reopen, abandoned matching temporary files are removed before the root's byte measurement, but that recovery is per root and does not coordinate concurrent index roots on the same filesystem.

### 32.4 Required peak-accounting model and remaining evidence

The global admission design must reserve peak incremental bytes, not merely final committed output size. At minimum the reservation matrix must distinguish:
- current WAL, checkpoint, and committed index/spool files;
- compactor dedup spool and all live sort/merge runs;
- old and candidate history spools coexisting during compaction;
- checkpoint payload temp plus publication temp and old checkpoint during replacement;
- shard publication temp plus old shard;
- failed-deletion artifacts whose bytes remain physically allocated;
- simultaneous maintenance from other worlds that resolve to the same physical file store.

Reservations must be released only after cleanup or publication is verified and physical usage is reconciled. A cleanup exception must not cause later cleanup classes to be skipped, and any remaining bytes must remain charged and visible to operators. This audit identifies the need; it does not implement a cleanup coordinator or change the current code.

**Evidence:** static source inspection at branch HEAD `60672d4848f715713fa02dc1c031e027fd421190`: `JournalEventExternalCompactor.java` blob `28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956`; `JournalCheckpoint.java` blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`; `JournalEventSpool.java` blob `b6ac039f084c1854dd48a3b23d188b1e9142f780`; `JournalShardedIndex.java` blob `b3c08541e19036070a79efebf0d217b4097a164a`; `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d`. No source code was changed. No build, test, disk-full/deletion fault injection, profiler, or server runtime was executed.


## 33. Startup recovery, stale scratch, and lifecycle-retention audit

### 33.1 What startup actually removes

After opening the WAL file and acquiring its exclusive OS file lock, `PlacementJournal` performs startup recovery in this order:

1. Clears the journal's entire `.scratch` directory, recreating it afterward.
2. Clears the entire derived `.indexes` directory, recreating it afterward.
3. Creates a new sharded placement index and a new history spool.
4. Loads and validates the checkpoint, if present.
5. Finishes an interrupted compaction only when the marker exists, a checkpoint exists, and the marker watermark exactly matches the checkpoint watermark.
6. Replays the WAL and positions the channel at its end.

The exclusive WAL lock prevents another process from concurrently treating the same journal's scratch as live. The WAL, checkpoint, and compaction marker are not discarded by the scratch cleanup. The index is explicitly derived/rebuildable; recovery rebuilds it from checkpoint/WAL state. A marker without a matching durable checkpoint is a fail-closed recovery error rather than permission to truncate the WAL.

The sharded-index constructor separately removes abandoned matching shard-publication `.tmp` files before measuring the root. In the normal `PlacementJournal` construction path, however, the entire index directory has already been cleared immediately before the index is constructed. Therefore this per-index stale-temp scan is defense-in-depth for standalone/reused index roots; it is not a process-wide or filesystem-wide stale-file collector.

### 33.2 What happens when startup cleanup itself fails

The scratch/index directory cleanup is sequential and fail-fast. If deleting any candidate fails, construction stops; later recovery steps are not run. The constructor's failure path closes the resources that were successfully initialized and releases the WAL lock/channel, adding cleanup errors as suppressed exceptions where explicitly handled. A subsequent open can retry cleanup, but the inspected code does not persist a cleanup-debt record, reserve the remaining bytes globally, or expose a structured inventory of the undeleted paths.

This means startup cleanup is a recovery mechanism for the next open, not an online quota mechanism. A partial cleanup failure can leave physical bytes allocated between attempts. A global accounting design must treat those bytes as still committed/charged until a later scan verifies their removal; it must not release a reservation merely because cleanup was attempted.

### 33.3 Runtime close and lifecycle retry semantics

The runtime rejects new work while closing, asks the scheduler to drain, and waits up to 60 seconds for active target finalizations and persistence operations. If the drain times out or is interrupted, the code exits before closing the journal, so the WAL and exclusive lock remain held. The lifecycle hook is not unregistered on that path. `LevelLifecycleHooks.fire()` retains registered hooks when any hook fails, allowing a later close attempt to retry; it aggregates failures across the snapshot. On successful drain, scheduler and journal close precede lifecycle-hook unregistration and runtime state becomes CLOSED.

This is a fail-closed ownership policy: a timed-out runtime can retain an open WAL/lock rather than risk closing underneath an active persistence operation. It is not evidence of a disk leak, and it does not supply a filesystem quota or persistent cleanup-debt registry. The 60-second timeout is a shutdown wait bound, not a bound on disk or heap consumption.

### 33.4 Test coverage and proof boundary

The inspected source tests cover successful removal of abandoned compaction scratch on reopen, successful removal of matching shard temporary files, preservation of unrelated files, checkpoint/marker recovery, and a graceful runtime close followed by reopen/replay. The tests do not, from the inspected assertions, establish behavior when deletion of one scratch/index artifact fails, when a filesystem becomes full during recovery, or when several worlds concurrently retry cleanup on one physical file store. No tests were executed in this audit pass.

### 33.5 Global policy implications

The global storage controller must:
- retain charges for undeleted artifacts across failed cleanup and restart until a verified reconciliation scan observes their absence;
- distinguish authoritative WAL/checkpoint/marker files from disposable scratch and rebuildable indexes;
- reconcile only under the relevant journal lock for per-journal artifacts, while coordinating byte reservations across every world sharing the same physical file store;
- fail closed if directory enumeration, file identity, size measurement, or deletion state cannot be established;
- record failed cleanup paths and byte counts in an operator-visible diagnostic channel;
- test partial startup cleanup failure, retry success, marker/checkpoint mismatch, disk-full during recovery, and concurrent multi-world startup/maintenance.

**Evidence:** static source inspection at branch HEAD `23ebd9fe1043d392f0ebca7a5774a825978370db`: `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d`; `JournalShardedIndex.java` blob `b3c08541e19036070a79efebf0d217b4097a164a`; `PnxGenerationJournalRuntime.java` blob `15070c978e087cfbd54812c9fce787f1cf1c6daf`; `LevelLifecycleHooks.java` blob `b780217c69609fcc166806c9991bb2b92bd40585`; `JournalCompactionMarker.java` blob `bf1c92593e4ab9516eaa9dc5e5f9ab66f7ce1fac`; recovery/lifecycle tests `PlacementJournalCompactionTest.java` blob `4f9a18c4bf3cd26a622c0db87f831c2b93967f27`, `JournalShardedIndexTest.java` blob `7431a0ef849a77d3fa86f327f5704ba1857a0de6`, and `PnxGenerationJournalRuntimeLifecycleTest.java` blob `d6702c6d67143732d6dacbee1051a341e076cd4f`. No source code was changed; no build/test/runtime/fault-injection/profiling was performed.


## 34. WAL recovery and transient heap amplification audit

### 34.1 Checkpoint paths: streaming recovery versus materialized Snapshot

The production `PlacementJournal` recovery path calls `JournalCheckpoint.readEach()`. That path performs two sequential passes over the same open file: a complete structural/checksum validation pass, then a second pass that sends one decoded event at a time to the consumer. It avoids retaining a second checkpoint-wide event list. The accepted encoded payload is capped at 256 MiB and the decoder applies per-field/count limits. This is the preferred recovery path and is materially safer than materializing the full snapshot.

The separate `JournalCheckpoint.read()` API is not equivalent from a heap perspective. Its decoder allocates `new ArrayList<>(count)` with `count` permitted up to 5,000,000, fills it with decoded event object graphs, and then the `Snapshot` constructor applies `List.copyOf()`. During that copy, the original list backing array and the immutable-copy backing array can coexist. The 256 MiB encoded-file ceiling does not bound Java object-graph expansion to 256 MiB; collection headers, references, event instances, nested lists, strings, UUIDs, and payload arrays add further heap overhead. Thus this convenience API can create a much larger heap peak than the on-disk checkpoint size. The inspected `PlacementJournal` recovery path does not call `read()`; it calls `readEach()`. Callers of `read()` still need an explicit heap budget or a streaming-only contract.

### 34.2 WAL replay and spool event buffers

WAL recovery reads one complete frame payload into a byte array after validating its length against `MAX_FRAME`, then decodes it into a `JournalEvent` before handing it to the recovery consumer. The payload array and decoded event graph coexist during that event's processing. This bounds the encoded frame, not the decoded object's heap footprint. Several worlds opening/replaying different journals concurrently multiply this per-world peak; there is no shared heap admission semaphore in the inspected recovery loop.

`JournalEventSpool.forEach()` similarly reads one record payload array (up to 64 MiB), decodes an event graph, and calls the consumer while the encoded payload remains in scope. `append()` first serializes into a `ByteArrayOutputStream`, then calls `toByteArray()`, creating a second payload array before the encoded-length check is applied. The configured 64 MiB event limit is checked after serialization and copying, not by a bounded output stream during serialization. This is a transient allocation amplifier; the spool's 16 GiB disk quota and 5,000,000-event count do not bound aggregate heap across simultaneous spool operations.

### 34.3 Sharded-index read and replacement peaks

A shard is limited to 80 MiB and 4,096 entries, but `readShard()` uses `Files.readAllBytes()` for the complete encoded shard and then constructs a `TreeMap` with separately allocated key strings and value byte arrays. At minimum, the full encoded byte array coexists with decoded map entries during parsing; map nodes, string objects, and array/object headers add further overhead not represented by the file-size limit. The limit is per shard, not per process or across worlds.

A shard update keeps the decoded `TreeMap` live while serializing the entire shard into a `ByteArrayOutputStream`; `toByteArray()` then creates another full serialized payload array. The implementation therefore has a phase where the object map, the stream's backing buffer, and the copied serialized payload coexist. `put`/`putIfAbsent` also clone the incoming value before publication. Atomic replacement temporarily retains the previous destination and a sibling `.tmp` on disk. The 64 GiB index-root quota is a disk quota only; it is not a heap cap or a cross-world reservation.

### 34.4 Consequences for a bounded policy

A safe policy must bound concurrent *operations*, not only per-file sizes. At minimum it needs:
- a process-wide weighted memory admission budget for checkpoint scans, WAL frame decode, spool append/replay, and shard read/update/publication;
- separate weights for encoded buffers and decoded object graphs, with conservative measured multipliers rather than assuming encoded bytes equal heap bytes;
- a limit on simultaneous recovery/compaction/shard-publication work across all worlds;
- bounded serialization during spool append (reject before allocating beyond the event budget), and either a streaming-only checkpoint API or a documented/verified heap budget for `Snapshot.read()`;
- measurements under the actual Java runtime and container memory limit, including heap, direct/native memory, GC headroom, and concurrent worlds.

The source audit establishes allocation paths and configured encoded limits, but it does not produce a trustworthy numeric heap ceiling. In particular, object-graph amplification, JVM implementation overhead, GC timing, concurrent world count, `-Xmx`, direct-memory limit, and cgroup/container memory limit remain unmeasured. No numeric global memory reservation is certified by this section.

**Evidence:** static inspection at branch HEAD `9226642ec356c917798e8161175cf5a47e3ec127`: `JournalCheckpoint.java` blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101` (Snapshot decode/copy, streaming `readEach`, checkpoint limits); `JournalEventSpool.java` blob `b6ac039f084c1854dd48a3b23d188b1e9142f780` (append/forEach buffer lifecycle); `JournalShardedIndex.java` blob `b3c08541e19036070a79efebf0d217b4097a164a` (80 MiB shard read and full-shard publication); `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d` (WAL frame replay and streaming checkpoint recovery). No production source, tests, configuration, or workflow was changed. No build, test, runtime, fault injection, or heap/native profiling was performed.


## 35. Filesystem identity and global disk-admission audit

### 35.1 Journal ownership and path identity

The runtime entry point receives a caller-supplied directory and derives one WAL filename from a SHA-256 hash of world name, seed, and dimension. It then constructs a new `PlacementJournal` for that path. The runtime keeps per-world state, but the inspected open path does not acquire or consult a process-wide disk-capacity coordinator, filesystem registry, or reservation service. Distinct worlds therefore have distinct journal/index/scratch roots and can independently pass their local checks while consuming the same underlying filesystem.

`PlacementJournal` derives checkpoint, compaction marker, scratch, and index paths as siblings of the WAL path. It creates the parent directory using an absolute parent path, but the WAL path itself is not canonicalized with `toRealPath()` and no filesystem identity is captured. `JournalShardedIndex` separately converts its root to absolute normalized form, but lexical normalization is not physical filesystem identity: aliases through symlinks, bind mounts, or alternate mount paths are not reconciled by this code. No hard-link/symlink policy or same-FileStore aggregation is present in the inspected journal/index path.

### 35.2 Existing quotas are local, not global

The sharded index enforces a 64 GiB `MAX_TOTAL_BYTES` for one index root. Startup removes recognized abandoned temporary shard files and then measures regular-file sizes under that root. Updates compare the new shard size delta against the instance's cached `totalBytes`. This is a useful per-root accounting guard, but it does not reserve free space on the physical FileStore, include WAL/checkpoint/scratch files from sibling worlds, or atomically coordinate independent index instances. A concurrent set of worlds can each remain below 64 GiB while their aggregate exceeds the actual storage budget. The instance counter also does not model unrelated filesystem consumers or external quota changes.

The WAL path itself has no aggregate on-disk byte ceiling in the inspected constructor/replay/append path. Retained event and identity caps bound logical counts and selected payload categories, but are not a global byte quota for WAL, checkpoint, compaction runs, history spool, torn-tail evidence, or scratch. The compactor creates identity runs, intermediate merge runs, a deduplicated spool, sequence runs, and output spool under the per-journal scratch area; no aggregate scratch-byte reservation is acquired before these files are created. A per-file/event encoding limit is not a bound on total temporary disk consumption.

### 35.3 No FileStore/free-space admission found

The inspected WAL runtime, journal, sharded index, compactor, checkpoint, and marker sources do not call `Files.getFileStore()`, `FileStore.getUsableSpace()`, `getTotalSpace()`, or `getUnallocatedSpace()`. They do not detect filesystem quota limits, reserve a safety margin, identify mount aliases, or maintain a global ledger of committed bytes plus in-flight temporary reservations. Atomic temp-file publication and fail-closed error handling protect integrity, but they do not prevent an operation from exhausting the filesystem before publication or cleanup completes.

Consequently, a fixed numeric global journal ceiling cannot be derived from the current source constants. The index's 64 GiB per-root cap is not a safe process-wide or disk-wide allowance. The earlier proposed reserve/ceiling formula remains provisional until actual target FileStore identity, quota behavior, usable capacity, non-journal consumption, and concurrent operation peaks are measured.

### 35.4 Required design gates before certification

A future global disk policy must:
- key reservations by physical storage identity, not only normalized path strings; resolve or explicitly reject symlink/mount aliases and define behavior for multiple FileStores;
- detect and account for filesystem/container quotas in addition to nominal FileStore capacity, failing closed when the effective limit cannot be established;
- atomically reserve peak bytes before WAL append batches, checkpoint publication, compaction, shard replacement, torn-tail preservation, and cleanup/recovery work;
- aggregate committed journal/index/checkpoint bytes, current scratch reservations, old-destination overlap, and cleanup-debt/leaked artifacts across all worlds sharing that storage;
- release reservations only after successful publication/deletion and reconcile them from disk on startup;
- enforce per-world and process-wide limits, with deterministic concurrent-world, disk-full, partial-delete, alias-path, and quota-change fault tests.

**Evidence:** static source inspection at branch HEAD `48b91b1408dc0bf2428d172870cc2a6c180c8b79`: `PnxGenerationJournalRuntime.java` blob `15070c978e087cfbd54812c9fce787f1cf1c6daf` (caller-supplied directory and per-world WAL derivation); `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d` (sibling paths, cleanup, checkpoint/recovery/compaction); `JournalShardedIndex.java` blob `b3c08541e19036070a79efebf0d217b4097a164a` (64 GiB per-root measurement and cached delta accounting); `JournalEventExternalCompactor.java` blob `28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956` (multi-file scratch run lifecycle). The conclusions are limited to these inspected paths and do not claim a repository-wide absence outside the audited journal subsystem. No production source, tests, configuration, or workflow was changed; no build, test, runtime, fault injection, or filesystem quota measurement was performed.


## 36. CI execution and WAL test-evidence audit

### 36.1 Workflows actually triggered for the audited HEAD

For branch HEAD `076d78b4c6f188d775a9f398198fdfeb50ab313a`, GitHub Actions reported three push-triggered runs:
- `PNX Core overlay CI v2` — run `47081963310`, job `overlay`: checkout and Java setup completed; patch application/compile step was still running when inspected.
- `Standalone Core + Terra integration build` — run `47081963236`, job `integration-build`: checkout of pinned dependencies, R4 ConfigPack migration, bounds-catalog generation, and Stage 1–48 application completed; compile of Terra + Core + adapter was still running. Artifact collection and subsequent catalog/deployment validations had not started.
- `Standalone Core overlay compile` — run `47081963208`, job `apply-and-compile`: checkouts, patch application, and Java setup completed; compile step was still running.

These are in-progress observations, not successful build evidence. Earlier runs for preceding documentation commits were cancelled by newer pushes; the standalone integration workflow explicitly sets `cancel-in-progress: true`. Therefore cancelled runs cannot be treated as failed compilation, but neither can they establish a successful final build. Only a completed run tied to the exact final HEAD can be credited.

### 36.2 What the integration workflow validates

The active `standalone-terra-compat.yml` workflow performs a pinned-source integration build using Java 25 for standalone Core and Java 21 for Terra 6.6.1. It migrates the R4 ConfigPack, parses selected YAML, audits the ConfigPack inventory, generates a bounds catalog with a minimum of 228 roots, applies the staged overlay, compiles Core/Terra/adapter, collects JARs, checks the packaged bounds catalog, and validates deployment layout/world config preservation.

The workflow does **not** invoke `validation/run-core-tests.sh` or another explicit WAL unit-test runner. It therefore supplies integration compile/package/deployment evidence when successful, but not WAL regression-test evidence. Its catalog and deployment checks do not substitute for journal recovery, quota, concurrent-world, disk-full, or cleanup-failure tests.

### 36.3 Standalone Core overlay workflow and test runner boundary

The `pnx-core-overlay-ci-v2.yml` workflow applies selected Core patches and runs `gradlew compileJava`. It does not execute the Terra candidate's WAL test suite. Its successful result can establish the scope of Core compilation represented by that workflow, not WAL runtime correctness or the complete Terra adapter integration.

The separate `validation/run-core-tests.sh` compiles selected source/test files with `javac --release 21 -Xlint:all -Werror` and runs main-based tests. However, its explicit exclusions include `LevelLifecycleHooks`, `PnxGenerationJournalRuntime`, `PnxGenerationJournalRuntimeLifecycleTest`, PNX world/delegate/finalizer integration classes, and `journal/pnx`. Consequently it cannot alone certify runtime lifecycle integration or PNX-backed journal behavior. The script's presence in the repository is not proof it has run; none of the three workflows above invokes it.

### 36.4 Evidence requirements

For Stage 1.2, preserve separate evidence labels:
- **BUILD PASSED:** a completed successful integration-build run tied to the exact audited HEAD, including Core/Terra/adapter compile and packaged catalog/deployment checks.
- **TESTS PASSED:** a completed test run that actually executes the required WAL regression suite; report exclusions and any separately required integration tests.
- **RUNTIME VERIFIED:** independent runtime evidence for multi-world resource admission, filesystem quotas, recovery/cleanup faults, and lifecycle behavior. Compile success does not imply runtime verification.

**Evidence:** GitHub Actions run metadata and job steps queried for branch HEAD `076d78b4c6f188d775a9f398198fdfeb50ab313a` at inspection time: runs `47081963310`, `47081963236`, and `47081963208`, all IN_PROGRESS. Workflow source blobs: `.github/workflows/standalone-terra-compat.yml` `cb943260147dcd91ddddc0981f661bc7c02d61a7`; `.github/workflows/pnx-core-overlay-ci-v2.yml` `7743d82c076e629cec73d7687c9e21e8a015d6bd`; test runner `validation/run-core-tests.sh` `da738b1e26cbaa51e60f1ad6d1d3a441eaaed860`. This is a point-in-time CI status; runs may complete later. No workflow, production source, tests, or configuration was changed in this audit.


## 37. Single-world WAL growth, append admission, and compaction trigger

### 37.1 Append admission is count/state bounded, not byte-reserved

The inspected `PlacementJournal` has an explicit per-world retained-event ceiling of 450,000 events. Each public append path calls `ensureEventCapacity()` before writing its frame. At or above the ceiling, the journal synchronously calls `compact()` while holding its journal lock. If compaction returns and the retained history is still at the ceiling, the append is rejected fail-closed. A successful append then writes the frame and calls `channel.force(true)` before publishing the event to the history spool and indexes.

This prevents an indefinitely increasing event count in a healthy single journal: append cannot simply continue past the threshold. It does **not** implement a direct WAL-byte quota, filesystem free-space reservation, or byte-based compaction trigger. A single frame is capped at 64 MiB, but that per-frame maximum is not a total WAL size limit. Failed/slow compaction can stop generation rather than guarantee forward progress.

### 37.2 Per-world retained-state limits and compaction identity

The inspected constants impose these logical limits:
- placements: 25,000 records and 64 MiB total encoded placement payload;
- started anchors: 100,000 identities;
- completed anchors: 100,000 identities;
- applied chunks: 100,000 identities;
- entity UUID ownership: 100,000;
- placement-to-target index entries: 250,000;
- retained identity UTF-8 bytes: 32 MiB;
- retained events: 450,000.

The external compactor deduplicates by event identity and keeps the latest sequence for each identity, then restores sequence order. Its identity namespaces are separate for placement, started-anchor, completed-anchor, and applied-chunk records. Based on the inspected append/recovery counters, the nominal maximum number of distinct retained identities after successful compaction is at most 25,000 + 100,000 + 100,000 + 100,000 = 325,000, below the 450,000 event guard. This is a source-derived bound, not a measured runtime result; correctness depends on the append/recovery paths maintaining those counters and identity invariants.

Repeated applied-chunk acknowledgements with a changed digest can create additional WAL events for the same identity until compaction; compaction collapses those to the latest digest. Started/completed anchor and placement events are also compacted by their own identity keys. This explains why the WAL can temporarily contain more events than the compacted logical state, but it cannot grow in event count indefinitely through the normal append API.

### 37.3 Distinguish WAL, history spool, and compactor scratch limits

The following limits apply to different files and must not be conflated:
- WAL frame payload: 64 MiB per frame.
- Authoritative retained event count in `PlacementJournal`: 450,000; auto-compaction is attempted before an append beyond the ceiling.
- `JournalEventSpool`: 64 MiB per event, 5,000,000 events, and 16 GiB per spool file. These are spool-local hard limits, not a global disk quota.
- External sort run buffer: 64 MiB / 4,096 records per in-memory run buffer; merge fan-in is 2. This bounds a run-building buffer and merge concurrency, not total scratch bytes across all runs/generations.
- Checkpoint: separately bounded encoded payload (documented in Section 29); it does not truncate the WAL unless the marker-based `compact()` protocol completes.

The event spool's 5-million-event and 16-GiB ceilings are higher than the journal's 450,000 retained-event ceiling and do not provide the journal's primary admission policy. Nor do they reserve disk capacity before writing. External compaction can hold source history, identity-sort runs, intermediate merge runs, deduplicated spool, sequence-sort runs, output spool, checkpoint publication temporaries, and marker temporaries at overlapping times. Their aggregate peak is not bounded by the 64-MiB run-buffer limit.

### 37.4 Recovery and failure behavior

Recovery rejects retained history at the 450,000-event ceiling rather than silently dropping events. Append writes/forces the WAL frame before appending to the scratch history spool; if history append fails after the WAL frame is durable, the journal is poisoned and must be reopened/recovered. If index publication fails after the durable append, the journal is likewise poisoned. These are fail-closed consistency behaviors, not disk-admission controls.

A standalone `writeCheckpoint(destination)` streams the retained history but explicitly does not truncate/rotate the WAL. Only `compact()` runs the external compactor, publishes checkpoint and durable marker, truncates/forces the WAL, removes the marker, and installs the compacted history. Thus checkpoint existence alone is not proof of WAL size reduction.

### 37.5 Test evidence and remaining gap

`PlacementJournalCompactionTest` sets the private retained-event limit through reflection, fills the history spool with repeated `ChunkApplied` identities, advances the sequence, and verifies that the next append compacts to the latest applied digest plus the new anchor event; it then reopens the journal and checks recovery. `PlacementJournalRetentionLimitTest` checks selected identity and target-count boundaries. `PlacementJournalEncodingLimitTest` checks bounded encoding behavior. These are source-level test cases only; no test execution is claimed here.

**Conclusion:** the single-world journal is not an unlimited event accumulator under its normal append API. It has a 450,000-event fail-closed admission threshold with automatic compaction and per-category state limits. However, it has no explicit per-WAL byte budget or physical disk reservation; compaction scratch peak and cross-world aggregate usage remain unbounded by a global coordinator. Therefore this finding narrows the WAL-growth risk but does not close the global disk-capacity issue from Sections 35–36.


## 38. Derived single-world WAL byte ceiling from append invariants

### 38.1 Exact frame accounting

The WAL frame layout is fixed: 8-byte header (magic + payload length), encoded event payload, and 4-byte CRC32C trailer. Thus each complete frame consumes `payloadBytes + 12` bytes.

The public append API constrains the four event forms more tightly than the generic 64-MiB frame ceiling:
- **PlacementCommitted:** payloads are individually capped by `MAX_FRAME = 64 MiB`, and the aggregate retained placement payload counter is capped at 64 MiB across at most 25,000 placements. Add at most 12 frame-overhead bytes per placement.
- **AnchorStarted / AnchorCompleted:** version/type/sequence (10 bytes), a 4-byte string length, at most 256 UTF-8 bytes for world key, and two 4-byte coordinates: maximum payload 278 bytes, maximum frame 290 bytes.
- **ChunkApplied:** same identity/coordinate fields plus a 4-byte digest length and exactly 64 lowercase hexadecimal digest bytes, validated by the public append API: maximum payload 346 bytes, maximum frame 358 bytes.
- **Event count:** before each append, `ensureEventCapacity()` attempts compaction at 450,000 retained events; if compaction does not reduce the count below the limit, append is rejected. Therefore a healthy journal cannot append an event beyond the 450,000-event retained-history ceiling.

### 38.2 Conservative source-derived pre-compaction WAL estimate

Using the independently enforced category maxima and deliberately conservative event allocation:
- placement payload aggregate: 64 MiB, plus `25,000 × 12` frame overhead;
- started + completed anchor event records: at most `200,000 × 290` bytes (100,000 per category);
- remaining event slots allocated to ChunkApplied: at most `225,000 × 358` bytes (450,000 total events minus 25,000 placement and 200,000 anchor records).

This yields a conservative normal-append pre-compaction WAL upper estimate of **205,958,864 bytes (about 196.42 MiB)** for one journal. It is an arithmetic bound derived from source-level admission invariants, not a measured runtime size or an implemented byte quota. The estimate intentionally over-allocates the possible event mix; some category maxima cannot necessarily be reached simultaneously because they share identity state.

This tightens the earlier generic `450,000 × 64 MiB` theoretical multiplication: the public event encoders and category counters prevent every event from being a 64-MiB placement frame. It also means the normal append path has an indirect source-derived bound on one WAL's event data even though it has no explicit WAL-byte admission check.

### 38.3 What the estimate does not bound

The ~196.42-MiB estimate is only the complete WAL data file for one healthy journal before compaction. It does **not** include:
- an incomplete/torn final frame and its separately preserved evidence copy (up to approximately one maximum frame);
- checkpoint payload and publication temporaries (Section 29);
- source history spool, deduplicated spool, identity/sequence sort runs, merge intermediates and output spool (Sections 35 and 37);
- sharded indexes, their temporary publication files, filesystem allocation/metadata, or failed-cleanup residue;
- other worlds sharing the same physical FileStore, other processes, filesystem quotas, or container overlay limits.

A crash after durable marker publication but before WAL truncation can leave the old bounded WAL alongside the new checkpoint and marker. Startup recognizes the marker/checkpoint watermark pair and completes truncation; until then both files consume disk. A failure before marker publication leaves the old WAL authoritative and compaction fails closed. A failure after marker/rotation uncertainty poisons the journal; it does not authorize further appends.

### 38.4 Policy consequence

The design must not describe single-world WAL growth as unbounded under the normal append API. The more accurate unresolved risk is **aggregate storage admission and temporary peak capacity**: the per-journal WAL has a conservative source-derived ceiling, but the code has no global FileStore-aware reservation spanning WAL, checkpoint publication, compaction scratch, index replacement, torn-tail evidence and multiple worlds. A global coordinator remains necessary to guarantee safe concurrent operation and recovery headroom.

**Evidence scope:** `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d`; `JournalEvent.java` blob `dbd38d8ba1064d953821b01d92fda722f0a93203`; `JournalCheckpoint.java` blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`; `JournalEventSpool.java` blob `b6ac039f084c1854dd48a3b23d188b1e9142f780`; source-level append/recovery and frame accounting. No tests or runtime measurements were performed for this derivation.


## 39. Startup recovery, torn-tail evidence and interrupted-compaction overlap

### 39.1 Recovery ordering and authoritative files

The constructor obtains the exclusive WAL file lock before deleting the journal's entire `.scratch` and derived `.indexes` directories, then creates a fresh disk-backed index/history spool, replays the checkpoint, resolves any compaction marker, and finally scans the WAL. This means the old derived index files are not treated as authoritative recovery input; they are rebuilt from checkpoint + WAL. A failure during these steps aborts construction and releases initialized resources/lock through the constructor failure path.

Checkpoint replay uses `JournalCheckpoint.readEach()`: a full validation/checksum pass followed by a second replay pass, each decoding one event at a time into the journal's disk-backed projections/history. It avoids materializing a checkpoint-wide `Snapshot` list. If the checkpoint watermark is exhausted, startup fails.

If a compaction marker exists, recovery requires a checkpoint and an exact marker/checkpoint watermark match. Only then does it truncate and force the WAL, delete the marker, and force the parent directory. A missing/mismatched checkpoint fails closed and leaves the WAL untouched. This is the protocol that resolves the crash window where checkpoint + marker are durable but WAL truncation or marker deletion was interrupted.

### 39.2 Torn-tail preservation is a second disk copy before truncation

For a provably incomplete final frame, recovery first copies the exact suffix `[validEnd, oldWalSize)` into a collision-safe `.torn-<offset>[-N]` evidence file, forces the evidence file, forces the containing directory, and only then truncates/forces the original WAL. Existing evidence is never overwritten; a suffix is tried instead. If evidence creation or directory forcing fails, truncation is not reached and recovery aborts.

For a valid declared frame length up to 64 MiB, an incomplete final frame can leave at most **67,108,875 bytes** of suffix to preserve (8-byte header + 64-MiB payload + 4-byte trailer, minus at least one byte because the declared frame is incomplete). The evidence file therefore temporarily duplicates almost one maximum frame on disk. This is additional to the pre-existing WAL, checkpoint, scratch and indexes. The evidence file is not automatically deleted by normal constructor scratch cleanup: it is a sibling of the WAL, not inside `.scratch`. No retention/rotation quota for accumulated `.torn-*` evidence was found in the inspected recovery path.

The evidence copy uses a fixed 64-KiB transfer buffer, so preserving the torn suffix does not allocate a suffix-sized heap array. This is distinct from complete-frame replay.

### 39.3 Complete-frame replay memory peak

For every complete frame, recovery allocates a payload byte array of the declared length (maximum 64 MiB), reads the frame, validates CRC32C, then decodes it. Only one WAL frame is processed by the loop at a time, and recovered events are appended to the disk-backed history spool rather than retained in a Java event list.

However, a maximum-size placement frame can transiently coexist with its decoded placement object graph. The placement recovery branch then calls `encodePlacement()` again to rebuild the disk-backed placement projection, creating another bounded serialized representation (ByteArrayOutputStream backing storage followed by `toByteArray()` copy). The source-level 64-MiB frame cap therefore bounds individual encoded arrays but does not directly bound decoded object-graph expansion or the combined transient heap peak. The exact heap peak depends on record composition, array/object overhead, JDK implementation and GC timing; no numeric heap ceiling is certified by this audit.

### 39.4 Recovery failure policy and tests

Complete-frame corruption (invalid magic/length, checksum mismatch, malformed event, sequence gap or unclassified trailing bytes) fails closed and preserves the original WAL byte-for-byte; it is not treated as a recoverable torn tail. Only a provably incomplete final frame is preserved as evidence and truncated. If the torn-tail evidence filename collides, recovery retries with a numeric suffix. If no collision-free evidence name can be created, recovery fails closed.

The source-level `Stage37WalRecoveryTest` covers complete payload/CRC/magic/length/event/sequence corruption, exact torn-tail evidence, evidence-name collision, partial magic/header recovery, unrecognized trailing garbage, and replayed index consistency. `PlacementJournalPoisonedFailClosedTest` covers rejected reads/writes/checkpoint/compaction operations after the journal is poisoned. These tests were inspected but **not executed** in this mini-pass. No test in the inspected recovery test asserts a disk-full failure while writing evidence, a directory-force failure, evidence retention/cleanup quota, or multi-world concurrent recovery against one physical FileStore.

### 39.5 Capacity-policy implications

A robust global storage coordinator must reserve torn-tail evidence before copying, not after truncation; treat evidence files as retained committed data until an explicit verified retention policy removes them; and include checkpoint + marker + old WAL overlap during interrupted compaction. It must also distinguish the bounded 64-KiB evidence-copy buffer from complete-frame heap decoding, and apply a separate process-wide memory admission policy to simultaneous recovery/compaction work across worlds.

**Evidence scope:** `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d`; `Stage37WalRecoveryTest.java` blob `e56164c6b3f0168780b15fc7f2f1605483addd96`; `PlacementJournalPoisonedFailClosedTest.java` blob `8f602856fcbcc300c678ba96884569034653c735`; `JournalCheckpoint.java` blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`. Source/test inspection only; no runtime or fault-injection result is claimed.


## 40. Final bounded resource policy and Stage 1.2 acceptance

### 40.1 Complete growth inventory

The audited journal subsystem has the following independently growing or amplifying resource classes. The limits below are source facts; where a process-wide guarantee is absent, that absence is part of the finding.

| Resource class | Current source bound / growth behavior | Policy treatment |
|---|---|---|
| WAL event history | 450,000 retained events; 25,000 placements / 64 MiB aggregate placement payload; 100,000 started anchors; 100,000 completed anchors; 100,000 applied chunks; 100,000 entity owners; 250,000 target links; 32 MiB retained identity bytes. Source-derived healthy single-WAL pre-compaction estimate ~196.42 MiB. | Preserve all logical ceilings; reject new state fail-closed; never evict committed identities. Reserve WAL frame bytes before durable append. |
| Derived shard index | Six families; source-derived complete root ~201.44 MiB; one replacement shard up to 80 MiB; existing 64 GiB limit is per root. TreeMap, encoded file, decoded values and output copies can coexist. | Per-root committed cap 320 MiB; process-wide committed journal quota; incremental bounded/streamed shard publication; one heavy shard materialization at a time until profiled. |
| History spool | Up to 5,000,000 events, 16 GiB per spool, 64 MiB per event; append temporarily serializes the event. | Count every spool and temporary in global maintenance reservation; never treat 16 GiB as a practical world budget. |
| External compactor | Up to 16,384 event references / 64 MiB encoded run, merge fan-in 2, up to 5,000,000 internal events; multiple identity/sequence runs, dedup and output spool coexist. Source-derived phase peak ~1.06 GiB. | One process-wide large maintenance operation; reserve 1.5 GiB scratch/publication envelope before starting; keep authoritative WAL/checkpoint until commit protocol completes. |
| Checkpoint | 5,000,000 event guard; 256 MiB encoded payload cap; payload temp and final publication temp coexist (~512 MiB) while old checkpoint/WAL remain. Valid current retained state has a conservative source-derived payload estimate ~203.83 MiB. | Include both temporaries and old destination in the maintenance reservation; publish atomically; marker must match checkpoint watermark before WAL truncation. |
| Torn-tail evidence | One incomplete final frame can preserve up to 67,108,875 bytes; sibling evidence files are outside scratch cleanup and can accumulate without a source-level total cap. | Count as retained authoritative data; reserve before copy; never silently delete; archive and prune only after verified external copy and operator approval. |
| Transient heap | Placement object graphs, cloned intent arrays, WAL payload, spool serialization, shard TreeMap + encoded bytes + output copy, checkpoint materialization APIs, compactor event buffers/readers; encoded-byte limits do not bound object overhead. | Use explicit process-wide weighted admission; only streaming checkpoint APIs on production paths; disable whole-history materializers on hot paths; no multi-world concurrency claim before target-JVM calibration. |
| Concurrent worlds | Independent WAL locks and per-instance limits; no process-wide FileStore or heap coordinator in audited path. | One process-wide maintenance permit; one heavy shard read/write permit initially; all journals share disk and heap budgets; no supported world-count claim until measured. |
| Cleanup residue | Scratch/index cleanup is fail-fast; failed deletion may leave bytes; torn evidence intentionally survives. | Failed deletion keeps reservation charged as leaked bytes until startup reconciliation or verified removal. |

### 40.2 Adopted storage admission profile (design baseline)

The operator-reported storage envelope is 15 GB initially, expandable up to 100 GB. The policy below is an explicit design baseline for implementation in mini-stage 1.3; it is not represented as an already-enforced runtime quota.

Define, per physical filesystem:
- C: filesystem capacity visible to the server process;
- F: current usable free bytes from the same FileStore/quota view used for the journal paths;
- R = max(2 GiB, 20% × C): non-journal filesystem safety reserve;
- S = 1.5 GiB: one large maintenance/publication reservation, based on the ~1.06 GiB compaction phase plus margin and exceeding the ~855 MiB checkpoint-publication phase;
- J = min(20% × C, max(0, F − R − S)): maximum committed journal bytes across all worlds/dimensions on that filesystem.

Rules:
1. WAL, checkpoints, all six index families, torn-tail evidence, abandoned temporary files and committed recovery artifacts count against J.
2. Active scratch/publication reservations count against S; the coordinator must reserve the full peak before starting a maintenance phase. Reservations are keyed by physical FileStore identity, not merely lexical path, so aliases/mount points cannot each claim the same free bytes.
3. The 320 MiB per-root index cap is a defensive sub-limit within J; it exceeds the source-derived ~201.44 MiB valid index root plus one 80 MiB replacement shard, but does not replace the global cap.
4. Only one large recovery/compaction/rebuild may hold the 1.5 GiB maintenance permit process-wide initially. A second request waits or fails admission before creating scratch. Append/index operations also require bounded per-operation reservations and a process-wide heavy-operation permit.
5. The coordinator reconciles actual files at startup and after uncertain publication/cleanup. It releases a reservation only after a temporary file is confirmed deleted or atomically committed into a counted durable class. Failed deletion remains charged as leaked allocation.
6. If FileStore identity, quota/free-space query, path ownership or reconciliation is unavailable/ambiguous, admission fails closed. Never fall back to a per-world local quota as if it were global.
7. At 15 GB nominal capacity, the 20% journal ceiling is at most 3 GB and the 20% safety reserve is at least 3 GB; at 100 GB, the corresponding ceilings are 20 GB and 20 GB. Actual J is lower whenever observed usable free space requires it. These are policy ceilings, not promises of available capacity or a world-count guarantee.
8. Torn-tail evidence is never auto-pruned. When evidence retention would exceed J, recovery refuses to truncate the WAL and reports the admission failure; archival plus explicit approval is required before pruning.

The existing 64 GiB per-root index quota must not remain the effective operational limit: it can exceed the initial 15 GB server allocation and is unrelated to the 100 GB operator ceiling.

### 40.3 Adopted process-memory admission profile

A numeric heap quota cannot be responsibly inferred from the reported 4 GiB container RAM allocation: the JVM Xmx, direct-memory cap, actual cgroup limit, baseline PNX/Terra heap and object-graph expansion are not known. The policy therefore uses a two-part gate:

1. At startup, read the effective JVM maximum heap and container memory limit; reserve a configurable non-journal floor for PNX/Terra/plugin live-set, direct/native memory, thread stacks and GC headroom. The journal budget is the remaining measured heap allowance, not a fixed fraction of container RAM.
2. Each journal operation obtains a weighted reservation before allocating/decoding/serializing. Weight includes encoded bytes, intent counts, estimated object/array overhead calibrated on the exact target JDK, decoded shard map weight, and simultaneous output copies. Reject or defer before allocation when the reservation cannot be acquired.
3. Until calibrated weights exist, permit at most one large maintenance/recovery task and one heavy shard materialization process-wide; do not claim a safe multi-world concurrency count. Do not run events(), checkpointSnapshot(), JournalCheckpoint.read(), unbounded incompleteAnchors() or large placementsFor() materializations on production hot paths; use streaming projections.
4. Preserve hard per-journal count/encoded-byte ceilings. A serialized byte limit is never accepted as a proxy for Java object-graph memory.
5. On unknown heap/cgroup values, failed reconciliation or exhausted reservation, stop new journal work fail-closed; do not evict committed identities to make room.

This is a complete admission design with explicit unknowns and fail-closed behavior. It deliberately does not invent an Xmx, heap high-water mark, safe world count or measured peak.

### 40.4 Lifecycle, retention and failure-order rules

| Phase | Required reservation/accounting | Commit/release condition | Failure behavior |
|---|---|---|---|
| New journal/open/recovery | WAL/checkpoint/evidence/index rebuild committed bytes; one recovery permit; bounded replay heap | Reconcile all files and rebuild derived indexes successfully | Keep authoritative WAL/checkpoint/evidence; release lock/resources; refuse open |
| Append | WAL frame + history spool + projected shard replacement headroom + weighted heap | WAL force and all required derived publications succeed; convert reservations to committed bytes | If WAL not durable, rollback; if post-WAL publication fails, poison journal and recover from authoritative WAL; keep leaked temp charge |
| Checkpoint | Both checkpoint temporaries + existing checkpoint/WAL + heap weight | Atomic replacement and directory force succeed | Keep old checkpoint and WAL; remove temps only with verified deletion |
| Compaction | 1.5 GiB maintenance permit, source history, runs, dedup/output spool, checkpoint pair, old WAL/checkpoint, weighted heap | Durable checkpoint + matching marker, WAL truncate/force, marker deletion and directory force | Before marker: old WAL remains authoritative. After marker: recovery validates watermark and completes rotation. Ambiguous publication poisons/fails closed |
| Torn-tail recovery | Up to one maximum-frame evidence reservation before copy | Evidence file and directory entry forced; only then truncate/force WAL | If reserve/copy/force fails, do not truncate; retain original WAL |
| Cleanup | Existing reservation remains charged while paths exist | File absence verified and filesystem accounting reconciled | Cleanup failure remains a visible charged leak; no optimistic release |
| Retention/archive | Evidence counted as committed authoritative bytes | Verified external archive plus explicit operator approval | No automatic TTL/LRU deletion of committed identity/evidence |

Compaction is the only supported retention mechanism for journal identities: it deduplicates by stable identity and retains the latest sequence/digest. It is not permission to discard committed placements or anchor state. No TTL/LRU eviction is permitted for authoritative records.

### 40.5 Source and test justification

The policy is grounded in the following audited source blobs:
- PlacementJournal.java — 4f515a66a63ef7eb93ed038491ed271472614b2d;
- JournalShardedIndex.java — b3c08541e19036070a79efebf0d217b4097a164a;
- JournalEventSpool.java — b6ac039f084c1854dd48a3b23d188b1e9142f780;
- JournalEventExternalCompactor.java — 28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956;
- JournalCheckpoint.java — 23bd52ad6ce3bc28630ec0bb50fbf16359a0c101;
- PnxGenerationJournalRuntime.java — 15070c978e087cfbd54812c9fce787f1cf1c6daf.

Existing source-level tests reviewed: JournalCheckpointTest, JournalShardedIndexTest, PlacementJournalCompactionTest, PlacementJournalEncodingLimitTest, PlacementJournalPoisonedFailClosedTest, PlacementJournalRetentionLimitTest, Stage37WalRecoveryTest and PnxGenerationJournalRuntimeLifecycleTest. Their assertions cover checkpoint integrity/streaming, shard persistence and corruption, compaction and interrupted marker recovery, logical limits, torn-tail preservation, corruption fail-closed behavior and lifecycle close/reopen semantics. The active branch's generic runner excludes runtime/Pnx-specific integration classes, and its CI wiring does not run the runner. Test sources were inspected; no TESTS PASSED claim is made.

### 40.6 Stage 1.2 acceptance matrix and boundary

| Stage 1.2 criterion | Evidence | Decision |
|---|---|---|
| Find all major growing in-memory and disk-backed structures | Sections 2–4, 17–24, 31–39 and inventory in 40.1 | COMPLETE — SOURCE-AUDITED |
| Establish per-journal hard bounds and source-derived envelopes | Sections 3, 9–11, 16, 18, 20, 37–39 | COMPLETE — SOURCE-BOUNDED |
| Define bounded global storage policy across worlds and FileStore aliases | Adopted R/S/J model and admission rules in 40.2 | COMPLETE — DESIGNED; implementation assigned to 1.3 |
| Define memory admission and distinguish encoded bytes from heap object graphs | Sections 21–24 and 40.3 | COMPLETE — DESIGNED; calibration/implementation assigned to 1.3/1.4 |
| Define checkpoint, compaction, retention, torn-tail and cleanup lifecycle | Sections 29, 32–34, 37–39 and 40.4 | COMPLETE — SOURCE-AUDITED + POLICY-DEFINED |
| Justify policy against existing tests and identify gaps | Section 30 and test/source mapping in 40.5 | COMPLETE — TEST-SOURCES-REVIEWED; execution assigned to 1.4 |
| Preserve truthful evidence levels | No build/test/runtime result inferred from source inspection | COMPLETE |

**Final decision:** Mini-stage 1.2 CERTIFIED for its defined scope: source inventory, bounded policy design and evidence mapping are complete. This does not mean the global coordinator or weighted heap admission is implemented, measured or runtime verified. Those are stabilization work for mini-stage 1.3 and executable regression work for 1.4; full component integration build remains 1.5. No Stage 1.3 work is started by this document.

**Explicit non-claims:** BUILD PASSED — not established here; TESTS PASSED — not established; RUNTIME VERIFIED — not established. The 1.5 GiB maintenance reservation, R/S/J formulas and 320 MiB per-root cap are adopted design defaults to be implemented and calibrated, not currently enforced runtime values.


## 40.7 Stage 1.3 implementation erratum — stable total J quota semantics

**Recorded:** 2026-12-03T15:56:02.037Z (UTC), during implementation of mini-stage 1.3.

Section 40.2 describes J as a maximum *total committed journal* budget, while defining F as current usable free space. Since F already reflects the bytes occupied by committed journal files, the expression `F − R − S` alone is not a stable total-journal ceiling. The implementation must account for already committed journal bytes explicitly.

Let:
- C = FileStore capacity;
- F = current usable free bytes from that same FileStore/quota view;
- Jc = complete committed journal-owned bytes already occupying that FileStore;
- R = max(2 GiB, 20% × C);
- S = 1.5 GiB reserved maintenance/publication headroom.

The corrected total committed journal ceiling is:

```text
Jmax = min(20% × C, max(0, F + Jc − R − S))
```

This follows from non-journal allocated bytes = C − F − Jc, then subtracting R and S from the space otherwise available to journal data. It remains stable as journal bytes move from free space into committed files, provided Jc is complete and reconciled.

For each new committed-file reservation:

```text
projectedCommitted = Jc + activeCommittedReservations + requestedCommittedBytes
admit only if projectedCommitted <= Jmax
```

The physical free-space check remains separate and must ensure that active transient reservations, active maintenance reservations and the requested write cannot consume R. The S maintenance envelope is not a committed J byte class and must not be double-counted as a committed reservation. A failed cleanup that leaves a file behind converts its reserved bytes into retained/committed accounting only after the remaining file state is verified.

**Completeness requirement:** Jc must include all journal-owned data on the physical FileStore across all worlds/dimensions, including data belonging to worlds whose WAL is not currently open. A map containing only currently opened WAL snapshots is not sufficient evidence of a global quota. If complete inventory discovery, FileStore identity, or reconciliation is unavailable, the global admission decision must fail closed; no positive global J capacity may be claimed.

This erratum clarifies the total-vs-incremental quota semantics required for implementation. It does not claim that global J admission is implemented, measured, tested or runtime verified. Stage 1.3 remains responsible for implementation; Stage 1.4 for executable regression/fault-injection; Stage 1.5 for the full integration build.

## 40.8 Stage 1.3 implementation erratum — weighted heap admission defaults and calibration boundary

**Recorded:** 2026-12-03T17:17:18.853Z (UTC), during implementation of mini-stage 1.3.

The process-wide heap admission implementation is introduced in `JournalHeapBudget.java`. It reads `Runtime.maxMemory()` and current heap use, then reads Linux cgroup v2 `memory.max/memory.current` or v1 `memory.limit_in_bytes/memory.usage_in_bytes`. A missing/partial/malformed container-memory interface fails closed; an explicitly unlimited cgroup limit is treated as unlimited while the JVM maximum heap remains binding. The non-journal free-memory floor is configurable with `-Dpnxterra.journal.heap.nonJournalFloorBytes`; absent an override, the provisional default is `max(256 MiB, maxHeap / 3)`. The only heap-only fallback is `-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true`, set exclusively by `validation/run-core-tests.sh` for CI hosts that expose no cgroup memory files; this property must never be set in server deployments.

The first source-derived weighted reservations are:

| Operation | Reservation | Basis |
|---|---:|---|
| Process-wide maintenance/recovery | 1,060 MiB | Existing source-derived external-compactor phase peak (~1.06 GiB); covers the single large maintenance/recovery permit |
| Heavy shard materialization/publication | 320 MiB | Existing complete shard-root encoded cap, with decoded map/value and output-copy envelope; one outermost shard operation at a time |
| Placement serialization + preflight + WAL append | 3 × 64 MiB + 64 KiB | Maximum encoded placement frame plus bounded ByteArrayOutputStream growth, final copy and transient field copies |
| Event-spool serialization | 3 × exact counted encoded event size + 64 KiB | A 2 MiB bounded estimate guard precedes counting; weighted reservation precedes actual byte-array serialization |

These are conservative implementation envelopes, not measured object-layout values. The one-third default floor is a configurable starting reserve, not a measured PNX/Terra live-set. No Xmx, cgroup limit, direct-memory cap, target-JDK object-size multiplier or safe world-count is inferred from the nominal 4 GiB server allocation. The exact Java 21/Pterodactyl profile, native/direct memory, GC behavior and phase peak measurements remain mandatory Stage 10 acceptance evidence. If the measured runtime cannot grant a reservation, the operation fails/defer before its guarded allocation; no fallback to unweighted execution is permitted.

This addendum records implementation defaults only. It does not certify heap calibration, runtime safety, or a supported multi-world concurrency count.
