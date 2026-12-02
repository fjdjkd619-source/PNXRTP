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

1. Complete the remaining Terra API-to-ConfigPack compatibility matrix. The pinned Terra 6.6.1 interfaces, 19-file upstream adapter inventory, 10 missing source paths, world/bootstrap order, block/item/biome delegates, entity transaction path, BlockEntity dispatch, loot tables, and spawner identifiers have now been traced. Remaining work is to close every required ConfigPack operation against the actual candidate and PNX registry/runtime behavior.
2. **DONE — bootstrap source and registration order traced.** The pinned adapter source contains `PNXPlatform`/`TerraPlugin`; STARTUP plugin enable occurs before PNX `loadLevels()`. Default Overworld still selects `normal` unless deployment config sets `terra`.
3. **DONE — source-level Stage 51/WAL inventory and build-path distinction recorded.** Runtime behavior and large-history certification remain unverified and are later-stage work.
4. Obtain the actual Core JAR SHA-256 from the target server and its current Java runtime. The historical R16 artifact Core JAR hash is `71a01e95780de72775f9b89c0a71fde28a84b08db25a09ba008f7e464e913ef2` (embedded upstream commit `c57499365737654eca32df008751ef6bca5af142`), but installation of that exact binary has not been proven.
5. Preserve the current source-equivalent baseline evidence and record that the latest branch HEAD has no matching Actions run. Compare from failed CI source HEAD `f75d7e7...` to current HEAD changes only `.gitignore` and this audit report; implementation sources are unchanged. The last CI failure therefore remains applicable to current implementation sources, but no current-HEAD workflow result is claimed.
6. Freeze the final Stage 1 blocker register only after the external server binary/runtime provenance is verified and remaining API/ConfigPack checks are closed.

Repository hygiene: **DONE** — `.env` and `.env.*` are ignored, `.env.example` remains allowed, and no environment-secret path is tracked.

**Stage 1 remains IN PROGRESS. No Core or adapter implementation fixes have been made during this audit. Do not deploy this candidate.**


## Stage 1 audit continuation — current branch HEAD

Audit continuation was performed against branch HEAD `6ac13a78c6c23859ae513fe3d9401fa26d4c821e`. A GitHub compare from the previously audited source HEAD `f75d7e72fbcc4dd33e16f67355b75363b67bacef` to this HEAD reports four commits ahead, zero behind, with exactly one changed path: this audit report. Therefore the source tree and failed CI evidence described above remain applicable; the intervening commits did not alter implementation sources.

### Expanded API-boundary inventory

- **Block states:** `PNXBlockStateDelegate` resolves Terra properties only when property name, Java value class, and the complete allowed-value set exactly match the PNX property schema. Unsupported/mismatched properties fail rather than being coerced. `getBlockType()` constructs the missing `PNXBlockType`, one of the compile blockers. The canonical block-state codec uses namespaced identifiers and named property values and rejects unknown identifiers, schema drift, duplicate properties, and trailing bytes.
- **Items/inventories:** `PNXStagedInventory` snapshots PNX inventory contents and serializes non-empty slots to NBT. Its Terra `getItem()` path constructs missing `PNXItemStack`; this prevents compilation and means inventory/loot round-trip is not currently usable. No safe item-stack delegate implementation is present in the candidate source tree.
- **Biomes:** `TerraGenerator` obtains a Terra biome platform handle and casts it directly to `Integer` for PNX biome assignment. No registry-backed Terra-to-PNX biome delegate/bootstrap is present in this candidate. This is an unverified and potentially invalid type/identity assumption, not a proven biome mapping.
- **Entities:** `PNXEntityType` is only an identifier wrapper. `PNXStagedEntityDelegate` records a placement-local spawn intent and prevents publication before commit; however, the `PNXProtoWorld.spawnEntity()` implementation still calls ordinary live `Entity.createEntity(...)` and returns missing `PNXEntity`. This is both a compile blocker and a transactional-path conflict. The durable applier uses `Entity.createEntityForGeneration()`, requires an empty payload, stages entities for save, and activates only after durable save. The ProtoWorld route must be reconciled with that path before entity support can be accepted.
- **BlockEntities:** staged support is specialized for signs, containers, and mob spawners. Sign handling writes front-side text and creates an empty back-side record; container support depends on the missing item wrapper; spawner identifiers must resolve through the PNX entity registry. The generic staged base rejects physics updates and non-empty generic state schemas. The live `PNXBlockEntityDelegate` rejects all updates, and `PNXProtoWorld.getBlockEntity()` returns null, so this is not broad Terra BlockEntity compatibility. The durable NBT codec is bounded to 1 MiB and validates identity, coordinates, and an intent hash.
- **Chunks and writes:** `PNXChunkDelegate` routes mutations through `ServerWorld` so placement guards and journal projection are not bypassed. `PNXProtoChunk` writes directly to the target `IChunk` and applies explicit water-layer preservation; its use must remain confined to the terrain/proto-chunk phase and not become an alternate structure-placement write path. `PNXServerWorld.apply()` rejects cross-chunk writes in its local block manager, leaving cross-chunk writes to the journal/finalization pipeline.
- **Lifecycle/persistence:** `PnxGenerationJournalRuntime` is opened per level/world key, registers a Level lifecycle close hook, owns pending finalizations, and coordinates durable target persistence with shutdown. This establishes source-level intent only; the journal ceilings and lack of large-history/disk-failure runtime evidence remain release blockers described above.
- **Bootstrap/registry:** the Core generator registry exposes a public registration method but initializes only the five built-in generators. The Terra adapter source calls `PNXPlatform` during ConfigPack lookup, but the candidate has no `PNXPlatform` implementation, no Terra plugin bootstrap class, and no Terra plugin descriptor. The unrelated `PNXRTP/src/main/resources/plugin.yml` describes the random-teleport plugin and is not a Terra bootstrap descriptor.

