# Stage 51 — Disk-backed sharded journal indexes

Status: design specification; implementation and runtime certification are NOT complete.
Date: 2026-12-01
Target branch: R16

## 1. Motivation and non-goals

The current `PlacementJournal` has hard in-memory ceilings for placements, target-index entries, anchors, applied-chunk acknowledgements, entity UUID owners and retained events. These limits correctly fail closed instead of evicting committed identities, but they prevent an effectively endless world from continuing indefinitely.

Stage 51 replaces the unbounded-growth *resident indexes* with disk-backed, partitioned indexes and a bounded cache. It must not weaken WAL durability, idempotency, deterministic projection, or fail-closed recovery.

This stage does not claim infinite storage. Disk capacity, file count, index fan-out, corruption recovery and operational quotas remain finite and must have explicit limits and diagnostics.

## 2. Authority model

1. The existing versioned WAL/checkpoint protocol remains the durable authority for placement and lifecycle facts.
2. Shard files are materialized indexes/projections, never an independent authority.
3. A shard can be discarded and rebuilt only when the WAL/checkpoint contains enough authoritative information to reconstruct it.
4. No committed placement, anchor lifecycle identity, applied-chunk digest or entity UUID ownership may be forgotten merely to satisfy a cache or quota.
5. Any corruption that cannot be proven to be a disposable derived-index failure must stop writes and fail closed.

The implementation must document exactly which data is authoritative and which is rebuildable. It must not call a cache eviction a retention or compaction operation.

## 3. Partition keys and index families

Use a versioned canonical partition key derived from the validated world key and signed chunk coordinates. Encoding must be length-prefixed or otherwise unambiguous; do not concatenate unescaped strings with delimiters.

At minimum, provide disk-backed lookup for:

- target chunk -> placement stable IDs and durable placement references;
- placement stable ID -> canonical placement record/reference;
- world + anchor -> started/completed lifecycle and sequence;
- world + target chunk -> applied digest and sequence;
- entity UUID -> owning placement stable ID.

The target-chunk partition is the primary locality boundary for generation. The global placement identity and UUID ownership indexes may use a separate deterministic hash partition so lookups do not require scanning all target shards.

A single placement may address up to the currently enforced 256 target chunks. Publication must not expose only a subset of its target references as committed.

## 4. Durable publication protocol

The implementation must define and test a crash-safe sequence. Required properties:

1. Validate all records, quotas, target partitions and UUID ownership conflicts before durable publication.
2. Append and force the canonical WAL event(s) before reporting success.
3. Publish derived shard updates with a generation/watermark that identifies the exact WAL prefix represented.
4. Use temporary files, checksums, atomic same-directory replacement and directory durability where supported.
5. On restart, compare shard watermarks with the authoritative checkpoint/WAL watermark. Rebuild stale or missing derived shards; reject impossible future watermarks, conflicting generations and malformed metadata.
6. If a placement spans multiple shards, recovery must expose either the complete committed placement or a rebuildable incomplete derived projection. It must never treat a partially written shard set as proof that the placement itself was only partially committed.
7. Compaction may advance the checkpoint/WAL boundary only after all authoritative state needed to rebuild indexes is durably represented. Existing checkpoint and compaction marker crash windows must remain safe.

Do not truncate WAL history based solely on a shard's presence or filename. Require a validated manifest and verified shard content/watermarks.

## 5. Streaming checkpoint and journal history

The current implementation also retains a global `events` list and materializes `List.copyOf(events)` for checkpoint snapshots. Moving only the lookup maps to disk would therefore leave a major heap-growth path unchanged.

Stage 51 must address this explicitly:

- Replace whole-history checkpoint snapshots with a streaming, bounded-buffer encoder/decoder and a versioned paged/sectioned checkpoint format.
- Preserve the full sequence watermark independently of the retained event pages; sequence gaps created by compaction remain valid and must not be renumbered.
- Keep checkpoint validation fail-closed while validating counts, lengths, checksums and ordering incrementally before making a new checkpoint authoritative.
- Do not require loading every placement record or every shard into heap during startup. Recovery must stream through bounded buffers and load only the active partition/cache window.
- Compaction must not build a full in-memory `Map<Object, JournalEvent>`. Use an external sort/merge or partition-local rewrite with bounded memory and deterministic output.
- Define crash-safe publication for multi-file checkpoint generations: write all pages, force them, publish a checksummed manifest last, then advance the compaction marker/WAL boundary.
- Retain compatibility with the current checkpoint reader and WAL v1–v4. Migration must be streaming and must not mutate the source checkpoint/WAL until the new generation is verified.

