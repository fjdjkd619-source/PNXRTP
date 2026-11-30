# Stages 43–50 — completion plan for R16

**Current source state (2026-12-01):** R16 contains the Stage 1–48 source overlays, a migrated Terra 6.6.1 fantasy ConfigPack installer, and a Stage 50 acceptance harness. The current fantasy manifest is v0.9.21 with thirteen feature roots/structures and twelve biome definitions. Recent source additions include rolling plains, eroded valleys and canyonlands terrain variants; rivers, waterfall processors and stepped ponds; native lush-cave ecology; ceiling-anchored crypts/halls/catacombs; hamlets and ancient city/temple districts. These are configuration/source changes, not runtime-certified generation.

The latest recorded structure inventory before the catacomb, village, ancient-city and lake additions reported 231 unique feature roots before the four new fantasy roots: 44 static profiles and 187 finite runtime-bounded profiles, with no enabled root assigned deny-all. That inventory must be regenerated after the four new roots are added; no updated inventory, bounds catalog, Stage 50 acceptance run, build, JAR, or runtime smoke is claimed here.

**Stage 49 remains partial.** The current overlay contains thirteen fantasy feature/structure roots and twelve biome definitions, including rolling plains, eroded valleys, Mediterranean canyonlands, subtropical groves, and three cave variants: crystal caves, a lush moss grotto, and a deep deepslate abyss. It also includes native cave flora/water pools, ceiling-anchored crypts/halls/catacombs, rare hamlets, ancient-city districts, stepped ponds, surface rivers and highland waterfall feature wiring. The installer now wires nine sparse medieval discovery roots (watchtowers, castle keeps, sanctuaries, villages, homesteads, ancient cities, lakes and water bridges) into every concrete surface-land biome across the pinned ConfigPack, while cave landmarks remain cave-scoped. The installer and Stage 50 acceptance also enforce the continental offset and worldwide biome coverage. Still open: connected regional settlement/road networks, broader large-scale city/temple variants, additional connected cave-network variants and transitions, runtime-measured land/ocean ratios over representative seeds, deterministic placement/collision sampling, and full post-overlay root compatibility evidence.

**Stage 50 is present on R16 but not executed.** Its acceptance harness was updated to account for all thirteen fantasy roots, all twelve biomes, cave extrusion and cave-ceiling locator constraints. It still requires a regenerated ConfigPack inventory/bounds catalog and later acceptance execution. Build and tests remain intentionally deferred until the requested content-completion threshold is reached.

The latest source-only hardening adds independent literal-coordinate envelope checks for all thirteen fantasy TerraScripts, rejects an empty/stale Origen catalog before applying the upstream patches, and checks that Whispering Plains enter only the flat-elevation climate buckets while the subtropical grove is kept out of the cold temperate bucket. The runtime smoke now requires a 4,096-point biome-provider sample to show 55–80% land biomes and at least one fantasy biome; this is a test criterion, not a measured result. No build, acceptance suite or runtime smoke has been run for these changes.

The current source-level audit covers all thirteen fantasy structure scripts: 29,086 literal block calls, 64 unique block-state strings, 34 exact PNX registry matches, 30 subset-compatible states, and zero unmatched identifiers/states. This is static evidence only; bounds-catalog regeneration and runtime verification remain open. See `validation/FANTASY-STRUCTURE-STATIC-AUDIT-R15-2026-11-30.md`.

The runtime-smoke preflight in the inherited R16 source checks the 13 feature definitions and structure scripts and 12 biome definitions declared by manifest v0.9.21: it now checks all thirteen feature definitions and structure scripts, all twelve biome definitions, surface climate distribution plus the `LAND_CAVES` extrusion, and the R5 continental offset of 0.35. This is a source-level harness correction only; it has not been executed. The smoke now samples 4,096 Terra biome-provider points over a 32,768-block grid, rejects a measured land fraction outside 55–80%, and records committed structure-placement and generation-diagnostic counts. The measurement is explicitly a biome-provider sample, not a claim that generated block columns have been validated.

The release gate remains **BLOCKED**. Do not deploy until the exact current commit builds, acceptance passes, content requirements are substantially complete, and live server/runtime certification is complete. Stage numbers are work packages, not claims that every stage is complete.

## Stage 43 — WAL checkpoint format and snapshot model