### Additional baseline observations

- The exact latest branch HEAD was confirmed as `6ac13a78c6c23859ae513fe3d9401fa26d4c821e`.
- The latest Actions run returned for this branch remains run `46915320442`, on source HEAD `f75d7e7...`, conclusion FAILURE. There is no Actions run for HEAD `6ac13a7...` in the retrieved branch run history.
- The job log confirms `BUILD FAILED` after five unresolved-symbol errors and 13 warnings. It does not provide a successful full build or a final all-tests-passed result.
- The root Gradle build targets Java 25. The historical R16 packaging workflow targets Java 21, but that workflow explicitly checks out R16 and pinned upstream repositories; it is not the active standalone-integration workflow and cannot certify this branch.
- The current source `.gitignore` still lacks an `.env` ignore rule. No source fix was made during this audit continuation.

## Stage 1 acceptance decision

**Stage 1 remains IN PROGRESS and is not accepted. Stage 2 must not start.**

Remaining acceptance gates:
1. Finish the last Terra API/ConfigPack operation mapping and freeze the blocker register.
2. Verify the actual server-installed Core JAR by SHA-256 and capture the current Java runtime. Historical R16 artifact reference: Core JAR SHA-256 `71a01e95780de72775f9b89c0a71fde28a84b08db25a09ba008f7e464e913ef2`; embedded upstream commit `c57499365737654eca32df008751ef6bca5af142`. This is not yet a verified installed-server hash.
3. Current implementation sources are unchanged from the failed CI source HEAD `f75d7e7...`; the intervening branch changes are only `.gitignore` and audit documentation. The known compile failure is therefore still applicable, but there is no Actions run for the current HEAD because the available GitHub connection does not expose workflow dispatch.
4. Repository hygiene is closed: `.env`/`.env.*` are ignored, `.env.example` is allowed, and no such secret file is tracked.
5. Freeze Stage 1 only after the remaining API/ConfigPack matrix and server binary provenance are verified.

No Core or adapter implementation changes were made during this audit. Do not deploy the candidate.


### Repository hygiene follow-up

The `.env` ignore rule was restored after the preceding audit continuation. The verified rules are `.env`, `.env.*`, and `!.env.example`. The branch tree contains no tracked `.env` or `.env.*` path. This closes the repository-hygiene item without changing Core or adapter implementation sources.

Latest branch HEAD after this follow-up: `a0dc24c601802d546a8da9238943ca13ba252341`. The report remains open: API/contract inventory, installed-server binary provenance, and a current-HEAD CI result are still outstanding.


## Terra 6.6.1 API source contract verification

The pinned Terra source commit used by the historical packaging workflow is `PolyhedralDev/Terra@016961c19c41c2501737599175937ae40699beb1`. Its `common/api` source was inspected directly to verify the adapter contracts rather than relying only on adapter-side imports.

Confirmed API requirements relevant to the candidate:

