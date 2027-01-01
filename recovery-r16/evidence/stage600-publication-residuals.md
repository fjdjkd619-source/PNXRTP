# Stage600: actual uninstrumented publication residuals (read-only analysis)

Native cloud two-client co-travel, no Nexuz, no release. Artifacts [seed999](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/53054947257/artifacts/18366203496), [seed20261228](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/53054947257/artifacts/18366754703). Exact pair summary archived in stage600-602-first-results.json.

## Motion-only samples

| Seed | Queue | Near samples | ready=sent | NEEDS_LIGHTING holes | LIGHTING | POPULATING | COMPLETE | NEEDS_COMPLETION |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 999 | default |115|109|148|40|29|16|0|
| 999 | 4 |115|115|134|36|26|6|0|
| 20261228 | default |115|111|118|38|8|10|2|
| 20261228 | 4 |115|111|122|16|18|8|0|

Stage599 seed999 off had 234 COMPLETE holes (206 fast); run-dependent, not dominant in Stage600. Native neighbor/lighting remains primary in these repeat samples. Native readiness pending max default 5/9 vs queue4 1/5. No universal bottleneck claim.

Existing P121_LEVEL_EXECUTION actual logs, motion interval first-to-last flying=true, sampled with bias toward long queue ages (>=250ms):

| Seed | Default queue median/p95 ms | n | Run median/p95 ms | Persist sampled median pre/native save/ACK ms | n |
|---|---:|---:|---:|---:|---:|
|999|504/1332|86|61/173|46/1.3/54|4|
|20261228|646/3465|128|39/190|39/3.4/26|5|

All-phase default queue age med/p95/max 457/1132/1552ms (n132) and 502/3450/3764ms (n177), queue-depth p95 17 for seed20261228. Queue4 median/p95 292/657 and309/965ms but fast throughput regressed on both seeds; do not select.

## Source and correctness boundaries

Actual transformed executor recovery-r16/candidates/stage360-completion-dispatch/PnxLevelExecutor.java: one FIFO, BATCH=4, 2ms deadline, one reschedule per tick, shared prepare/mutation and publication. TerraGenerator.afterChunkStorageComplete→PnxCrossChunkFinalizer.publishAfterStorageComplete claims runtime schedule, then queues exact persistTarget Runnable onto PnxLevelExecutor.forLevel(level). Native PnxChunkHandle.applyPhysicsIntents includes six-neighbor updateAround and entity/block-entity confirmations: reordering unrelated-target publication vs native mutation or neighboring publication is unsafe without disjoint/effect-free proof. Increasing per-tick drain likely harms TPS given current task durations.

ChunkFinalizationCoordinator.persist recomputes placementDigestFor before native save; PlacementJournal.appendChunkApplied recomputes under journal lock before durable frame. Stage482 only retains a bounded scratch lease within each digest, not a result cache. No proven immutable authoritative per-target mutation/version token spanning save; append/group commit can add new target placements, compaction can remap stable history locators. Do not remove integrity checks, reuse digest speculatively, or alter native save/ACK ownership. Stage601 corrected trace will establish whether publication queue/digest/ACK is actionable. No Stage603 speculative patch.
