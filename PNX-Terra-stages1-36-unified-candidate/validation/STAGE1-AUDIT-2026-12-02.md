# Stage 1 Audit — 2026-12-02

**Status: IN PROGRESS — baseline and major blockers recorded; full audit and server provenance verification remain open.**

## Scope and protected refs

- Working branch: `pnx-terra-standalone-integration`
- Audited source HEAD before this report: `f75d7e72fbcc4dd33e16f67355b75363b67bacef`
- Standalone Core baseline: `pnx-core-standalone` at `94366754702c88cdeea4a2f6316a6785c1099251`
- GitHub compare: working branch is 36 commits ahead of the standalone baseline, 0 behind; merge base is exactly `94366754702c88cdeea4a2f6316a6785c1099251`.
- No writes were made to `R16` or `pnx-core-standalone`.
- The exact commit/hash of the Core JAR currently installed on the live server has not yet been independently verified from the server.

## R16 non-Core transfer verification

Compared the complete R16 tree at `b2a0b05aba07e1a467d41e6ab6782edcef14bbc0` with the working branch:

- All 437 R16 tree paths are present in the new branch; no R16 path is missing.
- All 367 R16 blob files are present.
- No Core source blob from the R16 tree was carried over as a changed Core file.
- Four shared blob paths have different content hashes: `.gitignore`, `TerraGenerator.java`, `PnxEntitySpawnIntentApplier.java`, and `PnxGenerationJournalRuntime.java`. The three Java changes adapt generation-state and deferred-entity behavior to the standalone Core contracts and require the source/API audit above; they are not silent file omissions.
- The current branch contains the standalone Core tree in addition to the transferred R16 paths.

Security hygiene finding: the transferred `.gitignore` no longer ignores `.env` files, unlike R16. No `.env` file is currently tracked, but the ignore rule should be restored before credentials or local configuration are added.

## Repository inventory

At the audited HEAD:

- PNX Core: 4,757 Java source files.
- Terra integration overlay: 63 Java source files.
- Candidate adapter tests: 31 Java test files.
- Patch files: 36.
- Fantasy overlay: 13 feature definitions, 13 structure scripts, 12 biome definitions (45 tracked files under the fantasy content pack).
- The content-pack manifest explicitly describes the current content as a partial Stage 49 slice, not the complete world catalogue.

## Reproducible baseline CI

Workflow: `.github/workflows/standalone-terra-compat.yml`

Run: [46915320442](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46915320442)  
Job: `143581598451`  
Result: **FAILURE** on the audited HEAD.

Passed steps:
- Branch provenance verification.
- Source and patch syntax validation.
- Adapted standalone Core contract checks.
- Java 25 setup and Gradle configuration.
- Static standalone Core/Terra contract validation.

Failed step:
- `Compile and test patched standalone PNX Core`, specifically `:compileTerraIntegrationJava`.

The compiler reports five unresolved-symbol errors in four adapter source locations:

1. `TerraGenerator.java:181–182` — `PNXPlatform` is missing.
2. `PNXStagedInventory.java:48` — `PNXItemStack` is missing.
3. `PNXBlockStateDelegate.java:78` — `PNXBlockType` is missing.
4. `PNXProtoWorld.java:43` — `PNXEntity` is missing.

The log shows the Core `:test` task progressing to 1,420 completed tests, but the overall Gradle job failed. This audit does not mark the test suite as passed without a final task result/report.

## Confirmed integration blockers

### 1. Terra generator is not registered in the current Core registry

- `GeneratorRegistry.init()` currently registers only `flat`, `normal`, `nether`, `the_end`, and `void`.
- `Server.java` still selects `normal` for a newly created default Overworld.
- `Level` resolves the configured generator through `Registries.GENERATOR.get(generatorConfig.name())` and fails if the name is absent.
- The candidate deployment script changes the default world config to `terra`, but the current compatibility workflow does not run that deployment script.
- No Terra plugin bootstrap class or plugin descriptor is present in the tracked candidate source tree. The deployment script expects a shaded `PNX-Terra-1.0.0.jar` containing `plugin.yml`, `TerraPlugin.class`, `PNXPlatform.class`, and `TerraGenerator.class`; the first three required integration artifacts are not present as source in this candidate.