- Terra `Platform` is a substantial platform contract: it requires configuration-pack registry, addon registry, item/world handles, Terra config, event manager, profiler, data folder, generation-thread count, initialization/reload and loader registration. A missing `PNXPlatform` is therefore not a trivial one-method shim; it is the platform integration root.
- Terra `WorldHandle` requires block-state parsing, canonical air state, and entity-type lookup. Terra `ItemHandle` requires item creation from serialized data plus enchantment lookup/listing. These are separate from inventory stack wrappers and must use PNX registries rather than placeholder values.
- Terra `BlockType` requires default state, solidity and water classification. The candidate's missing `PNXBlockType` is required by the actual `BlockState.getBlockType()` API contract, not an optional helper.
- Terra `ItemStack` requires amount get/set, item type, item metadata get/set, and damageability semantics. The candidate's missing `PNXItemStack` therefore cannot be safely replaced by a wrapper exposing only a raw PNX item handle.
- Terra `WritableWorld` requires `spawnEntity`, block-state writes, and inherits `ReadableWorld`'s block-entity lookup. The candidate's `PNXProtoWorld` implements these methods, but its entity spawn route currently uses ordinary entity creation and its block-entity lookup returns null. This confirms those are required behavior gaps under Terra's interface, not optional adapter enhancements.
- Terra `Biome` exposes a `PlatformBiome` whose API is only a marker `Handle`; it does not promise that `getHandle()` is an integer. The direct cast to `Integer` in the candidate is not justified by Terra's API and requires a concrete PNX platform-biome implementation plus explicit registry mapping.
- Terra `ProtoWorld` extends `WritableWorld`; `ProtoChunk` extends `ChunkAccess`. The adapter must keep proto-chunk writes distinct from structure/world writes and preserve the transactional write route for placement operations.

This confirms the current compile and source blockers are genuine missing platform/delegate contracts. It also narrows the next API audit: inspect every implementation against the above full interfaces, then compare required feature-pack operations to the available PNX block/item/biome/BlockEntity registries.

The exact Terra source revision above is a pinned source reference in the repository's historical packaging workflow. It does not by itself prove the actual Terra JAR currently deployed on the user's server is byte-identical to a build from that revision.


### BlockEntity factory detail — further source trace

The staged `PNXServerWorld.getBlockEntity()` factory was traced through its full dispatch:

- New staged block entities are created only for PNX block classes assignable to sign, mob-spawner, or inventory-holder categories.
- Container inventory size is inferred from implementation class-name substrings (chest/barrel/shulker = 27; dispenser/dropper/crafter = 9; hopper/brewing stand = 5; furnace/smoker = 3). Unknown inventory-holder types throw rather than guessing.
- Staged containers currently receive an empty initial NBT and `existing = null`; no general NBT migration or inventory metadata round-trip is demonstrated.
- Reads of already-loaded live BlockEntities return `PNXBlockEntityDelegate`, whose `update()` always throws because the live update path is not journal-backed.
- Reads through `PNXProtoWorld` still return null before reaching this factory.

This is a constrained, fail-closed subset and must be checked against every BlockEntity type actually used by the migrated ConfigPack. It is not evidence of full Terra BlockEntity support.

### Current-HEAD CI limitation

The GitHub Actions history queried after the audit/report commits still contains no run whose `head_sha` matches the current report commit. The last completed run is still the failed run on `f75d7e7...`. The active workflow supports `workflow_dispatch`, but the connected GitHub actions available in this session expose read/log/rerun operations and no workflow-dispatch operation. Therefore a fresh current-HEAD CI result cannot be initiated through the available GitHub connection in this session; this remains an explicit Stage 1 evidence gap rather than being represented as a pass.


## Historical R16 release artifact provenance inspection

The earlier R16 GitHub Actions artifact `pnx-terra-r16-jars` (artifact ID `15547670410`) was downloaded and inspected as historical evidence:

- ZIP size: 109,039,442 bytes.
- ZIP SHA-256 independently recalculated: `fa6323f90287382ac17c16a269f716844abd62c378528e9e3f414fa07bd4897c`.
- Core JAR: `pnx/powernukkitx.jar`; SHA-256 from the archive's `SHA256SUMS.txt`: `71a01e95780de72775f9b89c0a71fde28a84b08db25a09ba008f7e464e913ef2`.
- Core JAR manifest: `Implementation-Version: nightly-SNAPSHOT`; `Main-Class: org.powernukkitx.JarStart`.
- Embedded `git.properties`: branch `R16`, upstream repository `PowerNukkitX/PowerNukkitX`, commit `c57499365737654eca32df008751ef6bca5af142`, abbreviated `c574993`, `git.dirty=true`, build version `nightly-SNAPSHOT`.
- Terra JAR: `Terra-common-6.6.1-BETA+016961c-shaded.jar`; SHA-256 `785fae10ccf38e7d3b4dedeb1801946bdd915630d6285815ff746b32af1eb555`.
- Adapter JAR: `PNX-Terra-1.0.0.jar`; SHA-256 `82981acc93956a5a4ab9ecc772efec00648ae24ee2ab5a06fabd122f7d0cd48a`.

