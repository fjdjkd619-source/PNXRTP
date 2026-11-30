# PNX–Terra Stage 1–50 status — 2026-11-28

**Latest verified R15 checkpoint:** commit `77f54148276163528beb1a4081b17847d8525db7`. Stage 1–47 and Stage 1–48 patch validation both pass (runs [46177313782](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46177313782) and [46177313748](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46177313748)). The exact pinned Terra ConfigPack audit found 228 feature roots: 41 statically certified profiles and 187 deny-all profiles; YAML parse errors, duplicate script IDs, unresolved feature roots and unresolved feature YAML are all zero. All six Stage 49 fantasy structures have statically certified profiles. Audit artifact: [stage48-stage49-bounds-audit](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46177313748).

**Current full upstream build:** run [46177313702](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46177313702) is still compiling Terra 6.6.1, PNX and the adapter. No JAR artifact has yet been produced for commit `77f5414`; do not treat the earlier compile-only artifact from `61e60d5` as the current build.

**Release gate remains BLOCKED.** Stage 49 is a partial content slice containing floating islands, crystal clusters, ruined watchtowers, castle keeps, homesteads and underground crypts. Large castles/fortresses, villages, roads, bridges, waterfalls, cave networks, ancient cities, temples and sanctuaries remain unfinished. Stage 50 acceptance scripts have been prepared on branch `R15-stage50-prep`, but have not yet been executed or merged. No live server/world, persistence or restart test has been performed. Do not deploy.

---
# PNX–Terra Stage 1–50 status — 2026-11-30

**Current R15 source checkpoint:** branch `R15` (use the live branch head for the exact revision). Source and content work continues; the release gate remains **BLOCKED**. No current post-overlay build, Stage 50 acceptance run, test suite, integrated JAR, or live server certification is claimed.

## Current implementation state

- Pinned targets remain PowerNukkitX 3.0.6 (`c574993`), Terra 6.6.1 (`016961c`), PNX-Terra (`74318b4`), and Origen 2.2.0 (`228426b`), Java 21.
- The fantasy overlay contains thirteen feature/structure roots and twelve biome definitions. Nine surface discovery roots are now installed across every concrete land biome: floating islands, watchtowers, castle keeps, sanctuaries, villages, homesteads, ancient cities, lakes and water bridges. Floating islands retain the landforms stage and use 1024-block PADDED_GRID spacing; cave-only landmarks remain cave-scoped.
- Continental controls are pinned to offset 0.35, scale 2 and spread 1. Stage 50 verifies these values and all-land-biome feature coverage. Runtime smoke samples 4,096 biome-provider points over a 32,768-block grid, requires 55–80% land and at least one fantasy biome sample, and records committed structure-placement and generation-diagnostic counts. This is not a generated-block surface audit.
- Terra runtime source now emits continental sampling telemetry, logs committed structure placements, and routes fail-closed placement diagnostics to the server log. Deployment preflight verifies the shaded adapter classes, requires `load: STARTUP`, selects the OVERWORLD pack and rejects standalone Terra-common JARs in the plugin directory.
- Stage 50 statically verifies literal geometry bounds for all thirteen fantasy structures and their configured distributor spacing. The generated Origen catalog must still be regenerated from the exact migrated post-overlay ConfigPack; the checked-in catalog is intentionally a deny-all placeholder and the patch runner refuses to proceed without a complete generated catalog of at least 200 roots.
- The latest recorded 231-root inventory predates the four later fantasy roots and is stale. Regenerate the full inventory/catalog and inspect any new dynamic or runtime-bounded profiles before building.

## Work still open

- Complete the post-overlay ConfigPack inventory and bounds catalog; review all 228+ pinned structure roots and all fantasy additions.
- Complete content scope: connected regional roads/settlements, broader ancient-city and temple variants, additional connected cave-network variants and transitions.
- Build the exact pinned PNX/Terra/adapter patch chain with Java 21 and `-x test` only after the content gate.
- Run Stage 50 acceptance, then runtime smoke; verify generated terrain/biomes/structures, land-ocean distribution, block mappings, lighting, water, BlockEntities/entities, cross-chunk WAL persistence and restart/replay.
- Produce final JARs, ConfigPack, manifest and checksums only from the tested source commit.

Build and test workflows remain manual-only. No build or test was launched for the current source checkpoint. Do not deploy.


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
