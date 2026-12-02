# PNX–Terra Stage 1–50 status — R16, 2026-12-01

**Current validated source/test checkpoint:** `019a735d4abbb0793bc15e4c46c950e84b917d50`. **R15 remains unchanged:** `49f97af9611b2759faa83cf43407092a4b5ae330`. Earlier audit snapshots below are historical.

## Current WAL corrective follow-up — 2026-12-01

The earlier audit and build records below are historical checkpoints, not evidence for the latest WAL corrective source set.

- Corrected R16 source/test commit 019a735d4abbb0793bc15e4c46c950e84b917d50 passed full compile/package: [run 46578771904](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46578771904). Terra 6.6.1, PowerNukkitX and PNX-Terra JARs were collected; Gradle tests were excluded with -x test. Artifact pnx-terra-r16-jars: 108,997,875 bytes; SHA-256 e6d100b9597d5882b509d88175e6955db232a8311fa5207c038a09d75dcea460.
- Stage 1–47 exact pinned patch validation succeeded: [run 46578772085](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46578772085). The full build applied Stage 1–48, migrated ConfigPack, generated bounds and byte-compared canonical JournalCheckpoint.
- A deeper WAL audit then found two defects: compaction checkpointed the un-compacted event list before reducing in-memory history, and identity world keys could be up to 1 MiB despite count-based quotas.
- The corrective source set now compacts a canonical event snapshot before checkpoint publication, preserves the watermark and marker/truncate crash protocol, validates UTF-8 world keys at 256 bytes, and caps aggregate anchor/applied identity bytes at 32 MiB.
- New regression coverage exercises the 450,000-event compaction/restart boundary, post-checkpoint WAL replay, UTF-8 world-key boundaries, identity-byte fail-closed behavior, and the 256-target-chunk boundary.
- Stage 1–48 installation now copies and byte-compares the canonical JournalCheckpoint.java as well as PlacementJournal.java and PlacementRecord.java, so the strict world-key bound is present in the actual adapter build.
- The R16 core Java regression/contract workflow passed on the same source/test commit: [run 46578771879](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46578771879). All 26 platform-neutral suites and PNX delegate, BlockEntity, runtime and entity-spawn contract checks passed. The new Stage 3 identity-boundary cases are included in Stage33ProjectionDeterminismTest. The full Gradle workflow still excludes tests.

**Still blocked:** live PNX server generation, default-world TerraGenerator attachment, save/restart/replay/soak certification, and the complete medieval-fantasy content catalogue. Do not deploy.

## R16 validation result

**Audit items 1–3: PASS within source/API/config scope.**

- Core Java 21 validation: [run 46536034230](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46536034230) — SUCCESS.
- Stage 1–47 exact pinned patch validation: [run 46536034220](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46536034220) — SUCCESS.
- Stage 1–48 exact pinned patch chain, ConfigPack inventory/bounds generation and Stage 50 static acceptance: [run 46536034166](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46536034166) — SUCCESS.
- R16 audit report: [R16-AUDIT-2026-12-01.md](validation/R16-AUDIT-2026-12-01.md).

## Verified inventory and tests

- Fantasy manifest v0.9.21: 13 feature roots, 13 structure scripts and 12 biome definitions.
- Pinned upstream ConfigPack: 235 unique feature roots; 118 statically bounded profiles, 117 finite runtime-bounded profiles, 24 YAML static profiles and 0 deny-all profiles.
- Block audit: 602 literal states; 0 block identifier mismatches; 0 unmatched PNX property variants; 0 unknown dynamic block identifiers; 0 unresolved dynamic block expressions in the fantasy overlay.
- The inherited upstream ConfigPack still has 206 dynamic block expressions not statically resolved by this analyzer. These are covered by finite runtime-bounded profiles; those profiles are not static proofs.
- 25 Java 21 core regression suites and the PNX delegate, BlockEntity, runtime, entity-spawn and Stage 35/36 API contract suites passed.
- Stage 50 also passed 21 TerraScript interval tests and 4 Sponge schematic tests.
- Input validation: 31 YAML, 2 JSON, 8 Python, 1 XML; 26 shell scripts passed `bash -n`; all 36 patch files parsed.
- Stage 1–48 applied to clean pinned PNX, Terra 6.6.1 and PNX-Terra adapter checkouts.

## Known release blockers

**Production release gate: BLOCKED. Do not deploy.**