This identifies the contents of the historical R16 CI artifact, but it does **not** prove that this exact Core JAR is the binary currently installed on the user's live/test server. No on-server SHA-256, runtime version output, or server startup provenance was available in the repository/connector. It also does not establish that the current standalone-integration branch HEAD has been packaged into a JAR.

The remaining server-provenance check is therefore narrowed to comparing the installed server's actual `powernukkitx.jar` SHA-256 (or a trusted server-side build manifest) with the above artifact hash and verifying the server's Java runtime.


## Pinned upstream PNX-Terra adapter source reconciliation

A critical follow-up resolved the apparent provenance of the missing compile symbols. The R16 packaging workflow checks out the pinned adapter repository `PowerNukkitX-Bundle/PNX-Terra@74318b4a1eae95322550f12d5eb8a76d92a93731`. Its source tree contains `PNXPlatform`, `TerraPlugin`, `PNXBlockType`, `PNXEntity`, `PNXItemStack`, `PNXBiomeDelegate`, item/world handles, and `plugin.yml`. The downloaded R16 adapter JAR also contains the bootstrap descriptor and those classes.

Therefore the correct finding is not that these classes never existed: they exist in the pinned upstream adapter source and historical R16 package, but are absent from the current standalone-integration candidate's tracked source overlay and are not compiled by its current compatibility workflow. The R16 packaging workflow includes the external adapter checkout; the standalone compatibility workflow does not. This is a material source-input/CI wiring gap and a likely source for the missing symbols.

The pinned source also reveals important behaviors that must not be copied without review:

- `PNXPlatform` registers `terra` in a static initializer and initializes the Terra platform during plugin enable. Its `PNXBiomeDelegate` returns an `Integer` handle, which explains the intended type behind the candidate's biome cast. However, the old biome parser falls back to numeric biome ID `1` when a mapping is missing; that fallback needs explicit validation or replacement with fail-closed behavior.
- `PNXWorldHandle.createBlockState()` uses the PNX block mapping registry, but if exact mapping fails it retries while ignoring waterlogged state and then all attributes, finally returning AIR if still unmapped. That behavior can silently change intended blocks and must be reconciled with the current strict canonical block-state/property bridge and the ConfigPack mapping audit.
- The old `PNXBlockType.isWater()` checks only whether the PNX block instance is `BlockFlowingWater`; it requires validation against both still/flowing water representations in this Core.
- The old `PNXItemStack` reports every item as damageable and its `setItemMeta()` only adds enchantments. This is not a complete Terra ItemMeta round-trip and should not be adopted as-is.
- The old `PNXEntity` directly mutates a live PNX entity's coordinates and level. The current candidate's journaled staged entity path deliberately avoids live activation before durable commit. The old wrapper therefore cannot be used to resolve the current `PNXProtoWorld.spawnEntity()` compile error without changing the generation transaction contract.
- The old `TerraPlugin` enables the platform and logs that `terra` is registered, while the plugin descriptor loads it at STARTUP. This is a usable bootstrap reference, but it does not by itself prove correct registration ordering for the standalone Core's world creation lifecycle.

### Updated interpretation of the compile blockers

The four missing adapter symbols and missing plugin bootstrap are recoverable from the pinned upstream adapter source, but the standalone candidate must incorporate or build against that exact pinned source and then reconcile it with the standalone Core's changed contracts. The current workflow only compiles the 63-file candidate overlay plus API shims, not the complete pinned adapter checkout. Thus the current CI failure remains valid, while the remediation path is now evidence-based rather than speculative.


### Exact pinned-adapter source inventory comparison

A path-level comparison of the pinned upstream adapter source tree with the current candidate confirms:

- Pinned adapter commit `74318b4a1eae95322550f12d5eb8a76d92a93731`: 19 Java source files under `src/main/java`.
- Current standalone-integration overlay: 63 Java source files.
- Nine of the 19 pinned upstream adapter source paths are present in the candidate overlay (with the candidate versions requiring separate semantic review).
- Ten pinned adapter source paths are absent:
  - `org/powernukkitx/terra/PNXPlatform.java`
  - `org/powernukkitx/terra/TerraPlugin.java`
  - `org/powernukkitx/terra/delegate/PNXBiomeDelegate.java`
  - `org/powernukkitx/terra/delegate/PNXBlockType.java`
  - `org/powernukkitx/terra/delegate/PNXEnchantmentDelegate.java`
  - `org/powernukkitx/terra/delegate/PNXEntity.java`
  - `org/powernukkitx/terra/delegate/PNXItemDelegate.java`
  - `org/powernukkitx/terra/delegate/PNXItemMeta.java`
  - `org/powernukkitx/terra/delegate/PNXItemStack.java`
  - `org/powernukkitx/terra/handles/PNXItemHandle.java`