**Compile-only upstream build: PASS; regression test and runtime acceptance remain unverified.**

- Added JournalCheckpoint to the source overlay and Stage 43 adapter patch, plus the ordered apply-stages1-43.sh runner.
- Added PlacementJournal.checkpointSnapshot() and writeCheckpoint(Path): both expose a consistent event list plus sequence watermark under the journal lock, and publish a durable checkpoint without rotating or truncating the WAL.
- Added an integration test that confirms the checkpoint captures the same committed prefix and that Stage 43 leaves the WAL intact.
- The codec writes a versioned PXCP snapshot with a SHA-256 integrity digest, strict payload/count limits, deterministic event encoding and strict UTF-8 decoding.
- Publication uses a same-directory temporary file, fsync, atomic replacement and parent-directory fsync; unsupported atomic moves fail closed.
- Added JournalCheckpointTest for round-trip of all event kinds and intent payloads, hash tampering, truncation and atomic replacement. Per the requested build policy, this test has not been run.
- This stage adds the checkpoint data format only; it does not yet rotate or compact the live WAL. That integration belongs to Stage 44.
- Define a versioned, deterministic checkpoint representation for the journal's durable state: placements, anchor lifecycle, applied-chunk digests, entity UUID ownership and sequence watermark.
- Validate every field, collection count, payload bound and digest before accepting a checkpoint.
- Preserve compatibility with WAL event versions 1–4; never reinterpret old frames.
- Add a checkpoint integrity hash and explicit schema/version metadata.
- Acceptance: checkpoint round-trip preserves the complete logical journal state and sequence watermark; malformed, truncated, oversized or hash-mismatched checkpoints fail closed without modifying source files.

## Stage 44 — Crash-safe WAL compaction and bounded retention

**Compile-only upstream build: PASS; retention remains incomplete and regression tests remain unrun.**

- Added a checksummed compaction marker and a recovery protocol that can finish a WAL truncate after a crash once the checkpoint and marker are durable.
- Added a compaction integration test covering checkpoint replay, post-checkpoint WAL events, interrupted compaction and corrupt-marker fail-closed behavior. It has not been run.
- Compaction reduces the WAL to an empty file and collapses duplicate anchor/applied event history in memory. It still retains every placement record and its entity UUID ownership index; therefore the checkpoint and indexes can continue growing. This is not yet a bounded-retention solution.
- Write checkpoints to a new sibling file, force file contents, atomically publish it, and force the parent directory where supported.
- Rotate the WAL only after the checkpoint is durably published; recovery must safely handle crashes at every rotation boundary.
- Replay only WAL frames newer than the checkpoint watermark and reject sequence gaps or conflicting duplicate identities.
- Remove only records proven covered by a durable checkpoint; retain collision-safe evidence for incomplete rotation artifacts.
- Bound in-memory indexes by compacting state that is no longer needed while retaining enough idempotency information to prevent duplicate placements and entity UUID reuse.
- Acceptance: crash-point recovery matrix passes for every file operation; replay remains deterministic; disk/RAM retention is bounded by documented policy and tested against long event histories.

## Stage 45 — Live PNX physics executor

**Compile-only upstream build: PASS; live PNX physics scheduling and failure/retry behavior remain unverified.**

- PnxChunkHandle now dispatches deterministic PhysicsIntentBatch work through the owning Level scheduler path used by PnxCrossChunkFinalizer.
- Before calling PNX updateAround(), it verifies that the target and all cross-chunk neighbour chunks needed by the six-direction update are already loaded; it refuses to force-load missing neighbours.
- Added the ordered adapter patch and apply-stages1-45.sh runner. Runtime correctness and failure/retry behavior remain unverified.
- Connect PhysicsIntentBatch to the actual PNX Level scheduler/executor used by the target chunk.
- Keep deterministic ordering, deduplication and target-chunk ownership checks.
- Never read or mutate unloaded neighboring chunks; schedule dependencies explicitly or fail the placement transaction closed.
- Propagate executor failures into placement rollback/recovery and diagnostics.
- Acceptance: exact pinned PNX compile succeeds; physics intents are applied on the correct Level thread; duplicate, cross-chunk, unloaded-neighbor and executor-failure cases are covered.

## Stage 46 — Bedrock two-layer and water-state integration

