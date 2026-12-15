# Stage 1.1 — Source, Branch, Dependency and Baseline Inventory

**Status:** CERTIFIED — inventory and baseline map recorded. This closes mini-stage 1.1 only; it does not close main Stage 1 or authorize Stage 1.2 work to be marked complete.

**Inventory timestamp:** 2026-12-03 UTC  
**Repository:** `fjdjkd619-source/PNXRTP`  
**Working branch:** `pnx-terra-standalone-integration`  
**Inventory baseline HEAD:** `0bf1e95eb49dec6caf16d2b23097b239ee094c33`  
**Current branch HEAD after documentation-only inventory commits:** `3f3fc991ba81b7b56c30dc64f2ff3ac26cdaa2cf`  
**Previous integration candidate:** `6382510474ea49f6d7387a03770f31983916eb41`

## 1. Branch and revision map

| Role | Ref / revision | Observed state |
|---|---|---|
| Active integration and execution ledger | `pnx-terra-standalone-integration` @ `0bf1e95eb49dec6caf16d2b23097b239ee094c33` | Active; all project work stays here |
| Standalone PowerNukkitX Core baseline | `pnx-core-standalone` @ `94366754702c88cdeea4a2f6316a6785c1099251` | Read-only baseline for integration workflow |
| R16 | `R16` @ `b2a0b05aba07e1a467d41e6ab6782edcef14bbc0` | Read-only; not the active branch |
| Imported upstream PNX snapshot in this branch's root source tree | PowerNukkitX `beta` @ `7e92d94b01bd75fe0e8741f73fcaf05b924e8233` | Declared in `UPSTREAM_BASELINE.txt` and `PNXRTP_PNX_CORE_WORKLOG.md` |
| PNX-Terra adapter | `PowerNukkitX-Bundle/PNX-Terra` @ `74318b4a1eae95322550f12d5eb8a76d92a93731` | Exact checkout in integration workflow |
| Terra | `PolyhedralDev/Terra` @ `016961c19c41c2501737599175937ae40699beb1` | Terra 6.6.1-BETA; exact checkout in integration workflow |
| TerraOverworldConfig | `PolyhedralDev/TerraOverworldConfig` @ `445848bc9f9f28fab1d760f01f9a552d93944681` | Exact ConfigPack checkout in integration workflow |

### Baseline discrepancy identified and contained

Three PNX identifiers occur in different historical/current contexts and must not be conflated:

1. Root `UPSTREAM_BASELINE.txt` identifies imported upstream source snapshot `7e92d94...`.
2. Candidate `README.md` historical pinned-version section lists PNX 3.0.6 commit `c57499365737654eca32df008751ef6bca5af142`.
3. Current integration workflow and `verify-standalone-core-build.sh` use the exact standalone Core baseline `94366754702c88cdeea4a2f6316a6785c1099251`.

The active CI checkout explicitly uses item 3. Items 1 and 2 are recorded as source/history metadata; they are not substituted for the current integration baseline. Candidate README metadata should be reconciled in a later documentation-only correction after the baseline provenance has been reviewed. No source branch was moved or rewritten during this inventory.

## 2. Repository tree inventory

GitHub recursive tree for HEAD `0bf1e95...` returned **6,050 tree entries** (not truncated), comprising **5,547 files** and directory entries.