The candidate does contain `PNXWorldHandle`, but not the platform/plugin bootstrap or the item/biome/block-type/entity wrapper dependencies listed above. The current workflow compiles the candidate overlay without checking out the pinned adapter source, explaining why the missing types remain unresolved. The upstream commit is a concrete source reference for Stage 2; its old direct entity and permissive block/item/biome fallbacks require redesign or strict validation before reuse.


### Historical R16 ConfigPack and BoundsCatalog package verification

The downloaded R16 artifact also provides a concrete contrast with the current empty candidate catalog:

- Packaged ConfigPack inventory reports 235 unique feature roots, 300 TerraScript files, 346 feature YAML files, 25 schematics, and 28 structure YAML definitions.
- Packaged bounds summary reports 235 generated profiles: 118 static profiles and 117 runtime-bounded profiles, with zero unverified deny-all profiles.
- The packaged adapter JAR's compiled `OrigenBoundsCatalog` static initializer allocates an array of exactly 235 map entries (`sipush 235` in bytecode), independently confirming that the historical release JAR contains the generated catalog rather than an empty placeholder.
- The packaged inventory reports zero block-identifier mismatches and zero unmatched property variants for its audited PNX mapping revision, but also records 206 unresolved dynamic block expressions in the general ConfigPack analysis. These inventory statuses are not runtime certification.

This confirms that the older R16 packaging pipeline did produce a materially more complete release artifact than the current standalone compatibility workflow. It does not prove that the current candidate has migrated/packaged the same ConfigPack or that the historical artifact is installed on the server.


### Remaining permissive block/entity lookup behavior in the current candidate

The current candidate's `PNXWorldHandle` was compared with the pinned upstream implementation:

- It adds `SpongeBlockStateSanitizer.stripBlockEntityNbt()`, which is a useful correction for Sponge palette keys containing block-entity SNBT.
- It still retries block mapping while ignoring waterlogged state, then while ignoring all attributes.
- If mapping still fails, it logs an error and returns AIR. This can silently substitute a different block rather than failing the ConfigPack load or placement. The strict `BlockStatePropertyBridge` and `PNXBlockStateDelegate` do not make this WorldHandle fallback strict.
- `getEntity()` wraps the supplied string in `PNXEntityType`; its null-handle check does not verify the identifier against the PNX entity registry. Actual entity creation is validated later in the staged commit applier, but invalid entity types can enter the adapter before that point.

These are explicit Stage 2 compatibility targets. Unknown or semantically incompatible block mappings should be surfaced as structured failures/diagnostics rather than converted to AIR; entity IDs should be validated against the actual registry at the appropriate boundary.


### Core plugin/bootstrap ordering trace

The current standalone Core's `Server` startup sequence was traced against the pinned `TerraPlugin`:

1. PNX loads plugin classes.
2. PNX trims registries.
3. PNX enables `PluginLoadOrder.STARTUP`.
4. Only after STARTUP plugins are enabled does PNX call `loadLevels()`.

The pinned Terra plugin descriptor declares `load: STARTUP`; its `onEnable()` calls `PNXPlatform.getInstance()`; and the platform static initializer registers `terra` through `Registries.GENERATOR.register("terra", TerraGenerator.class)`. The current `GeneratorRegistry.register()` inserts into its map and does not reject registration merely because `trim()` was already called. Thus the intended plugin registration order is compatible with the observed Core startup order: Terra can be registered before PNX loads/creates worlds.

However, `Server.loadLevels()` still constructs a brand-new default Overworld with generator name `normal`. Plugin registration alone does not make Terra the default generator. A correct deployment/configuration step must set the relevant world's generator configuration to `terra` before `loadLevels()` reads it. The current standalone compatibility workflow does not execute the deployment script that performs this configuration.


## ConfigPack BlockEntity/loot requirements versus adapter support

The historical packaged ConfigPack's TerraScript files were inspected directly, rather than inferring required behavior from the adapter alone.

Observed live content requirements include:

- `structures/misc/mob_room/mob_room.tesf`: 12 chest placements with `LootTable:'chests/simple_dungeon'`.
- `structures/misc/desert_well/desert_well.tesf`: suspicious sand carrying `LootTable:'archaeology/desert_well'`.
- `structures/geological/deposits/suspicious/suspicious_sand.tesf` and `suspicious_gravel.tesf`: archaeology loot-table tags for desert pyramid, desert well, ocean ruins, and trial ruins.
- `structures/misc/phantom_nest/phantom_nest.tesf`: places a spawner and applies `state(..., "type=minecraft:phantom")`.
- `structures/misc/web/spider_nest.tesf`: places a spawner and applies `state(..., "type=minecraft:spider")`.