**Compile-only upstream build: PASS; Bedrock two-layer/water runtime behavior remains unverified.**

- Added a PNX BlockManager layer-state accessor that reads the active placement cache first and never force-loads a missing chunk.
- Corrected Terra population writes to distinguish intrinsic water plants, blocks that support waterlogging, explicit waterlogged state, and ordinary non-waterloggable blocks.
- Preserves the existing source/flowing liquid state when replacing water with a waterloggable block; clears only stale water in layer one and leaves unrelated second-layer content untouched.
- Applied the same policy to PNX ProtoChunk terrain writes, covering both terrain and structure/population generation paths.
- Added the explicit PNX two-layer overload to `WaterLayerPolicy`, plus separate PNX-core and adapter patches and `apply-stages1-46.sh`.
- Updated the manual compile-only workflow to apply stages 1–46. All Terra, PNX and adapter Gradle commands continue to pass `-x test`; no workflow was launched because tests/build certification remain deferred until Stage 50.
- Acceptance remains open: compile the exact pinned sources, then verify round trips for flowing/still water, kelp, seagrass, waterlogged blocks, replacement/clearing semantics and unloaded-neighbor boundaries.

## Stage 47 — Transactional Terra entity capture and finalization

**Compile-only upstream build: PASS; entity capture, restart/replay and live-server behavior remain unverified.**

- Replaced the unconditional spawn rejection with a placement-local Terra entity facade. It creates no live PNX entity while Terra feature scripts are still executing.
- Root commit derives deterministic UUIDs from the durable PlacementKey and feature-local spawn order, then appends typed EntitySpawnIntent records to WAL v4.
- Nested placements merge staged captures into the root savepoint. Journal-less legacy construction rejects entity spawning rather than creating non-durable entities.
- Entity movement is validated against the root placement envelope both when Terra changes position and immediately before WAL serialization.
- Extended the PNX record factory and committer. Added PNX entity lifecycle-state accessors so replay can distinguish already-active entities from entities durably staged in the chunk but not yet activated.
- The entity applier now reactivates persisted-but-not-yet-active entities idempotently and publishes each entity after activation. Rollback removes only entities created by the failed attempt.
- Reordered finalization so any non-empty BlockEntity/entity/physics projection is durably saved before physics updates are queued or staged entities are exposed. If a later physics operation fails, durable entities are retained for WAL replay instead of being incorrectly rolled back.
- Capture currently records type and position with default yaw/pitch and empty NBT payload because the pinned Terra spawn API exposes no orientation or NBT parameters.
- Added the PNX core lifecycle-query patch, adapter capture/replay patch and ordered `apply-stages1-47.sh` runner. Build, cancellation, restart/replay, factory-failure and live-server behavior remain unverified.

## Stage 48 — Static structure bounds and fail-closed admission

**Recorded inventory is complete for its pinned snapshot; the current post-overlay inventory is pending regeneration.**

- Unknown or unproven structure roots resolve to a zero-budget deny-all profile. They cannot silently execute under a permissive fallback.
- `PNXServerWorld.beginPlacement` rejects roots without an admitted profile before opening the placement transaction/journal ticket.
- `BoundsCatalogValidator` rejects wildcard dependencies and unverified fallback evidence in the verified profile set.
- The pinned audit snapshot records 231 unique feature roots, 44 statically bounded profiles and 187 finite runtime-bounded profiles. Unknown IDs outside that inventory remain deny-all.
- The 231-root count predates the four added roots: `FANTASY_UNDERGROUND_CATACOMBS`, `FANTASY_VILLAGES`, `FANTASY_ANCIENT_CITIES` and `FANTASY_LAKES`. Re-run the inventory and bounds generator after the overlay is applied before treating the catalog as current.
- Runtime-bounded profiles are guarded by finite read/write envelopes and operation budgets; they are not static proofs and do not guarantee successful placement.

The bounds generator now fails closed below 200 feature roots and requires static interval proofs for all thirteen fantasy structure roots before it writes `OrigenBoundsCatalog.java`. The build workflow passes this floor explicitly, and Stage 50 checks that contract. This is a source-level gate; it has not yet been executed against the migrated ConfigPack.

Still open: regenerate the catalog for the current thirteen-root fantasy overlay; review any new unmatched/dynamic IDs; validate PNX mappings for the complete current pack; run startup/runtime diagnostics. Stage 48 must not be called fully certified until those steps are complete.

