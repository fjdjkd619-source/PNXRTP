# PNXRTP completion roadmap

This is the active order. Historical design and evidence are retained in `PROJECT_EXECUTION_LEDGER_10_STAGES.md`, `PROJECT_DOSSIER_MASTER.md`, `PNX-Terra-stages1-36-unified-candidate/`, and `validation/`.

## Current gates

| Gate | State | Exit evidence |
|---|---|---|
| A. Reproducible environment | PARTIAL | Toolchains are installed and cached builds work. Clean dependency resolution across all pinned repos remains unproven. |
| B. Integrated artifacts | PASS (candidate) | Matching Core/Terra/Adapter compile and shaded jars; repeatable clean build still open. |
| C. API/contracts | PARTIAL | Focused adapter, WAL, parser, loader and guard tests pass; full Core/Adapter suites must be rerun after final source changes. |
| D. ConfigPack/bounds | STATIC PASS | Stage50 inventory/bounds validation passed. Runtime structure placement is not implied. |
| E. WAL/durability | PARTIAL | WAL contracts and controlled intent save/reopen pass. Real Terra BE/loot and broad failure/soak gates remain open. |
| F. Runtime generation | OPEN | State112 diagnostic runtime passed limited terrain/placement checks; state118 found guard wiring defect. Patch55 builds, post-fix runtime is not yet run. |
| G. Gameplay/performance/delivery | NOT TESTED | Bedrock client acceptance and 4 GiB memory profiling remain outstanding. |

## Work order

1. Finish inline/Sponge BlockEntity flow. Test parser, state carrier, regular and transactional writes, chest loot/inventory, spawner, signs, multi-entity structures, cross-chunk coordinates, rollback and WAL recovery.
2. Use a deterministic fixture through Terra’s real feature placement pipeline. Verify block + full NBT/type/coordinates in WAL, LevelDB and a fresh process after reopen. Include Mob Room and nested structures.
3. Run compile → focused tests → Core tests → Adapter build/tests → Terra contracts. Avoid repeating unchanged expensive tests.
4. With at least the WAL’s 2 GiB reserve plus expected growth, run post-patch55 bounded smoke on a preserved test world. Verify Terra/ConfigPack bootstrap, actual biomes/structures, cross-region bounds/collision, saved LevelDB keys, WAL digests/recovery and clean restart.
5. Continue full production-pack sampling: large fantasy structures across chunk/region boundaries, rotation/bounds/collision, loot/BlockEntities and repeat reload. Add Structure Test Runner using production placement pipeline and a separate world.
6. Measure stable runtime and peak memory at the 4 GiB target. Complete Bedrock gameplay acceptance and record artifact hashes/logs for every claim.

## Acceptance rule

A compile, unit test, Terra load or diagnostic pack is not project completion. Mark each criterion PASS only with observed output and preserved evidence. Keep PASS, FAIL, BLOCKED and NOT TESTED distinct. Preserve worlds, WAL, logs and caches; compress completed logs losslessly when storage is constrained. No commit/push without explicit authorization.