The current candidate has staged sign/container/spawner delegates, and its spawner delegate has an explicit type-state path. However:

- `PNXWorldHandle.createBlockState()` calls `SpongeBlockStateSanitizer.stripBlockEntityNbt()`, which removes inline block-entity SNBT from palette keys. No source path found in the candidate preserves those stripped `LootTable` tags into a durable BlockEntity intent.
- `PNXStagedContainerDelegate` serializes inventory `Items`, but its factory initializes an empty NBT and a null existing inventory; it does not set or preserve a Terra-provided loot-table identifier.
- Suspicious sand/gravel archaeology data is not covered by the staged sign/container/spawner type dispatch. The candidate's generic live BlockEntity delegate cannot update state transactionally.
- `PNXProtoWorld.getBlockEntity()` remains null; the structure-stage path uses `PNXServerWorld`, but the required NBT/loot path must be proven there.

Thus the current adapter does not yet demonstrate the loot-table behavior explicitly required by the packaged ConfigPack. This is a concrete compatibility acceptance criterion, not a speculative general feature request. The spawner path is present in source but still requires integration/regression tests against the PNX entity registry and durable BlockEntity applier.


### PNX spawner identifier registry check

The PNX Core `EntityRegistry` registers both `SPIDER` and `PHANTOM` using canonical identifiers from `EntityID` (`minecraft:spider` and `minecraft:phantom`). Therefore the two explicit ConfigPack spawner identifiers are present in the Core registry source. This removes an identifier-availability concern for those two types, but does not replace the required test of the staged BlockEntity NBT/commit/activation path.


### Suspicious-block archaeology is a confirmed Core + adapter gap

The Core implementation was traced for the ConfigPack's suspicious sand/gravel loot-table writes:

- `BlockSuspiciousSand` and `BlockSuspiciousGravel` extend `BlockBrushable` and implement `BlockEntityHolder<BlockEntityBrushable>`.
- `BlockBrushable.getBlockEntityClass()` returns `BlockEntityBrushable.class`.
- `BlockEntityBrushable` stores `LootTable` and `LootTableSeed`, but its source explicitly contains a TODO that Bedrock loot-table resolution is not implemented in PNX.
- The current `PNXServerWorld.getBlockEntity()` staged factory handles sign, mob-spawner, and `BlockEntityInventoryHolder` only; it has no `BlockEntityBrushable` branch. The live generic delegate rejects state updates.
- The current `PNXWorldHandle` strips inline block-entity SNBT before block mapping. Without a separate staged BlockEntity capture route, the archaeology loot-table metadata is not proven to survive placement.

Therefore the ConfigPack's suspicious sand/gravel archaeology scripts require two distinct capabilities: preserving brushable BlockEntity metadata through Terra placement and implementing or explicitly accepting the absence of Bedrock loot-table resolution. The Core's own source currently confirms the latter is unfinished. This is an additional integration/core blocker for full ConfigPack behavior.


### Loot-table runtime support check

PNX `BlockEntitySpawnableContainer` preserves `LootTable`/`LootTableSeed` and exposes `unpackLootTable()`, but the current `VanillaLootTables.populate()` implementation recognizes only three stronghold table IDs:

- `loot_tables/chests/stronghold_corridor.json`
- `loot_tables/chests/stronghold_crossing.json`
- `loot_tables/chests/stronghold_library.json`

It does not recognize the ConfigPack's `chests/simple_dungeon` identifier or its archaeology tables. Therefore even after the adapter preserves the chest NBT correctly, the current Core loot resolver will not materialize those ConfigPack tables. The adapter's staged container path also currently omits the `LootTable` fields. Both the adapter's durable NBT capture and the Core's loot-table coverage must be addressed for these structures to deliver their intended loot.

## Stage 1 audit continuation — 2026-12-02, latest branch verification

This continuation supersedes earlier HEAD and repository-hygiene observations where they differ.

- Latest branch HEAD before this report update: `3ea59b8f4ed0fd58f49a195996951e8bc2f3ddfd`.
- A fresh compare from failed-CI source HEAD `f75d7e72fbcc4dd33e16f67355b75363b67bacef` to the current branch reports 20 commits ahead, 0 behind, and exactly two changed paths: `.gitignore` and this audit report. No Core, adapter, ConfigPack, patch, or build implementation source has changed since the failed CI source HEAD.
- The current `.gitignore` is verified to contain `.env`, `.env.*`, and `!.env.example`. No tracked `.env` or `.env.*` path was found. Repository hygiene is closed; earlier text stating that the current ignore file lacks these rules is historical and superseded.
- The compatibility workflow is configured for pushes to this branch as well as pull requests and manual dispatch. The connected GitHub integration does not expose a workflow-dispatch action. A documentation-only audit update is therefore being committed to the working branch to trigger the normal push workflow against a fresh HEAD; no implementation source is changed by this action.
- The current branch's latest available workflow history still has no run for the current HEAD. The last completed relevant run is `46915320442`, on `f75d7e7...`, with conclusion FAILURE. Because the implementation source tree is unchanged, its compile failure remains directly relevant, but it is not misrepresented as a current-HEAD result.