Acceptance: every enabled root has a static proof or an explicitly finite runtime guard; all other roots remain excluded; aliases and dynamic state expressions are checked against pinned registries.

## Stage 49 — Procedural medieval-fantasy content pack

**Partial content slice committed; full world catalog and runtime loading remain open.**

The current manifest v0.9.13 contains thirteen feature families:
- Floating rock islands and crystal clusters.
- Ruined watchtowers and castle keeps.
- Timber homesteads and ancient sanctuaries.
- Water bridges.
- Underground crypts and halls.
- A three-chamber underground catacomb complex.
- Rare three-house hamlets with paved plazas, branching gravel roads, four 11-block approach-road arms and garden plots.
- Ruined ancient city districts with a stepped central temple and civic ruins.
- Rare surface ponds with stepped water basins, gravel shores and mossy stone rims.

Twelve biome definitions are registered: nine surface biomes and three underground variants. The surface set includes the original oceanic Crystal Highlands, Ancient Highlands and Enchanted Grove; Mediterranean variants of both highland biomes; a subtropical-humid Enchanted Grove; Mediterranean Canyonlands; rolling Whispering Plains; and eroded Whispering Valleys. These inherit the pinned temperate environment profiles and use the intended terrain samplers (EQ_MOUNTAINS, EQ_ROCKY, EQ_MULTI_TERRACED_LAND, EQ_ROCKY_BUTTES, EQ_FLAT_BUMPY and EQ_ERODED_MOUNTAINS). All retain land carving and river integration. The three cave variants are Crystal Caves, Moss Grotto and Deepslate Abyss. Crystal Caves use ancient-cave/deepslate palettes with crystal clusters, crypts, halls, catacombs and native cave flora/water pools; Moss Grotto uses the native lush-cave palette, water pools, azalea landforms, moss, vines and dripleaf; Deepslate Abyss uses ancient-cave/deepslate palettes with fossils, suspicious deposits, trial-ruin remnants and underground landmarks. All three are weighted destinations in Terra's native `LAND_CAVES` cellular extrusion. The four highland variants also invoke Terra's pinned `TRAVERTINE_WATER` preprocessor and `TRAVERTINE_WATERFALLS` postprocessor.

Underground landmark locators now require a solid cave-ceiling anchor with open air immediately below and sample twelve candidate heights. The catacomb TerraScript now has 2,401 block calls within X ±14, Y -7..0, Z ±9 and includes four 3-wide cave corridors. Its feature uses the pinned Terra 6.6.1 `ADJACENT_PATTERN` locator to require natural cave air beside the anchor. TerraScript loading, bounds-catalog inclusion and physical placement remain untested.

Still to implement or verify:
- Full castles, fortified compounds, walls, towers, gates and varied village/hamlet layouts.
- Roads, connected settlements, bridges and long-distance world-scale structures.
- Diverse ancient cities, temples, ruins, sanctuaries and hidden complexes.
- Large cave networks, connected chambers, underground rivers/lakes and transitions between cave biomes.
- Realized continental land/ocean ratio and terrain distribution over representative seeds.
- Feature rarity, biome/terrain suitability, spacing, cross-feature collision avoidance and deterministic placement sampling.
- Full compatibility audit of the post-overlay inventory and all enabled structure roots.

Acceptance: the complete content pack loads through pinned Terra 6.6.1; every enabled script has a static proof or finite runtime guard and valid PNX block mappings; representative seeds demonstrate each required feature family and coherent transitions.
## Stage 50 — Unified integration, acceptance and release packaging

**Harness updated on R15; execution remains deferred.**

The current `validation/run-stage50-acceptance.sh` includes:
- Manifest checks for all thirteen fantasy feature/structure roots and twelve biome definitions.
- Surface climate distribution and dedicated `LAND_CAVES` extrusion checks.
- Cave landmark ceiling-anchor and twelve-candidate sampling checks.
- Adjacent natural-cave air locator semantics and all carved corridor final-write volumes.
- ConfigPack inventory and bounds-catalog coverage checks.
- PNX block-state/Sponge schematic compatibility checks.
- Exact Stage 37–42 patch application checks and Java 21 core/adapter contract suites.

