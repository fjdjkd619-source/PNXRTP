# Stage 3 adoption review — durable cross-chunk placement journal

Date: 2026-12-01  
Branch: R16  
Historical source: `history/original-archives/PNX-Terra-cross-chunk-stage3.zip`

## Decision

The archived Stage 3 implementation is **not copied as a second journal**. Its durable-journal responsibilities have been carried forward into the current R16 architecture and superseded by the later Stage 16–48 implementation. Maintaining both journals would create two independent authorities for the same placement and target-chunk state.

## Requirement-to-R16 mapping

| Archived Stage 3 requirement | Current R16 implementation | Result |
|---|---|---|
| Stable placement identity | `journal/PlacementKey`: world key (including dimension namespace), seed, source anchor, feature/structure IDs, absolute origin, rotation, per-anchor placement ordinal | Adopted and extended |
| Nested-call uniqueness | Terra nested scopes merge into the root placement; the root receives a deterministic per-anchor ordinal from `CrossChunkDependencyScheduler` | Replaced by root-savepoint identity; nested path is not a separate durable key |
| Absolute block/layer operations | `BlockWrite` and `PlacementRecord`, with canonical PNX block-state payloads and layer 0/1 | Adopted and extended |
| Durable append before visibility | `PlacementJournal` CRC32C WAL, fsync-before-publication, process file lock, idempotency and fail-closed corruption handling | Adopted and strengthened |
| Per-target-chunk lookup | `placementsByTarget` index and `placementsFor(target)` | Adopted |
| Stable conflict winner independent of arrival order | `PlacementProjection` and Stage 33 determinism contract | Adopted with a deliberately simpler policy |
| Torn-tail recovery and restart replay | WAL recovery, Stage 37 recovery contracts, checkpoint/compaction and retention regression suites | Adopted and extended |

## Identity hardening added in this pass

The current `PlacementKey.stableId()` uses U+001F as a field separator to preserve existing durable identity values. Unlike the archived Stage 3 length-prefixed key, the delimiter representation is only unambiguous if free-form identity strings cannot contain that separator.

- Reject U+001F in `worldKey`, `featureId` and `structureId` before hashing.
- Reject negative `placementOrdinal`; the scheduler issues non-negative ordinals and replay starts the anchor sequence from zero.
- Keep the existing stable-ID encoding unchanged for all valid historical keys. This avoids silently changing existing WAL/checkpoint identity values and target digests.
- Add regression cases for the separator in each string field, negative ordinals and repeatable stable IDs.

## Deliberate semantic difference from the archived Stage 3 prototype

The archived `CrossChunkOperation` carried `priority` and `ALLOW / PRIORITY / EXCLUSIVE / REPLACEABLE_ONLY` policies. The current R16 journal stores canonical `BlockWrite` records and resolves cross-placement conflicts by stable placement identity (lowest stable ID wins), while preserving last-write-wins order inside one placement.

This is an intentional later contract, already covered by `Stage33ProjectionDeterminismTest`. The old `REPLACEABLE_ONLY` rule is **not** silently reintroduced: doing so safely requires a declared policy source in Terra placement metadata and a stable pre-placement terrain snapshot at the PNX application boundary. Reading the live, partially modified chunk would make the result order-dependent.

## Validation results

- Core Java regression/contract workflow: [run 46578771879](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46578771879) — SUCCESS. All 26 platform-neutral suites and PNX delegate, BlockEntity, runtime and entity-spawn contract suites passed; Stage33ProjectionDeterminismTest includes the new identity boundary checks.
- Full Gradle compile/package: [run 46578771904](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46578771904) — SUCCESS on source/test commit `019a735d4abbb0793bc15e4c46c950e84b917d50`. Artifact `pnx-terra-r16-jars`: 108,997,875 bytes, SHA-256 `e6d100b9597d5882b509d88175e6955db232a8311fa5207c038a09d75dcea460`. The build excludes Gradle tests (`-x test`); Java tests are run by the separate workflow.
- Stage 1–47 exact pinned patch validation: [run 46578772085](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46578772085) — SUCCESS. The full build applies Stage 1–48, ConfigPack migration, generated bounds and canonical checkpoint parity.
- Relevant current contracts: Stage 16 journal, Stage 17 dependency scheduler, Stage 19 restart replay, Stage 33 projection determinism, Stage 37 WAL recovery, checkpoint/compaction/retention limits.
- The standalone archived `JournalSmokeTest` is historical evidence only; it is not treated as validation of the current code.

## Limits

This pass certifies source-level adoption and regression coverage only. It does not certify live PNX world generation, first-publication order independence on a running server, chunk lighting/heightmap behavior, or production deployment. The Stage 3 journal core is integrated into the later architecture; the original prototype's policy enum remains an explicit compatibility difference.