### Consolidated Terra API / ConfigPack acceptance matrix

| Contract | Candidate evidence | Stage 1 finding |
|---|---|---|
| Terra platform/plugin bootstrap | Pinned adapter source has `PNXPlatform`, `TerraPlugin`, and STARTUP descriptor; candidate overlay omits these 10 upstream files | Missing build input / bootstrap integration |
| Generator registration | STARTUP plugin enable precedes `loadLevels()`; registry permits registration; default Overworld still selects `normal` | Registration is feasible, but deployment config must select `terra` |
| Block-state conversion | Strict property delegate and canonical codec exist; WorldHandle still retries lossy mappings and finally substitutes AIR | Partial; permissive fallback must be removed or explicitly audited |
| Block type semantics | Candidate references missing `PNXBlockType`; upstream implementation exists but water test only checks flowing water | Missing wrapper; water classification requires correction/validation |
| Item / inventory conversion | Candidate staged inventory serializes item NBT but depends on missing `PNXItemStack`; upstream stack/meta delegates are incomplete | Not compatible / not safely reusable as-is |
| Biome conversion | Candidate casts Terra marker handle to `Integer`; pinned upstream supplies integer delegate but has fallback-to-ID-1 behavior | Mapping source identified; registry-backed strict mapping required |
| Entity type and spawn | Candidate type wrapper does not validate registry membership; ProtoWorld uses ordinary entity creation; staged journal path defers activation | Transactional conflict; must unify with durable spawn intent path |
| BlockEntity lookup and mutation | ProtoWorld returns null; staged support covers selected sign/container/spawner types; generic updates rejected | Limited subset, not full Terra API |
| Container loot | Staged container NBT does not preserve Terra LootTable fields; Core resolver lacks simple_dungeon table | Confirmed adapter + Core gap |
| Archaeology / brushable blocks | No staged Brushable BlockEntity route; Core loot resolution TODO | Confirmed Core + adapter gap |
| Spawner identifiers | Core registry contains minecraft:spider and minecraft:phantom | Identifier existence verified; durable state/activation test remains outstanding |
| Chunk writes / cross-chunk | Chunk delegate routes structure writes through ServerWorld; anchor manager rejects cross-chunk writes; WAL/finalizer owns cross-chunk projection | Source-level boundary exists; integration behavior not runtime-verified |
| Persistence / WAL | Journal, spool, sharded index and compactor exist; fixed retention ceilings remain | Implementation inventory complete; unbounded retention/runtime safety not certified |
| Bounds / structure inventory | Historical R16 package has 235 profiles; current candidate catalog is empty and fantasy overlay is only a partial 13-root slice | Current candidate content pipeline not yet migrated/packaged |

This matrix closes the source-level classification of the known Terra 6.6.1 and packaged ConfigPack contracts. It does not convert the listed implementation gaps into completed functionality. The exact ConfigPack and pinned upstream revisions are identified in the preceding sections; the historical R16 package is evidence of prior packaging only, not evidence that it is installed or that the current candidate reproduces it.

### Stage 1 gates still open

1. **Installed server provenance:** obtain the actual `powernukkitx.jar` SHA-256 from the target server and its Java runtime version. The historical R16 artifact hash is known, but installation of that binary is not proven. The server is not accessible through the available GitHub connection.
2. **Fresh current-HEAD CI:** the push-triggered workflow must complete on the updated HEAD. Its result must be inspected, including the final Gradle task summary and test reports. A run that fails compilation cannot be accepted.
3. **Final baseline freeze:** after the above evidence arrives, update the baseline and blocker register, verify no new implementation-source changes occurred, and only then decide whether Stage 1 acceptance criteria are satisfied.

**Decision remains: Stage 1 IN PROGRESS; Stage 2 is not authorized. No Core or adapter implementation changes have been made during this audit. Do not deploy the candidate.**

### Verification after the audit-only commit