1. No live PNX server certification: default-world TerraGenerator attachment, generated block/biome/structure checks, save/reload, restart/replay, cross-chunk persistence, BlockEntity/entity behavior, water/layers, physics, lighting and long-soak tests remain unverified.
3. Stage 49 remains a partial content slice: 13 custom feature/structure roots and 12 biome definitions are not the complete medieval/fantasy master catalogue.
4. 117 roots use finite runtime-bounded profiles rather than static interval proofs.
5. WAL authoritative indexes now have count and payload ceilings, target fan-out is capped, and anchor/applied world-key identity memory is bounded. This is a fail-closed per-shard capacity ceiling, not unlimited world capacity; a disk-backed sharded index is still required for effectively endless-world retention.
6. The 206 inherited upstream dynamic block expressions are not statically resolved, although their identifiers are known and roots are guarded by finite runtime bounds.

The R16 source/API/config audit does not certify the live runtime or production release.

## Historical audit notes

**Integration gate: BLOCKED for production. Do not deploy.** Stage 1–42 applies to the clean pinned PNX, Terra 6.6.1 and adapter checkouts. Stage 43 adds a versioned, integrity-checked checkpoint snapshot codec to the source overlay and adapter patch chain; its regression test is written but intentionally deferred. Stages 44–50 remain open. The compile-only Gradle run that was triggered automatically on the preceding Stage 42 candidate is not a release build and must not be used as the Stage 43 artifact. Build and test workflows are now manual-only until Stage 50; all Terra, PNX and adapter Gradle build commands use `-x test`. See `STAGES43-50.md` for remaining work and acceptance gates.

## Added in Stage 27–36 candidate
- Stage 27: immutable entity-spawn intents; deterministic UUID from placement identity + spawn ordinal; global UUID ownership collision rejection; WAL version 4 with backwards read compatibility for versions 1–3; target projection and digest coverage; fail-closed finalization apply/rollback/confirm hooks.
- Stage 28: deterministic target-scoped physics batch dispatch on an injected Level executor; duplicates collapse and coordinate order is stable.
- Stage 29: strict explicit property alias regression coverage; unknown property values remain rejected.
- Stage 30: structured stage guard emits one diagnostic and rethrows the original failure; interrupt status is restored.
- Stage 31: bounds manifest duplicate/evidence/dependency validator.
- Stage 32: aggregate resource close sequence; runtime close now attempts both scheduler and WAL close.
- Stage 33: exact-ref upstream Gradle verification script.
- Stage 34: release packager refuses to run until upstream build and runtime certification markers exist and STATUS is unblocked.
- Combined Stage 1–34 runner, Stage 27–34 adapter overlay, Stage 1–35 runner, and Stage 1–36 runner are included.
- Stage 35 adds a PNX rollback-only entity close seam and an idempotent finalization applier.
- Stage 36 corrects the Stage 35 lifecycle gap: PNX entities are constructed and spawn-event validated without chunk/Level registration or ticking; they enter only the chunk save set before durable write, then join Level ticking and become network-visible only after the save succeeds. Replay matches by durable UUID; rollback owns only entities created by the current batch.

## Core validation
- Java 21 `javac --release 21 -Xlint:all -Werror` core compile: PASS (R12 10 rounds; R13 repeat 6 rounds).
- Existing Stage 15–25 suites: PASS.
- Stage 27 WAL v4 round-trip, v3 backward-read fixture, deterministic UUID ownership collision, entity finalization success and rollback-on-save-failure: PASS.
- Stage 28 deterministic physics ordering/dedup/target guard: PASS.
- Stage 29 explicit property alias/unknown-value rejection: PASS.
- Stage 30 diagnostic/rethrow behavior: PASS.
- Stage 31 bounds manifest validation: PASS.
- Stage 32 close-all/suppressed-failure behavior: PASS.
- Stage 27–34 patch parse and synthetic Maven-root apply/byte comparison: PASS.
- Stage 35–36 PNX entity-applier contract compile/tests: PASS (pre-save isolation, chunk-only save staging, post-save Level activation/client publication, UUID replay, rollback ownership, payload rejection, cross-chunk rejection).
- Stage 36 finalization-order regression: PASS (`apply → chunk save staging → durable save → activation`).
- Stage 35 adapter patch synthetic application: PASS.
- Stage 36 deferred PNX API patch synthetic context application after the Stage 35 rollback seam: PASS.
- Stage 35–36 entity-applier contract suite also rejects cancelled factories and rolls back earlier entities when a later batch intent fails.