| Area | Files | Notes |
|---|---:|---|
| Root PNX source tree under `src/` | 5,090 | 5,046 Java files plus resources/data |
| PNX main Java | 4,757 | `src/main/java/org/powernukkitx` |
| PNX test Java | 273 | `src/test/java/org/powernukkitx` |
| PNX JMH benchmarks | 16 | `src/test/java/jmh` |
| Terra/adapter integration candidate | 357 | Overlay, tests, patches, scripts, pack, validation, history |
| Candidate Java sources/tests | 108 | Includes 31 Java files under candidate `tests/` |
| Candidate active patch directory | 41 | `.patch` files under candidate `patches/` |
| Candidate all `.patch` files | 55 | Includes patch-history material outside active patch directory |
| Candidate shell scripts | 29 | Apply/build/deployment/validation helpers |
| Candidate Python scripts | 12 | Inventory, migration, catalog and validation tooling |
| Candidate validation subtree | 112 | Scripts, fixtures and acceptance resources |
| Candidate history reports | 8 | Historical audit and coverage reports |
| Candidate content-pack subtree | 41 | Fantasy pack and manifest assets |
| Separate `PNXRTP/` plugin project | 4 | Maven plugin source, POM, plugin.yml and README |
| `AI mobs/` research (historical snapshot; removed 2026-12-15) | 14 | BDS binary/AI/trade research and tools, unrelated to the generator |
| `docs/` | 2 | World-generation requirements and WAL review |
| `reference/` (historical snapshot; removed 2026-12-15) | 2 | BDS research archive, unrelated to the generator |
| `upstream-ci/` | 9 | Imported upstream workflow snapshots, inert in this repo |

### PNX source package distribution

Main Java files in `src/main/java/org/powernukkitx` include:

- block: 1,517
- level: 715
- item: 713
- entity: 452
- event: 223
- command: 182
- education: 166
- network: 123
- utils: 120
- inventory: 89
- blockentity: 64
- registry: 50
- recipe: 38
- ddui: 31
- migration: 31
- plugin: 28
- config: 27

Other packages cover form, NBT, math, scheduler, scoreboard, resources, permissions, camera, language, dialog, API and runtime support.

## 3. Separate PNXRTP plugin inventory

The root `PNXRTP/` directory is a separate Maven plugin project and is not the PNX-Terra adapter.

- Plugin: `PNXRTP 1.1.0`
- Target API: PowerNukkitX 3.0.6 / API 3.0.6
- Compiler release: Java 21
- Maven dependency: `org.powernukkitx:server-local:3.0.6-SNAPSHOT`
- Dependency resolution uses a machine-local `${user.home}/storage/downloads/powernukkitx.jar` systemPath.
- Plugin metadata: `api: "3.0.6"`, `load: POSTWORLD`.
- Source entry point: `ru.leshaxarisha.pnxrtp.PNXRTP`.

The plugin README says its world chunk index is a startup snapshot; chunks generated after indexing are not automatically inserted in that version. It also distinguishes request attempts/queue acceptance from confirmed chunk completion. This is recorded as existing plugin behaviour, not changed in mini-stage 1.1.

## 4. Build system and dependency inventory

### Root PNX build

- Gradle wrapper: **9.9.3**.
- Wrapper distribution SHA-256: `4f2135b741f272acc88c168a52202a0a63fceee0cd61ee753da79694cd2b1e4b`.
- Root `build.gradle.kts` declares Java source/target compatibility and toolchain **25**.
- `PNXRTP_PNX_CORE_WORKLOG.md` also describes Java 25 as the standalone Core toolchain.
- `AGENTS.md` says Java 21. This is a repository instruction/configuration mismatch and is explicitly unresolved; the current integration workflow chooses Java 25 for standalone Core.
- Root `gradle.properties` sets Gradle heap to `-Xmx4g -Xms1g`, parallel execution, build cache and configuration cache.

### Selected pinned library versions from `gradle/libs.versions.toml`

| Dependency | Version |
|---|---|
| PNX game data | `r-26_u6-SNAPSHOT` |
| Bedrock protocol | `3.0.0.Beta8-SNAPSHOT` |
| Netty | `4.2.21.Final` |
| LevelDB | `1.1.0-PNX-3.1.0-SNAPSHOT` |
| LevelDB JNI | `0.1.0-SNAPSHOT` |
| Gson | `2.15.0` |
| Guava | `33.8.0-jre` |
| FastUtil | `8.5.19` |
| SnakeYAML | `2.7` |
| JUnit Jupiter | `6.1.3` |
| Mockito JUnit Jupiter | `5.24.0` |
| Lombok | `1.18.48` |
| Caffeine | `3.3.1` |
| OSHI | `7.8.0` |

The complete direct/transitive dependency declarations remain authoritative in `gradle/libs.versions.toml`, root `build.gradle.kts`, and the separate Terra/adapter Gradle builds.