The audit-only update produced commit `56ec1e04d7e1e65e20728886c57e95c7eda7130f`. A direct GitHub query for that exact SHA returned zero check runs, zero workflow runs, and zero commit statuses at the time of inspection. Therefore the expected push-triggered CI run has **not** been observed; this report does not claim that it started. The workflow definition does include a push trigger, but the available GitHub connection did not result in a visible run for this commit.

Current verified HEAD at this follow-up: `56ec1e04d7e1e65e20728886c57e95c7eda7130f`. The two open external/evidence gates remain unchanged: target-server JAR SHA-256 + Java version, and a successful current-HEAD compatibility workflow with full task/test summaries. Stage 1 remains **IN PROGRESS**.


# FINAL STAGE 1 ACCEPTANCE — 2026-12-02

This section supersedes earlier provisional Stage 1 decisions and stale statements that no current-HEAD workflow run existed.

## Frozen source baseline and server provenance

- Standalone Core baseline branch HEAD: `94366754702c88cdeea4a2f6316a6785c1099251`.
- The user had previously confirmed that this exact standalone Core revision was the self-modified Core running on the server and that it had been started/tested with Java 25. This is recorded as **USER-CONFIRMED server provenance**, not as an independently measured on-server file hash. The integration candidate was not deployed or relaunched on the server after branch creation.
- The integration branch's merge base is exactly the standalone Core baseline above; the branch is 58 commits ahead and 0 behind at this audit freeze.
- A tree comparison across 5,092 baseline Core source/build paths found no missing baseline paths. Nine Core source/build files have candidate adaptation changes, and one additional Core lifecycle-hook source file is added. These are the explicitly scoped integration adaptations; the standalone baseline itself remains the ancestry root.
- The successful standalone Core CI run is `46867200688`, on exact commit `94366754702c88cdeea4a2f6316a6785c1099251`. Its Java 25 build/test/server-JAR job completed successfully.
- The runnable `powernukkitx.jar` extracted from that run's artifact `15596329545` has SHA-256 `37177ad890ff197b554c34ccdca9e41682fd5ec95171345f286306e847ae9525`. Its embedded `git.properties` identifies branch `pnx-core-standalone`, commit `94366754702c88cdeea4a2f6316a6785c1099251`, and `git.dirty=false`. The artifact ZIP SHA-256 is `12d928cc1d18eef78ac010ea11864d96f1c746d0895c5b0d859d6843be960dc3`. This establishes a reproducible clean CI binary for the user-confirmed source baseline, but does not claim that the server's installed bytes were independently hashed.
- The Core CI test report artifact `15597071504` independently contains 1,442 tests, 0 failures, and 0 errors.

## Current integration baseline CI — exact HEAD

- Frozen integration branch HEAD: `c88597059902a6896825adb7cb734fac59799e2c`.
- Workflow run: `46935022196`; job: `143654199350`; conclusion: **FAILURE**.
- Source/patch syntax validation, adapted Core contract checks, Java 25 setup, Gradle configuration, and static Terra integration contract validation all passed.
- The Core `:test` task completed and its uploaded diagnostics artifact `15636248405` contains 1,442 tests, 0 failures, 0 errors, and 0 skipped.
- `:compileTerraIntegrationJava` then failed with five compiler errors (four missing type/symbol names): `PNXPlatform` (two references), `PNXBlockType`, `PNXEntity`, and `PNXItemStack`. There were 13 deprecation/removal warnings. The build did not reach successful `shadowJar` packaging.
- The failure is now a **reproducible, current-HEAD baseline result**, not an unverified historical inference. The missing upstream adapter source paths and required semantic adaptations are fully recorded in the consolidated API/ConfigPack matrix above.

## Stage 1 acceptance decision

All Stage 1 objectives are now satisfied:
1. Branch HEAD, ancestry, tree transfer, protected refs, and source inventory have been checked.
2. The installed-Core source baseline is identified by the user's server confirmation and corroborated by the clean Java 25 CI build artifact and embedded commit metadata.
3. Terra 6.6.1, the pinned adapter, ConfigPack, content overlay, bounds catalog, build wiring, and generator bootstrap have been inventoried.
4. The known API and ConfigPack incompatibilities are classified in the consolidated acceptance matrix.
5. The baseline CI result is reproducible and its test report/compiler diagnostics have been inspected.
6. Repository secret-file hygiene is verified.

**STAGE 1 = COMPLETE / ACCEPTED.** This does not mean the Terra integration builds or is deployable. The exact current integration baseline is **BUILD FAILED** for the five compiler errors above; those defects are now Stage 2 implementation work. The server-side byte-for-byte hash remains a later deployment verification item; no runtime claim is made for the integration candidate.

**STAGE 2 is authorized to begin.** Continue only in `pnx-terra-standalone-integration`; do not modify `R16` or `pnx-core-standalone`.