The workflow files are manual-dispatch workflows. They have not been launched for the current post-catacomb/village/ancient-city/lake/plains source. The build workflow migrates the pinned Terra 6.6.1 ConfigPack, applies the fantasy overlay, regenerates the inventory/bounds catalog, applies the PNX/Terra/adapter source overlays, and then performs build/acceptance/runtime steps. Do not trigger it until the content-completion threshold is reached.

Remaining Stage 50 work:
- Regenerate and review the current inventory and bounds catalog, including the catacomb, village, ancient-city and lake roots.
- Complete content scope and static compatibility review.
- Run the full acceptance suite after the content gate.
- Produce adapter, Terra, PNX and required dependency JARs plus the complete ConfigPack, manifest and SHA-256 inventory.
- Verify the artifact loads in a clean PNX server and creates/saves/reloads worlds.
- Run restart/replay, cross-chunk, BlockEntity/entity, water, physics, lighting, diagnostics and long-soak tests.

Acceptance: the exact source commit passes compile and Stage 50 tests; all required artifacts and checksums exist; live server/runtime certification passes. Until then the release gate stays BLOCKED.
## Build and test policy

- Until Stage 50 is complete: no automatic test workflows and no test tasks during build.
- The first final packaging pass is compile/package only: Gradle receives -x test for Terra, PNX and the adapter.
- After a successful complete JAR and manifest exist: enable the test workflows, run the full suite, fix failures, rebuild and publish only the artifact that corresponds to the tested commit.
- A successful patch-application check or core-only compile is not a release certification.

## R15 discovery-density pass — 2026-11-30

Terra 6.6.1 source confirms `PADDED_GRID` uses a deterministic cell width of `width + padding` and chooses one point within the configured width. Ten feature layouts were tuned to make structures easier to discover during normal exploration while keeping ancient cities deliberately rare. Stage 50 now verifies exact width/padding pairs for all thirteen feature distributors. This changes opportunity density only; it does not prove a feature successfully places on terrain, nor does it replace runtime sampling.

## R15 ancient-city regional approaches — 2026-11-30

The ancient-city district now has four continuous three-wide gravel approach roads extending from the city perimeter to local coordinate ±32. Stage 50 checks all 216 road cells and the expanded bounds. This creates local approaches around each city, not yet inter-settlement regional connectivity. Static audit totals are 29,099 literal placements across thirteen scripts; runtime placement remains unverified.

## Catacomb connector acceptance — 2026-11-30

Stage 50 now validates both internal catacomb chamber connectors: for X = -5 and +5, the volume Z = -1..1 and Y = -1..-6 must contain no explicit block placements. The audit found 36 unobstructed cells across the two passages. This protects the three-chamber route from accidental geometry regressions; runtime placement remains untested.

The catacomb connectivity gate now verifies both sides of the intended topology: each three-wide doorway volume stays unoccupied, while the surrounding partition wall is fully present across its six vertical layers and sixteen non-doorway positions (96 required placements per partition).

## Structure overlap acceptance

Stage 50 now groups literal block placements by coordinate and checks exact approved overlap profiles. Only ancient city, lake, catacombs and village have known layered writes; the remaining nine structures must have zero duplicate coordinates. The check reports unique coordinates, repeated coordinates, conflicting block IDs and identical repeated writes. Overlays are documented as intentional and their runtime execution order remains subject to later smoke testing.

## Road final-write acceptance

The Stage 50 road checks now validate the final literal block ID at every required approach-road coordinate. All 216 ancient-city cells and 132 village cells must end as gravel; an appended structure detail that overwrites a road will fail acceptance. Static read-back confirms the current scripts satisfy these counts.

## Underground crypt connectors

Stage 50 validates the two side-chamber doorways in `fantasy_underground_crypt.tesf`: each opening is three blocks wide and two blocks high, and the lintel above remains deepslate brick. The gate checks final block-write results for all 12 air cells and six lintel cells.

## Underground external-access portals

Superseded: the original north/south-only portals were replaced by four-direction corridor crosses and a pinned-Terra adjacent-air locator. See the four-way underground cave connections section below.

## Four-way underground cave connections

