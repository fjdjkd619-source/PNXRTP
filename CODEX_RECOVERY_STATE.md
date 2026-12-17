# PNXRTP recovery state — 2026-12-17 (state119)

## Checkout
- Repo `/workspace/PNXRTP`; branch `pnx-terra-standalone-integration`; HEAD/origin `4ea5bf441e766070b60fc82f61ed3dccea333bac`.
- Dirty tree is intentional and uncommitted. No commit/push/reset/clean. Preserve candidate sources, patches, caches, worlds, WALs and test evidence.
- Pinned inputs: Core `94366754702c88cdeea4a2f6316a6785c1099251`; Terra `016961c19c41c2501737599175937ae40699beb1`; ConfigPack `445848bc9f9f28fab1d760f01f9a552d93944681`.
- Candidate checkouts/artifacts are under `/tmp/PNXRTP-continuation`; patch set lives in `PNX-Terra-stages1-36-unified-candidate/patches/`.

## Latest verified work
- Terra Sponge loader conversion test PASS: `:common:addons:structure-sponge-loader:test` on JDK21/Gradle8.12, offline; 11 tasks (2 executed). Synthetic v3 schematic checks chest loot table/seed, spawner `SpawnData`, nested `Data` sign payload, non-zero offsets/coordinates, and untouched stone. It tests `SpongeSchematicAddon.convert()`; platform/state methods use proxies, so placement/persistence are not covered.
- Terra patch 54 captures Sponge `BlockEntities`; audit PASS on four production Mob Room schematics (12 payloads). Patch 55 adds root/nested placement scopes; four focused guard tests PASS. Terra shaded build and Adapter `compileJava shadowJar` PASS against matching candidate Core/Terra. Reverse `git apply --check` passes for patches 54/55.
- Core build SHA `dae58550a70dc4209027ba4c0311b414fd8409b212a225dfa6b20cd1f6d5af81`; Terra shaded SHA `528a0887e0cc20cc72e401977b1cbf21f4cdf9bae7f437fd632810ccb0d9eba0`; Adapter at last build SHA `58f736ac357caeaaf13479ac6dc949fa38a62cad3bb151aa81ebaa0c08215160`.
- Controlled BE→WAL→LevelDB→reload evidence exists (states108/110/111), but no real Terra ConfigPack structure produced the tested BE intent.

## Open gates
- Actual feature → Sponge/inline NBT → PNX placement → WAL → LevelDB → fresh-process reopen, including cross-chunk chest, loot and Mob Room, remains OPEN.
- `PNXProtoChunk` deliberately rejects inline BE state (fail-closed); ordinary terrain BE materialization is unsupported.
- Last live state118 smoke FAILed before patch55 because placement had no root guard. Patch55 has not had a live post-fix runtime run.
- Disk free after lossless log compression: about 1.0 GiB; WAL admission requires 2 GiB plus growth. Runtime smoke is blocked until safe headroom exists. Bedrock and 4 GiB target-memory acceptance are NOT TESTED.

## Next exact work
1. Review/test Adapter carrier, `PNXServerWorld` intent and proto fail-closed paths; preserve atomic rollback and coordinates.
2. Build a deterministic fixture through the real Terra feature/placement path; assert chest NBT + nonempty loot/inventory, cross-chunk WAL intent, LevelDB NBT, then fresh-process reload.
3. Run post-patch55 runtime only with WAL reserve/headroom; inspect actual structures and WAL/LevelDB/restart.
4. Continue roadmap sections F/G: multi-region fantasy generation, Structure Test Runner, Bedrock acceptance and 4 GiB profiling.

## Evidence retention
- Full state118 runtime logs were losslessly gzip-compressed. Main failure log: `/tmp/PNXRTP-continuation/state118/runtime-output-fixed-core2/server.log.gz`, decompressed SHA-256 `0c50055dac2f0d84811197cd877b07d0ddc79ad12734be8082be095fe5d52c64`. tmpfs log SHA-256 `02cab874b51d95e4869b21c214a019b3311f83bc9d34c80ed02ff8c2d4843fe0`.
- Pre-compaction active reports archived losslessly at `/tmp/PNXRTP-continuation/state119/reports-before-compaction.tar.gz`.
- Detailed older results remain in `PROJECT_EXECUTION_LEDGER_10_STAGES.md`, validation artifacts and `/tmp/PNXRTP-continuation/state*`. See `PROJECT_EXECUTION_LEDGER.md` for current evidence summary.