## Still not implemented or certified
1. `PNXServerWorld.spawnEntity` remains fail-closed. Stage 35–36 wires durable PNX entity finalization, but Terra spawn-call capture and a deferred Terra entity proxy are not implemented, so entity-bearing structures remain disabled.
2. `PnxChunkHandle` still rejects physics intents unless a verified PNX physics executor is supplied; the generic dispatcher is a contract, not the live Level callback.
3. The generic property alias bridge is not populated with a complete verified Terra↔PNX alias catalog or wired to every PNX delegate property.
4. `GenerationStageGuard` is not yet wrapped around every Terra/PNX stage entry point.
5. The built-in Origen catalog still has only the previously audited profiles plus a strict runtime fallback.
6. Clean exact-ref Stage 1–42 patch application now passes. Full Gradle build of the modified upstream checkouts remains unconfirmed; latest serialized build run is pending.
7. Full runtime generation, BlockEntity/entity persistence, physics, crash/restart/replay, lighting, cross-chunk and load tests remain outstanding.
8. Integrated JAR packaging is blocked.

The production server, existing world, player data and installed plugins remain untouched. Do not deploy this candidate.

## Stage 37-42 WAL hardening candidate (R15)

- Stage 37/38: WAL recovery now truncates only a proven incomplete final frame. Complete-frame CRC, header, payload and sequence corruption fail closed without modifying the original WAL. Torn suffixes are preserved through collision-safe evidence creation.
- Stage 39: recovery avoids a second frame-sized allocation while retaining the 64 MiB frame bound.
- Stage 40: sequence/idempotency lookups use indexes populated on append and replay.
- Stage 41: a journal health snapshot reports size, event counts, last sequence, recovery duration and recovered-tail bytes.
- Stage 42: close is idempotent; appends after close are rejected; failed append rollback poisons the journal.
- Added Stage37WalRecoveryTest and changed Stage16JournalTest so a complete bad-CRC frame must fail closed and remain byte-for-byte unchanged.

**Independent core validation: PASS.** GitHub Actions run 46146027245 compiled the source overlay with Java 21 (`javac --release 21 -Xlint:all -Werror`) and passed all 18 test suites, including Stage37WalRecoveryTest (28 assertions). Full output: validation/CORE-TESTS-2026-11-28-R15.txt. The R15 repository contains a Java source overlay and scripts, not a complete Gradle project: no build.gradle or Gradle wrapper is present in the candidate root. The exact-ref upstream PNX/Terra/adapter build, clean patch application and runtime certification remain outstanding. Production status remains BLOCKED; do not deploy.


## Full Stage 1–42 audit — R15

The full source-overlay audit is recorded in `validation/FULL-AUDIT-STAGES-1-42-R15.md`. Result: **BLOCKED for production**. Key findings: Stage 7/18 PNX patch overlap must be rebased and checked on clean upstream repositories; Stage 37–42 now have a WAL adapter patch and apply runner; that patch is validated against the extracted Stage 36 overlay baseline, but not yet against a full clean PNX-Terra checkout; WAL has no compaction or bounded retention; PNX physics and generic water-layer handling remain unwired; Terra entity spawning remains fail-closed; Origen static bounds and Terra↔PNX aliases/diagnostics are incomplete. The Java 21 core suite passes, but this does not certify the full upstream integration or live server behavior. Do not deploy.


## WAL encoder follow-up — 2026-11-28

- Placement serialization is now bounded during encoding at `MAX_FRAME` (64 MiB), before each write reaches the backing buffer. An oversized placement fails with `IOException` instead of first accumulating an arbitrarily large byte array.
- Added `PlacementJournalEncodingLimitTest` for exact-boundary acceptance, single-byte and bulk overflow, no backing-buffer growth on rejection, and zero-byte limits.
- Java 21 full source-overlay validation: [GitHub Actions 46146537903](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46146537903) — SUCCESS. All workflow steps passed, including platform-neutral regression suites and all existing contract checks.
- This does not implement WAL compaction/checkpointing or bound retained journal history/indexes. Stages 37–42 now have `37-42-wal-hardening.patch` and are included in `apply-stages1-42.sh`. Production remains BLOCKED; do not deploy.


## R15 follow-up: WAL and pinned PNX patch integration

- Added `patches/37-42-wal-hardening.patch` and `apply-stages1-42.sh`. The Stage 37–42 patch applies to the Stage 36 adapter overlay baseline and byte-matches the R15 source/test overlay.
- Rebased Stage 18 on Stage 7, corrected/rebased Stage 11 durable LevelDB writes, and rebased Stage 36 deferred entity lifecycle on the exact pinned PNX `Entity.java` after Stage 35.
- GitHub Actions [46147409727](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46147409727) — SUCCESS. The workflow applied PNX patches in order against pinned PNX `c57499365737654eca32df008751ef6bca5af142`: 7 → 11 → 18 → 22 → 35 → 36. Java 21 core/contract checks also passed; Stage37 WAL recovery test: 36 assertions; bounded encoder test: 6 assertions.
- WAL placement encoding is now bounded during serialization at `MAX_FRAME`, and append avoids a second full-size frame buffer allocation.