### Integration toolchain

- Terra 6.6.1 build is set up under Java 21.
- Standalone Core is checked out at exact ref `943667...` and built under Java 25.
- The adapter is compiled as part of the integration build against the standalone Core and pinned Terra.
- The integration script checks exact HEADs for PNX, Terra and adapter before building; it contains narrowly scoped Terra build compatibility edits in the disposable CI checkout.
- Integration workflow checks out pinned TerraOverworldConfig, migrates it, applies the fantasy overlay, regenerates the bounds catalog and applies Stage 1–48 before compiling.

## 5. Terra/adapter overlay inventory

The candidate directory is an overlay, not a full checkout of the three upstream projects.

- `source/`: 108 Java files, including Terra platform/adapter, generator, cross-chunk scheduler, journal, block-state bridge, bounds catalog and lifecycle code.
- `patches/`: 41 active patch files; the wider candidate contains 55 patch files including historical/supplemental material.
- `tests/`: 31 Java test files.
- `content-pack/`: 41 files; fantasy overlay includes 12 biome YAML files, 13 feature definitions and 13 structure `.tesf` files plus manifest/README/script assets.
- `validation/`: 112 files, including static audits, bounds generation, contract checks, JAR probes and deployment validation.
- `deployment/`: deployment script and README.
- `history/`: original archives, duplicate/experimental patches and reports.

The current main integration workflow is `.github/workflows/standalone-terra-compat.yml`. It performs exact checkout/provenance checks, ConfigPack migration, Stage 1–48 patch application, full Terra/Core/adapter compile/package, JAR catalog acceptance, deployment-layout/world-config validation and artifact upload.

## 6. WAL/journal file inventory — location and existing declared limits only

This section is an inventory for Stage 1.1, not the Stage 1.2 design audit.

Key source files:

- `PlacementJournal.java` — WAL framing, append/recovery, retained event history, placement and identity indexing, checkpoint/compaction orchestration.
- `JournalShardedIndex.java` — disk-backed derived index, one shard materialized per operation.
- `JournalEventSpool.java` — disk-backed scratch event spool.
- `JournalEventExternalCompactor.java` — bounded-run external sort/dedup compactor.
- `JournalCheckpoint.java` — checkpoint serialization/publication.
- `JournalCompactionMarker.java` — compaction recovery marker.
- `PnxGenerationJournalRuntime.java` — PNX runtime integration.
- `RuntimeCloseSequence.java` — aggregate shutdown lifecycle.

Current source constants observed in the checked-in overlay:

| Component | Declared limit / behaviour |
|---|---|
| PlacementJournal | 25,000 retained placements; 64 MiB retained placement payload |
| PlacementJournal | 100,000 started/completed anchors, 100,000 applied chunks, 100,000 entity UUID owners |
| PlacementJournal | 250,000 placement-to-target index entries; max 256 target chunks per placement |
| PlacementJournal | 450,000 retained events; 256-byte world key; 32 MiB aggregate identity bytes |
| JournalShardedIndex | 4,096 shards; max 4,096 entries and 80 MiB per shard; 64 GiB total index disk quota |
| JournalShardedIndex | Derived index is rebuilt from validated authoritative WAL/checkpoint history; one shard is materialized at a time |
| JournalEventSpool | Max 5,000,000 events, 16 GiB spool, 64 MiB per event; scratch file deleted on close |
| JournalEventExternalCompactor | 16,384 records / 64 MiB per in-memory run; merge fan-in 2; max 5,000,000 input events |

Observed implementation shape: `JournalShardedIndex` has no persistent in-memory map cache field; each get/put materializes a bounded `TreeMap` for one shard. `PlacementJournal` retains counters/limits and delegates persistent placement/target indexes to the disk-backed store. The WAL/checkpoint is documented as authoritative; the shard index is derived. The event spool is scratch data, not an authoritative recovery source.

**Carry-forward to mini-stage 1.2:** determine whether these combined count/byte/disk quotas, shard materialization peaks, spool/compactor limits, restart rebuild costs and fail-closed capacity behaviour form an acceptable storage policy for the intended world scale. Do not interpret this inventory as proof of unlimited or effectively endless-world capacity. The current source explicitly has finite fail-closed ceilings.