### 2. Adapter wrappers and conversion APIs are incomplete

- The five compiler errors above are confirmed by the current CI log.
- `PNXAdapter` deliberately exposes only the implemented block-state delegate; item and biome conversion entry points are not exposed because registry-backed delegates are not implemented.
- The source tree contains no definitions for `PNXPlatform`, `PNXItemStack`, `PNXBlockType`, or `PNXEntity`.
- These are real API/implementation gaps, not reasons to add placeholder wrappers.

### 3. Origen bounds catalog is an empty deny-all placeholder

- Current `OrigenBoundsCatalog.java` declares `PROFILES = Map.of()`; its verified profile count is zero.
- `PNXServerWorld` requires a profile before beginning structure placement, so this state rejects placements fail-closed.
- `apply-stages1-48.sh` explicitly refuses to proceed with the empty placeholder and requires at least 228 generated profiles, including static proof entries for all 13 current fantasy roots.
- The bounds generation tool exists, but the current CI workflow does not migrate the ConfigPack and generate this catalog before compiling the candidate.

### 4. Current CI is a compile gate, not an integrated adapter release build

- `build.gradle.kts` defines `terraIntegration` as a separate source set containing the adapter source and compile-time shims.
- The workflow explicitly describes this as a compile-time compatibility gate only.
- The `shadowJar` task packages the main Core output; the Terra integration source set is not wired into the main output or the shaded JAR.
- `src/main/resources` contains no Terra plugin metadata or packaged fantasy ConfigPack resources.
- Therefore, a successful `compileTerraIntegrationJava` alone would not prove that a runnable PNX-Terra plugin or complete server distribution had been produced.

### 5. Patch and ConfigPack migration are not exercised by the current CI

- The workflow runs `git apply --stat` on patch files, which validates patch syntax/statistics; it does not apply the patches to clean PNX and Terra checkouts.
- The workflow does not invoke `apply-stages1-48.sh`, `apply-fantasy-pack.sh`, the Terra ConfigPack migration script, or the bounds generator.
- The separate Stage 50 acceptance runner requires real PNX/Terra checkout paths, a migrated ConfigPack, inventory data, and a generated bounds catalog. It is not invoked by the current compatibility workflow.

### 6. Adapter test coverage is not part of this workflow

- The candidate contains 31 adapter test files.
- The current Gradle workflow invokes the Core `:test` task and `:compileTerraIntegrationJava`; it does not declare a Terra integration test source set for `candidate/tests`.
- The static contract validator checks required source strings and API shapes. It is not a substitute for executing the adapter regression suites.

### 7. Java target documentation is inconsistent

- Current root `build.gradle.kts` configures Java 25 toolchain, source/target compatibility, and `--release 25`.
- Candidate README and historical stage reports still describe Java 21.
- The target runtime on the test server must be checked against the actual built artifact before deployment.

### 8. Existing status documents are historical, not authoritative for this branch

- `STATUS.md`, the adapter README, and `STAGES43-50.md` still identify R16 and earlier source/test checkpoints from 2026-12-01.
- Their previous build and static acceptance results do not apply to the current standalone-integration HEAD.
- The current HEAD-specific CI run above is the baseline evidence for this branch.

## Additional adapter behavior gaps found by source tracing