**Production remains BLOCKED.** This does not establish a complete Terra + PNX + PNX-Terra adapter patch-chain build, a full Gradle compile, integrated JAR packaging, live server generation, restart/replay correctness, or long-duration memory/disk stability. WAL compaction/checkpointing, PNX physics execution, generic water-layer policy, Terra entity-spawn capture, complete Origen bounds, and complete Terra↔PNX property aliases remain open.


## R15 exact-upstream integration recheck — 2026-11-28

- The earlier successful application against Terra `05ddc8b8a66e17412670647cce78ef837b091256` was against Terra 7.0.0 and is not the target runtime. It is superseded by the Terra 6.6.1 correction below.
- Stage 37–42 production patch is now included in `apply-stages1-42.sh`; its source is checked against the Stage 36 overlay baseline. Regression tests remain in the validation overlay rather than being injected into production source patch.
- Java 21 validation run [46150102841](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46150102841): SUCCESS. This includes shell syntax, every active patch parse, exact Stage 37–42 patch application/byte comparison, Stage 7 then Stage 18 PNX patch checks, all platform-neutral tests, and PNX delegate/BlockEntity/runtime/entity-spawn/Stage 36 API contract checks.
- The first full Gradle attempt reached Terra's `:common:api:compileJava` but failed in upstream Loom task `:platforms:bukkit:common:validateAccessWidener` with `java.nio.file.ClosedFileSystemException`. This is an upstream build-tool failure, not a reported Java source compilation error. The verification script was changed to disable configuration cache, serialize Gradle workers (`--max-workers=1`) and emit stack traces; the rerun is [46150102841](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46150102841) and must complete before marking upstream build PASS.
- Stage 15 follow-up also fixes forwarding of `BufferedWorld` offsets into the guarded placement origin. Unidentified structure implementations now retain a stable fallback ID via `StringIdentifiable` or class name instead of being skipped when the guard host is active.

**Still BLOCKED:** WAL compaction/checkpoint and retained-index growth; PNX physics execution; generic water-layer integration; Terra entity-spawn capture; full Origen bounds and Terra↔PNX property aliases; live PNX server generation/restart/replay/soak tests; medieval-fantasy ConfigPack content. Do not deploy.


## Corrected Terra target — 6.6.1, 2026-11-28

- Correct target identified: PNX-Terra's pinned adapter declares `org.powernukkitx:Terra:6.6.1-BETA`; the Terra source commit used for this version is `016961c19c41c2501737599175937ae40699beb1`. The former `05dd...` pin was Terra 7.0.0 and must not be used for this adapter.
- Rebased Stage 1 and Stage 15 Terra patches to the 6.6.1 API (`com.dfsek.terra.api.util.Rotation`, `com.dfsek.terra.api.util.vector.Vector3Int`, and `java.util.Random`). The runner now checks the 6.6.1 commit.
- GitHub Actions [46150876628](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46150876628): the complete Stage 1–42 patch application step passed against clean pinned PNX `c57499365737654eca32df008751ef6bca5af142`, Terra 6.6.1 `016961c19c41c2501737599175937ae40699beb1`, and PNX-Terra `74318b4a1eae95322550f12d5eb8a76d92a93731` checkouts. The exact-upstream build step is running; it builds the patched Terra 6.6.1 Bukkit-common shaded jar, installs it under the adapter's expected Maven coordinates, publishes patched PNX to Maven Local, then builds the adapter against those local patched artifacts.
- The Java 21 overlay/contract job for this same run is still in progress at the time of this update. Do not mark the complete workflow PASS until both jobs finish successfully.

**Production remains BLOCKED.** Do not deploy until the full build, server runtime and recovery tests pass.

## R15 follow-up source corrections — 2026-11-30

- Fixed the runtime smoke's deployment-helper path: the smoke runner lives under `validation/`, while `configure-terra-world.sh` lives under the candidate's top-level `deployment/` directory. The old relative path could not resolve and would stop the smoke before server startup.
- Corrected the continental-sample comments and output schema. The 4,096-point biome-provider check is now explicitly distinguished from validation of generated terrain columns; the report records `terrain_column_blocks_validated: false`.
- Expanded the water-bridge locator's vertical search from sea level only to the full surface-water band through `top-y`, allowing candidate river crossings above sea level. Stage 50 now asserts the intended range and water-block anchor.
- These are source-level corrections only. No build, Stage 50 acceptance, runtime smoke, or release certification has been run. Release gate remains BLOCKED.
## R15 source corrections — 2026-11-30 (continued)