## 7. Existing validation evidence and current CI state

### Historical/current evidence must be tied to exact HEAD

- On previous integration HEAD `6382510474ea49f6d7387a03770f31983916eb41`, all three workflows completed successfully:
  - main integration run `46992576418`;
  - standalone Core overlay compile `46992576310`;
  - PNX Core overlay CI v2 `46992576367`.
- On current HEAD `0bf1e95...`, standalone Core overlay compile run `46993870069` completed SUCCESS.
- On current HEAD `0bf1e95...`, PNX Core overlay CI v2 run `46993870034` completed SUCCESS.
- On inventory baseline HEAD `0bf1e95...`, main integration run `46993869949` was IN PROGRESS at inventory capture. Exact branch/Core/Terra/adapter/ConfigPack checkouts, clean checkout/provenance verification, ConfigPack migration/catalog generation and Stage 1–48 patch application had succeeded; full compile/package and subsequent JAR/deployment steps were still running. This was an automatically triggered baseline workflow, not execution/acceptance of mini-stage 1.5.
- Documentation commits created this inventory report and updated the master ledger; current branch HEAD is `3f3fc991...`. Their push automatically queued fresh CI runs: integration run `46994599383` QUEUED, standalone Core overlay compile run `46994599431` PENDING, PNX Core overlay CI v2 run `46994599457` IN PROGRESS at the latest status capture. These automated runs are recorded as branch health signals only, not as starting mini-stage 1.5.

A successful previous HEAD does not replace verification of the current HEAD. No live PNX server was launched for this inventory.

## 8. Known blockers and discrepancies discovered

1. **Baseline labels:** root source snapshot, historical candidate README PNX pin, and current standalone Core CI pin are different revisions/roles. Current CI uses the standalone Core baseline; candidate README needs reconciliation.
2. **Java policy:** AGENTS.md says Java 21, root Gradle build and standalone Core worklog say Java 25, and integration CI intentionally builds Terra with Java 21/Core with Java 25.
3. **WAL capacity:** finite count/byte/disk quotas are explicit. Safe long-horizon policy, practical capacity and behavior at quota require Stage 1.2 analysis.
4. **Runtime evidence:** no current live-server Terra attachment, real chunk generation, restart/replay or long-soak evidence is established by this inventory.
5. **Fantasy content scope:** current overlay is a partial content slice, not the complete medieval/fantasy master catalogue.
6. **Bounds evidence:** current recorded inventory has 235 roots, 118 statically verified and 117 runtime-bounded profiles; runtime-bounded is not static proof. The inherited upstream ConfigPack has 206 dynamic block expressions not statically resolved by the analyzer.
7. **Separate PNXRTP plugin:** its Maven systemPath points to a local jar path and README documents startup-snapshot chunk indexing; it is a separate component from PNX-Terra.

## 9. Stage 1.1 acceptance checklist

- [x] Active branch and exact HEAD recorded.
- [x] Protected working boundaries rechecked: R16 and pnx-core-standalone remain untouched.
- [x] Root PNX source origin and file inventory recorded.
- [x] Standalone Core, Terra, adapter and ConfigPack exact CI revisions recorded.
- [x] Build systems, wrapper, Java-version policy and key dependency versions recorded.
- [x] Terra/adapter overlay, patch, test, script, validation and content inventories recorded.
- [x] Separate PNXRTP plugin project identified and inventoried.
- [x] Existing blockers and documentation/baseline discrepancies recorded.
- [x] Reproducible CI checkout/patch baseline identified; current run status recorded without overclaiming.
- [x] Documentation-only inventory commits and their current branch HEAD recorded; automatic CI runs are explicitly not counted as mini-stage 1.5.
- [x] Findings persisted in this report and linked from the master execution ledger.

**Mini-stage 1.1 result: CERTIFIED.** This is an inventory/documentation certification only. It does not certify WAL policy, source stabilization, full build on current HEAD, runtime operation or the overall Stage 1.