- `TerraGenerator` passes a `PNXProtoWorld` instance to every Terra generation stage via `generationStage.populate(protoWorld)`.
- `PNXProtoWorld.spawnEntity()` currently calls the ordinary `Entity.createEntity(...)` path and returns a `PNXEntity` wrapper that does not exist in the candidate source. The safer transactional route is present separately: `PNXServerWorld.spawnEntity()` creates a `PNXStagedEntityDelegate`, and `PnxEntitySpawnIntentApplier` later uses `Entity.createEntityForGeneration()` before durable save/activation. The ProtoWorld route therefore needs explicit reconciliation; it must not bypass placement journaling or activate entities early.
- `PNXProtoWorld.getBlockEntity()` returns `null` unconditionally, while `PNXServerWorld` contains staged and loaded BlockEntity lookup/capture logic. Terra generation stages cannot currently observe those BlockEntities through the ProtoWorld facade.
- `PNXBlockEntityDelegate.update()` rejects all updates, and its `applyState()` rejects non-empty state. Staged delegates support only explicitly implemented schemas/types; broad Terra BlockEntity state mutation is not implemented.
- `PNXStagedInventory.getItem()` depends on the missing `PNXItemStack` wrapper, so Terra inventory/loot round-tripping is blocked at compile time.
- `TerraGenerator` assigns PNX biome IDs by casting `biomeProvider.getBiome(...).getPlatformBiome().getHandle()` to `Integer`. The current adapter has no registry-backed biome delegate/platform bootstrap, so this conversion contract must be verified before biome generation can be considered correct.

## Current verified state by category

| Area | Status |
|---|---|
| Branch ancestry and standalone baseline | VERIFIED |
| Source/patch syntax validation | PASS on current CI run |
| Static Core/Terra contract checks | PASS on current CI run |
| Core + adapter integration compilation | FAIL — five unresolved symbols |
| Terra generator registry/bootstrap | NOT IMPLEMENTED in current tracked candidate |
| Bounds catalog | BLOCKED — zero generated profiles |
| ConfigPack migration and packaging | NOT VERIFIED / not run by current CI |
| Adapter regression suites | NOT RUN by current CI |
| Final runnable plugin JAR | NOT PRODUCED by current workflow |
| Live server startup and generation | NOT VERIFIED |
| Installed server Core binary provenance | NOT VERIFIED |

## Additional WAL / Stage 51 source audit

- The candidate contains `JournalEventSpool`, `JournalShardedIndex`, and `JournalEventExternalCompactor`; `PlacementJournal` constructs and uses these components for event history, derived placement indexes, and external compaction.
- The separate Stage 51 design document still labels Stage 51 as **design specification; implementation and runtime certification are NOT complete**.
- The current `PlacementJournal` still has hard per-journal ceilings: 25,000 placements, 64 MiB retained placement payload, 100,000 anchors, 100,000 applied chunks, 100,000 entity UUID owners, 250,000 target-index entries, 450,000 retained events, and 32 MiB retained identity bytes. The disk-backed index therefore does not yet establish effectively endless-world retention.
- The journal rebuilds its derived index directory from the authoritative checkpoint/WAL during open. Startup rebuild time, disk growth, concurrent access, disk-full handling, and bounded heap under large histories have not been runtime-certified.
- Relevant candidate regression tests exist, including `JournalShardedIndexTest`, `PlacementJournalCompactionTest`, and `PlacementJournalRetentionLimitTest`; the current compatibility workflow does not compile/run the candidate test tree.

## Remaining Stage 1 work

1. Finish a source/API inventory of every adapter boundary against the exact standalone Core and Terra 6.6.1 contracts, including block states, items, biomes, BlockEntities, entities, chunks, generation lifecycle, shutdown, and persistence.
2. Trace the intended plugin bootstrap and generator registration path end to end; establish whether the missing plugin entry point exists in another pinned artifact or must be implemented in this integration branch.
3. Audit the current Stage 51 WAL/index sources and their actual installation/build path against the standalone baseline; distinguish candidate-only sources from code that reaches the server artifact.
4. Verify the Java runtime and Core JAR identity on the target server, if access or server-side metadata is available.
5. Produce the final Stage 1 blocker register and freeze the baseline before starting Stage 2.

**No implementation fixes were made as part of this audit report. Do not deploy this candidate.**