- Expanded the village hamlet with four continuous three-block-wide gravel approach roads. The village script now contains 1,591 literal block placements and spans X/Z ±30; Stage 50 checks the full four-arm road cell set.
- Hardened `content-pack/apply-fantasy-pack.sh`: after migration it now compares SHA-256 digests for all 13 fantasy feature definitions, 13 structure scripts and 12 biome files. This rejects stale or modified target assets that would previously pass existence-only checks.
- Extended `validation/stage50_acceptance.py` to require the installer digest gate and all twelve biome manifest entries. The content manifest is now version 0.9.13.
- Static source rereads confirm the new installer and acceptance guards are present. No build, test, Stage 50 run, runtime smoke, JAR packaging or deployment was performed; the release gate remains BLOCKED.

## R15 bounds-generation gate — 2026-11-30

- `tools/generate_bounds_profiles.py` now fails before writing a catalog if the post-overlay inventory contains fewer than 200 feature roots.
- The generator also requires all thirteen enabled fantasy structure roots to be present and to receive generated static interval proofs. Runtime-bounded fallback remains available for other roots, but cannot silently substitute for any of the fantasy structures.
- `.github/workflows/build.yml` explicitly passes `--minimum-roots 200`; Stage 50 now statically checks the generator gate, all thirteen required fantasy IDs, and the workflow argument.
- This prevents an incomplete/stale inventory or a dynamic/unproven fantasy structure from reaching the adapter patch stage. The workflow and acceptance suite remain unexecuted; this is source-level validation only.

## R15 discovery-density pass — 2026-11-30

- Tuned ten fantasy PADDED_GRID distributors to reduce the distance between discovery opportunities: sanctuaries 512+128, castles 768+192, floating islands 768+192, homesteads 384+128, lakes/villages 640+160, watchtowers 384+128, underground halls 768+192, catacombs 512+128 and water bridges 512+128. Ancient cities remain intentionally rare at 3072+768; crystal clusters and crypts retain their tighter cave/landform layouts.
- Verified against the pinned Terra 6.6.1 source that PADDED_GRID places one deterministic point inside each `(width + padding)` cell. The new layouts therefore increase discovery opportunities without changing structure geometry or locator rules.
- Stage 50 now checks exact `(width, padding)` pairs rather than width alone. This is a source-level config change; no build, test, ConfigPack migration or runtime density measurement has been performed.

## R15 ancient-city regional approaches — 2026-11-30

- Extended the ancient-city district with four continuous three-block-wide gravel approach roads reaching 32 blocks from the structure anchor. Added 216 literal block placements; local bounds are now X/Z ±32 and Y 0..15.
- Stage 50 independently checks the four complete road corridors and the updated literal bounds. The static audit aggregate is updated to 29,099 literal placements across thirteen scripts.
- This improves local access around each ancient-city landmark; it does not yet create a connected world-scale road graph between settlements. No build, test, Stage 50 run or runtime generation check was launched.

## R15 underground connectivity — 2026-11-30

- Audited the catacomb's three-chamber layout. The two partitions at X = -5 and +5 contain three-wide, six-block-high open connectors (18 checked cells each).
- Added a Stage 50 fail-closed assertion to ensure future script edits cannot silently block either chamber passage.
- This is an authored-geometry guarantee, not a runtime cave-placement certification. Build, Stage 50 execution and runtime smoke remain deferred.

- Strengthened the catacomb Stage 50 gate: each doorway must remain clear, and its surrounding partition wall must contain all 96 expected block positions. This prevents a false pass if a wall is accidentally removed instead of preserving a doorway.

- Added a Stage 50 duplicate-coordinate profile for all 13 structure scripts. The four scripts with intentional overlays now have explicit expected counts; the other nine must remain free of duplicate coordinate writes. This catches unexpected geometry collisions without treating known decorative layering as a failure.

- Strengthened the road acceptance gates: Stage 50 now checks the final block-write result at every road coordinate, not merely whether gravel appears somewhere in the script. Static read-back confirms all 216 ancient-city and 132 village road cells finish as gravel.

- Added a Stage 50 final-write gate for both underground crypt side-chamber connectors: 12 doorway cells must remain air and six lintel cells must remain deepslate brick.

