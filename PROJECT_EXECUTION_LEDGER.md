# PNXRTP execution ledger — current state (2026-12-17)

Statuses are evidence-based: PASS applies only to the named check; NOT TESTED is not a pass. Historical detail is in `PROJECT_EXECUTION_LEDGER_10_STAGES.md` and the referenced validation/runtime artifacts.

| Gate | Status | Evidence / limit |
|---|---|---|
| Build toolchains | PASS (local) | JDK21/25, Gradle8.12/9.9.3 available; dependencies resolved from preserved caches. Clean network-resolved rebuild is NOT TESTED. |
| Core/Terra/Adapter candidate build | PASS | Core/Terra shaded and Adapter `compileJava shadowJar` built against matching pinned candidate APIs; SHAs in recovery state. |
| Static ConfigPack/bounds | PASS | Stage50 audit: 235 roots, 118 static +117 runtime bounded, 0 deny-all; static only. |
| WAL/recovery contracts | PASS (subset) | Capacity, CRC/reopen and controlled BE intent persistence evidence in prior ledger; not a full production feature run. |
| Sponge BlockEntities conversion | PASS (loader test) | state119 focused converter test; four Mob Room schematics/12 payload audit. Does not place blocks. |
| Terra root/nested placement guards | PASS (focused tests/build) | Patch55 four tests, Terra shaded build and Adapter build. Post-fix live runtime NOT TESTED. |
| Real Terra runtime | PARTIAL / NOT ACCEPTED | state112 diagnostic pack generated terrain/placements and replayed; no fantasy BE intent. state118 exposed missing guard and failed; patch55 fix awaits runtime. |
| Bedrock gameplay / 4 GiB memory | NOT TESTED | No Bedrock client session or target-memory acceptance evidence. |

## Current change set
Main checkout has uncommitted candidate adapter parser/carrier and placement edits, focused tests, patches 51–55, audit helper and updated reports. Separate pinned Terra checkout under `/tmp/PNXRTP-continuation/terra` contains patches 54/55 and the direct conversion regression test. Do not commit/push without explicit authorization.

## Latest check (state119)
- PASS: `:common:addons:structure-sponge-loader:test --offline --no-daemon` (JDK21, Gradle8.12; 11 tasks, 2 executed). Test includes top-level and nested-data BlockEntities, chest loot metadata, spawner data, translated offset coordinates and a plain block.
- PASS: reverse `git apply --check` for patches 54 and 55 on the modified pinned Terra checkout.
- PASS (previous state118): four `FeaturePlacementGuardTest` cases; Terra generation-stage/TerraScript compile + shaded jar; Adapter compile + shadowJar; embedded feature class hash matched.
- Runtime NOT TESTED after patch55. The state118 failure log is retained as `.gz`; disk reserve is still below the 2 GiB runtime gate.

## Next
Build real Terra feature fixture → cross-chunk BlockEntity intent → WAL close/reopen → PNX LevelDB save/read → fresh JVM reload. Include actual nonempty inventory/loot semantics and Mob Room payloads. Then run bounded post-fix runtime, validate multiple regions/structure bounds, build Structure Test Runner, and perform Bedrock + 4 GiB acceptance. Do not repeat high-cost runtime while disk admission fails.