The acceptance suite must include histories substantially larger than the configured heap budget and assert bounded peak resident memory during open, replay, checkpoint, compaction and rebuild.

## 5. Bounded resident cache

- Cache only a configurable, bounded number of shard partitions and bounded decoded bytes.
- Cache eviction may discard clean in-memory copies only; it must not delete disk records or authoritative identities.
- Dirty shard publication must complete before a cache entry is considered clean/evictable.
- Concurrent loads of the same shard must be coalesced or serialized.
- Concurrent updates to one shard must have deterministic ordering and must not lose a newer WAL sequence.
- A cache miss or disk read failure must never trigger force-loading of a Minecraft chunk.
- Expose cache hits/misses, resident shard count/bytes, load and rebuild latency, shard watermark lag, disk bytes and quota headroom.

## 6. Compatibility and migration

- Continue reading existing WAL event versions 1–4 and existing checkpoint schema.
- Introduce an explicit, versioned shard-manifest and shard-file schema; never infer schema from filename.
- Existing installations without a shard manifest must enter a controlled bootstrap path that builds indexes from the verified checkpoint and WAL before enabling writes.
- Migration must be restartable and idempotent. A crash during bootstrap must not modify or invalidate the source WAL/checkpoint.
- Keep the current bounded in-memory implementation available until disk-backed index verification completes; do not silently switch production behavior based only on the presence of files.

## 7. Capacity and corruption policy

- Define maximum shard file size, partition count, per-placement fan-out, cache bytes, rebuild work per startup, total disk quota and free-space safety margin.
- Disk-full, permission, checksum, schema and atomic-move failures must stop the affected write path fail-closed.
- No TTL/LRU deletion of authoritative placement, anchor, applied-digest or UUID ownership data.
- Any future archival or partition retirement requires a separately specified proof that the durable replacement is complete and that replay/idempotency guarantees remain intact.
- A quota breach must produce an actionable diagnostic and pause generation rather than silently dropping records.

## 8. Required regression and fault-injection tests

1. Create placements spanning 1 and 256 target chunks; verify every target lookup before and after restart.
2. Reject a 257-target placement before WAL publication.
3. Restart after WAL force but before any derived shard update; rebuild and expose the complete placement.
4. Inject failure after each temporary-file write, force, rename and directory-force boundary.
5. Crash during multi-shard publication and prove recovery is complete and deterministic.
6. Corrupt, truncate, remove and replace shard files; rebuild only when authoritative WAL/checkpoint evidence is sufficient.
7. Reject a shard with a future watermark or mismatched generation.
8. Verify UUID ownership collision detection across different hash partitions and after restart.
9. Verify anchor-started/completed idempotency and applied-digest lookup after shard eviction/reload.
10. Verify checkpoint + compaction + shard-manifest recovery across every crash boundary.
11. Run concurrent readers/writers against the same and different shards; assert no lost updates and stable projection order.
12. Exercise disk-full and quota exhaustion; assert fail-closed behavior and unchanged authoritative state.
13. Run a large synthetic world workload and measure bounded heap, startup rebuild time, cache churn and disk growth.
14. Verify WAL v1–v4 and pre-shard checkpoint fixtures migrate without changing stable placement IDs or digests.

## 9. Acceptance gates

- Java 21 compile with `-Xlint:all -Werror`.
- All existing core regression suites and adapter contracts pass.
- New shard/index tests and deterministic fault-injection matrix pass.
- Exact pinned PNX, Terra 6.6.1 and PNX-Terra source integration builds and packages.
- Repeated restart/replay tests prove idempotency and no lost committed placement.
- A live PNX test proves cross-chunk generation and persistence with the disk-backed index enabled.
- Heap and disk quotas are measured under a documented synthetic workload.
- Stage 50 runtime smoke and default-world TerraGenerator attachment remain separate release gates.

Until every required gate passes, Stage 51 is design-only and production release remains BLOCKED.