- Superseded: the initial two north/south wall portals were replaced by four cardinal 3-wide corridor networks plus a pinned-Terra `ADJACENT_PATTERN` natural-cave locator. Stage 50 now gates the full corridor volumes and adjacent-air configuration.

## Underground cave-access update — R15

- Reworked all three underground structures from two isolated wall openings into four-direction corridor networks connected to a natural-cave locator.
- Added `ADJACENT_PATTERN` + `MATCH_AIR` clearance to catacomb, hall and crypt feature definitions. The required adjacent air spans the exact height of each corridor.
- Carved 405 air cells in catacombs, 351 in halls and 306 in crypts. Crypt corridors remain two blocks high to preserve the internal doorway lintels.
- Stage 50 now checks every corridor cell and validates the adjacent locator configuration. Static overlap profile for catacombs is now 42 duplicate coordinates, 12 conflicting writes and 30 identical writes.
- Updated structure audit totals: 29,099 literal block calls, 28,544 unique coordinates, 537 repeated coordinates, 498 conflicting and 39 identical repeated writes.
- Verified the locator implementation against the exact pinned Terra 6.6.1 commit `016961c19c41c2501737599175937ae40699beb1`: `ADJACENT_PATTERN`, `MATCH_AIR`, `match-all=false` and `{min,max}` offsets are supported. ConfigPack loading, actual cave connection and runtime placement are still not certified. No build or test run was started.

## Surface structure footing guard — R15

- Added a four-cardinal-neighbor support requirement to seven surface roots: villages, castle keeps, homesteads, ancient cities, ancient sanctuaries, ruined watchtowers and lakes.
- Each feature now intersects its existing `SURFACE` locator with `ADJACENT_PATTERN`, `match-all: true`, and `MATCH_SOLID offset: -1`. This checks solid ground beneath the surface level in all four neighboring columns.
- Stage 50 now verifies the exact locator type, match-all semantics, pattern and shared height range for all seven features.
- This is a local footing filter, not a full-footprint slope/flatness proof. Runtime placement frequency and structure terrain fit remain unverified. No build or test run was started.

## Bounds catalog completeness guard

- Fixed Sponge schematic root analysis to emit a complete conservative read envelope as well as write bounds.
- Added a regression test for schematic root write/read bounds and volume budgets.
- Catalog generation now fails closed if any feature root has incomplete read or write bounds; this prevents invalid generated Java or silently omitted nested schematic read envelopes.
- No build or test run was started.

## Static bounds read-envelope gate — R15

- Stage 50 now parses all six write bounds, six read bounds and three operation budgets for each of the 13 fantasy roots.
- It requires read bounds to enclose the full write envelope and enforces positive write/read budgets within the runtime caps (2,000,000 writes, 2,000,000 reads, 128 entities).
- The bounds generator's Sponge schematic profile was also corrected to emit a complete conservative read halo and a bounded read budget; a focused unit test was added. Neither tests nor builds have been run.


## Homestead interior lighting — R15

- Added four standing lanterns to the main room, each directly above an existing cobblestone floor block.
- Stage 50 now checks all four final lantern placements and their cobblestone floor supports; the structure bounds and duplicate-write profile are unchanged.
- Manifest updated to 0.9.19. Static totals are 29,103 literal block calls and 28,548 unique coordinates (537 repeated coordinates: 498 conflicting and 39 identical).
- No tests, Stage 50 acceptance, build, ConfigPack migration or runtime generation check was run.


## Generated terrain-column diagnostics — R15

- TerraGenerator now samples actual block states from at least five generated smoke chunks, classifying each column by its topmost non-air block and accounting for the secondary water layer and ice surfaces.
- Runtime smoke requires at least 1,280 classified generated columns and records land/ocean counts and local land percentage separately from the 4,096-point biome-provider sample.
- The generated chunks are near spawn, so this is a terrain-generation consistency diagnostic, not a world-scale land/ocean estimate. The broad biome-provider sample remains the world-scale proxy; a larger distributed generated-chunk survey is still needed for a definitive measured ratio.
- Stage 50 now requires the generator sampling hook and smoke output contract. No tests, Stage 50 run, build or runtime smoke was executed.

- Follow-up hardening: the smoke script now verifies `land + ocean == columns` and recomputes the reported land percentage within 0.02 percentage points. The biome-provider JSON section explicitly labels itself as biome-only and points to the separate generated-block sample.


## Ruined-watchtower access correction — R15