Catacombs, underground halls and crypts now have four cardinal three-wide entrances joined by carved corridor crosses. Their feature locators additionally require `ADJACENT_PATTERN` to find natural air in at least one cardinal neighboring column across the exact corridor height. Stage 50 checks all corridor coordinates after final block-write ordering and checks each feature's adjacent-air locator configuration. The crypt uses two-high corridors to preserve the internal doorway lintels. Static audit totals are now 29,099 block calls / 28,544 unique coordinates / 537 repeated coordinates (498 conflicting, 39 identical). This is not a substitute for Terra 6.6.1 runtime placement and cave-connectivity tests.

## Surface structure footing suitability

Seven surface structure features now require support in all four cardinal neighboring columns at the surface anchor elevation: villages, castle keeps, homesteads, ancient cities, ancient sanctuaries, ruined watchtowers and lakes. Their `AND` locator intersects `SURFACE` with `ADJACENT_PATTERN` (`match-all: true`, `MATCH_SOLID`, offset -1). Terra 6.6.1's pinned implementation checks all four neighboring columns in this mode. Stage 50 asserts this exact configuration and its shared search range. This prevents isolated/unsupported edge anchors but does not prove that the entire footprint is flat or fully supported; runtime fit and placement frequency remain open.

## Bounds catalog completeness

Sponge schematic roots now receive complete read bounds derived from their rotated write AABB with a one-block horizontal and two-block vertical halo. The schematic volume is the conservative upper bound for both write and read budgets. Before Java catalog generation, the tool rejects every root that lacks complete write or read bounds. A regression test covers the schematic-root envelope and budget; it remains unexecuted pending the content-completion threshold.

## Bounds catalog profile acceptance

Stage 50 now validates the complete numeric bounds profile for all 13 fantasy roots, not just write coordinates. It parses the six-coordinate write envelope, six-coordinate read envelope and three operation budgets; verifies that reads enclose all writes; and rejects zero write/read budgets, negative entity budgets or budgets exceeding the shared runtime caps. The bounds generator also emits a conservative read halo and bounded read budget for Sponge schematic roots, with a focused unit test covering that profile.


## Homestead interior lighting

Added four floor-supported lanterns to the homestead's main room at local X=±3, Z=±2 and Y=1. Each lantern stands on the existing cobblestone floor at Y=0. Stage 50 now checks all four final block writes and their cobblestone floor supports. Bounds and duplicate-coordinate counts remain unchanged; static totals increase to 29,103 block calls and 28,548 unique coordinates. This is source-level validation only; actual PNX lighting updates remain unverified.


## Actual generated terrain-column sampling

The runtime smoke now records the topmost non-air block in every column of at least five generated chunks (minimum 1,280 classified columns), including water in PNX's secondary block layer and frozen ocean surfaces. The output reports actual block-column land/ocean counts separately from the broad biome-provider sample. Because these chunks are generated around spawn, their percentage is diagnostic only and is not treated as a world-scale measurement. Stage 50 checks the source hook and smoke acceptance contract; execution remains deferred until the content threshold is met.

The smoke script also checks arithmetic integrity: land plus ocean columns must equal the sampled total, and the reported percentage must agree with the count-derived value within 0.02 percentage points. The JSON labels the biome-provider result as biome-only to prevent it being confused with generated block measurements.


## Ruined-watchtower ladder correction

The watchtower's former 32 ladder blocks were floating in the central shaft without a backing wall. They are replaced by 18 east-facing ladder blocks at X=-4, Z=1, Y=1..18, attached to the existing west wall at X=-5. The wall is stone bricks through Y=17 and stone-brick wall at Y=18. The ladder now crosses the three landing/loft levels and reaches the parapet. Stage 50 checks all 18 final ladder states and backing blocks, and ensures the old central ladder coordinates are clear. Current source audit totals: 29,086 block calls, 28,531 unique coordinates, 537 repeated coordinates (498 conflicting, 39 identical). The structure bounds remain unchanged. This is static geometry evidence; runtime climbability remains unverified.

## Watchtower entrance and ladder access

The ruined watchtower now has a supported 18-rung east-facing ladder on the inner west wall and a two-wide, two-block-high ground entrance through the east wall. The entrance retains its stone-brick sill and connects to the ladder through a clear interior route. Stage 50 checks all ladder states/support blocks, the four entrance air cells, the sill and the two-block-high passage. The script remains at 1,065 calls / 1,065 unique coordinates and within its existing bounds. Runtime player traversal is still unverified.