- Replaced 32 unsupported central ladder placements with an 18-rung ladder attached to the inner west tower wall. The ladder uses the explicit east-facing Bedrock state and reaches the upper parapet through the landing/loft floor openings.
- Stage 50 now checks every ladder rung, its west-side backing block and removal of the former unsupported ladder columns.
- Watchtower geometry is now 1,065 writes / 1,065 unique coordinates; bounds remain unchanged. Current aggregate: 29,086 writes, 28,531 unique coordinates, 537 repeated coordinates (498 conflicting, 39 identical).
- Manifest updated to 0.9.20. No tests, Stage 50 acceptance, build or runtime climb test was run.

## Watchtower ground entrance — R15

- Opened a two-wide, two-block-high doorway through the east wall at local X=5, Z=0..1, Y=1..2.
- Kept the two stone-brick sill blocks and verified a clear two-block-high route across the ground floor to the wall-mounted ladder.
- Stage 50 checks all four doorway cells, both sill blocks and the full interior route. No bounds or placement-count changes.
- Manifest updated to 0.9.21. This remains source-level geometry evidence; runtime traversal is not yet tested.


## R16 WAL retained-index safety policy — 2026-12-01

- Added hard bounded-memory quotas to the authoritative PlacementJournal indexes and placement-to-target fan-out. The implementation never evicts committed placement identities, anchor idempotency records, applied-chunk digests or entity UUID ownership.
- Event-history pressure triggers checkpoint/compaction first. If compacted authoritative state still reaches a hard quota, writes and recovery fail closed with a diagnostic IOException; no partial commit is published.
- Limits: 25,000 placements; 64 MiB encoded placement payload; 100,000 anchors; 100,000 applied chunks; 100,000 entity UUID owners; 250,000 target-index entries; 450,000 retained events; 256 target chunks per placement.
- This is a safe bounded-memory ceiling, not unlimited world capacity. True endless-world retention requires a future disk-backed sharded index with transactional active-partition loading and verified eviction.
- Stage 48 now installs and byte-compares the canonical WAL and placement record source files into the adapter checkout.
- R16 full build is configured as compile/package-only: Gradle tests, Stage 50 acceptance and runtime smoke are not run in this workflow. Terra, PNX and adapter Gradle commands retain the -x test exclusion.
- Build result pending the push-triggered workflow. Release remains blocked pending build and runtime certification.


## Stage 3 adoption review — 2026-12-01

The archived Stage 3 durable placement journal is mapped to the current R16 implementation rather than copied as a duplicate journal. Current PlacementKey/PlacementRecord/PlacementJournal/PlacementProjection plus Stage 17 dependency scheduling and Stage 33 deterministic projection cover stable identity, durable target indexing, replay and order-independent conflict resolution. The identity delimiter was hardened: U+001F is rejected in free-form identity fields and negative placement ordinals are rejected without changing valid historical stable IDs. See [Stage 3 adoption review](validation/STAGE3-ADOPTION-2026-12-01.md). The archived priority/conflict-policy enum is not part of the current contract; R16 uses stable-key winner semantics, and REPLACEABLE_ONLY remains deferred until a stable pre-placement terrain snapshot and Terra policy source are available.


## Stage 51 — disk-backed sharded journal indexes

The design specification is at `validation/STAGE51-DISK-BACKED-INDEX-DESIGN.md`.

### Stage 51A — bounded-memory checkpoint publication

- `JournalCheckpoint.writeAtomically` now serializes events incrementally into a bounded temporary payload file, then copies it to the publication file through a fixed 64 KiB buffer while calculating the existing SHA-256 format. The final file is still fsynced and atomically renamed; the checkpoint wire format remains compatible.
- The previous full-size encoded checkpoint `byte[]` allocation has been removed from the write path.
- Added a 20,000-event round-trip regression test and temporary-file cleanup assertion.
- The payload staging file and publication temporary file are removed on normal completion and on pre-publication failure.

### Stage 51B — bounded-memory checkpoint reading

- `JournalCheckpoint.read` now reads the header and streams the payload through a length-limited input stream and SHA-256 digest; it no longer allocates a complete encoded-file `byte[]` plus a second complete payload `byte[]`.
- Logical event decoding remains bounded by the declared payload length and validates exact payload exhaustion, checksum, file size and absence of trailing bytes before returning a snapshot.
- Added a regression test that appends an extra payload byte and recomputes a valid checksum; the reader must reject the authenticated but structurally invalid checkpoint.
- The decoded `Snapshot` event list is still materialized in memory. This step removes duplicate encoded-payload buffers, not the retained logical history.

### Remaining Stage 51 work / limitations

- `Snapshot` and `PlacementJournal.events` still retain the full logical event history in memory.
- Checkpoint reading still materializes the complete file and decoded event list.
- Compaction still builds a whole-history map and sorted list.
- Authoritative placement/anchor/applied/entity indexes remain in-memory and retain their existing fail-closed quotas.
- Thus Stage 51A is a bounded-buffer write-path improvement only; it is not the disk-backed index implementation and does not provide unlimited-world retention.
- Java 21 regression validation and the full pinned Gradle build were triggered by the R16 push and are pending. No runtime certification is claimed.

Production release remains BLOCKED pending the remaining streaming/replay/index work, completed validation, and live PNX runtime certification.


## Stage 51C — no-copy checkpoint publication

- Added a package-private checkpoint writer that accepts the journal's stable event list and watermark directly, validating sequence order and event contents while streaming records to the bounded temporary payload.
- `PlacementJournal.writeCheckpoint` now holds the journal lock while writing directly from its retained event list; it no longer calls `checkpointSnapshot()` and no longer allocates a second immutable list copy for this operation.
- The public immutable snapshot API remains unchanged. The event history itself and decoded checkpoint snapshots are still resident in memory; this stage does not claim disk-backed event storage.
- Added a regression test proving invalid sequence order fails closed and leaves neither a published checkpoint nor temporary files.
- CI validation is pending for the Stage 51C commits.


## Stage 51D — two-pass streaming checkpoint replay

- Added package-private `JournalCheckpoint.readEach`: first pass decodes and validates the complete checkpoint and verifies SHA-256 without retaining events; second pass decodes directly into a checked event consumer and independently verifies the same file descriptor and digest.
- `PlacementJournal.loadCheckpoint` now replays events directly into its authoritative indexes/event history rather than creating an intermediate `Snapshot` and second full event list.
- The second pass is performed against the same open file descriptor; a replay error or checksum mismatch aborts journal construction, so partially rebuilt state is never exposed as a usable journal.
- Added a regression test for replayed event ordering, content and watermark.
- This removes the intermediate decoded Snapshot list during startup, but the journal's own bounded event history and authoritative maps remain in memory. Disk-backed event storage/indexes remain outstanding.
- CI validation pending for Stage 51D.


## Stage 51E — disk-backed event spool foundation

- Added package-private `JournalEventSpool`, a temporary sequential disk spool for journal transforms. It stores one framed event per record with length bounds and CRC32C, enforces a 5,000,000-record ceiling and a 16 GiB scratch quota, and replays one decoded event at a time.
- The spool deletes its temporary file on close and is explicitly scratch-only: it is not an authoritative journal, recovery source, or replacement for the WAL/checkpoint protocol.
- Reused the checkpoint event codec through package-private methods to avoid introducing a second event wire format.
- Added a 20,000-event round-trip and cleanup regression test.
- Integration into compaction/external merge is still pending. The current PlacementJournal event list and authoritative maps remain unchanged; Stage 51E is a tested building block, not a completed memory-scaling solution.
- CI validation pending.
## Stage 51F–51H — external compaction and disk-backed event history — 2026-12-01

- Stage 51F adds a bounded external merge compactor. It sorts fixed-size runs by logical event identity, retains only the latest event for each identity, then merges retained runs back into strictly increasing sequence order. Run records are length-bounded and CRC32C-checked.
- Stage 51G integrates the compactor into PlacementJournal.compact() and streams the resulting spool directly into the checkpoint writer. The compaction marker and WAL rotation ordering remain checkpoint publication → marker publication → WAL truncate/fsync → marker removal/fsync.
- Stage 51H removes the retained List<JournalEvent> from PlacementJournal. The journal now maintains its rebuildable scratch event history on disk; startup reconstructs it from the validated checkpoint and WAL replay. The spool is appendable after reads and is deleted on close; stale per-journal history spools are cleaned after acquiring the process lock.
- events() and checkpointSnapshot() retain their compatibility contracts and materialize a list only when callers explicitly request those snapshots. Normal append, recovery, checkpoint publication and compaction no longer require a resident full event list.
- Tests cover duplicate reduction and sequence ordering, 450,000-event capacity-triggered compaction, spool replay followed by append, checksum corruption and cleanup. Java 21 regression validation and Stage 1–47 patch-chain validation passed for the current R16 head.
- The full pinned Gradle/JAR build for the current head is still running; no build-success claim is made. Authoritative placement, anchor, applied-chunk and entity ownership indexes remain in memory with fail-closed quotas. Live PNX runtime certification remains outstanding.

Stage 51 is therefore not complete: disk-backed authoritative indexes, bounded-memory checkpoint Snapshot compatibility paths, full build validation and live runtime certification remain release gates.