# PNXRTP Continuous Execution Ledger

This ledger tracks execution against `PROJECT_COMPLETION_ROADMAP.md`. The currently available roadmap is a provisional reconstruction because the original file is absent from the checkout and all available Git refs. It must not be represented as the owner's original plan.

## 2026-12-16 — Session resume and evidence checkpoint

### Roadmap recovery

- **Stage/workstream:** A — Reproducible build and Codespaces (provisional reconstructed roadmap).
- **Task:** establish exact project state and determine whether original roadmap can be recovered.
- **Starting state:** branch `pnx-terra-standalone-integration`; HEAD `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`.
- **Finding:** local history and all listed refs do not contain `PROJECT_COMPLETION_ROADMAP.md` or `PROJECT_EXECUTION_LEDGER.md`; only the untracked reconstruction from prior work exists. `CODEX_RECOVERY_STATE.md` names prior HEAD `f766dc3f1a71f1c6653cf96b33ca2837038fd101` and records pending Stage 1.5 Terra assembly. Existing root worktree changes are retained.
- **Commands:** `git branch --show-current`, `git rev-parse HEAD`, `git status --short`, `git log --all ... -- PROJECT_COMPLETION_ROADMAP.md`, `git ls-tree` on target branch and `origin/main`, `find /workspaces` for roadmap/ledger.
- **Result:** original roadmap not recoverable from current checkout, local refs, or workspace scan. Reconstruction remains provisional.
- **Files changed:** this ledger and `CODEX_RECOVERY_STATE.md`.
- **Remaining:** exact owner-authored roadmap not available; do not mark provisional sequence as original.
- **Next:** inspect CI build workflow and pinned revision acquisition; recover/recreate external component checkout only if network and disk permit, preserving existing cache/artifacts.

### Confirmed baseline from prior same-HEAD work

- Root PowerNukkitX `test`: PASS; latest repeat 888 ms, 9/9 tasks up-to-date, Configuration Cache reused.
- Candidate `validation/run-core-tests.sh`: PASS across listed scheduler, cross-chunk, WAL/recovery, checkpoint/compaction, retention, disk/heap and bounds contracts. External compaction scenario processed 65,537 events.
- Root `buildSkipChores`: PASS in 30s; artifact `build/powernukkitx.jar`, 94 MiB, ZIP integrity PASS, SHA-256 `2665da27d546e86fa4e736b39fe0a41d62c57949139f362c866573fc40869e15`.
- Unchanged packaging repeats: 2s (6/7 up-to-date) and 792 ms (7/7 up-to-date), Configuration Cache reused.
- No Terra/adapter pinned source checkout, no live server launch, no Bedrock acceptance.

### Current worktree at resume

Pre-existing uncommitted changes retained: `.gitignore`, `PROJECT_EXECUTION_LEDGER_10_STAGES.md`, `build.gradle.kts`, `gradle.properties`, `.devcontainer/`, `CODEX_CODESPACES_INITIAL_AUDIT.md`, `GRADLE_PERFORMANCE_REPORT.md`, and provisional `PROJECT_COMPLETION_ROADMAP.md`. Do not overwrite or discard unrelated changes.

## 2026-12-16 — Workstream A/B — pinned integration build attempt

- **Task:** restore exact pinned component sources and execute the existing integration build helper.
- **Starting state:** same branch/HEAD `pnx-terra-standalone-integration` / `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`; no source changes in root repo.
- **Checkouts:** `/tmp/PNXRTP-continuation/pnx` at Core `94366754702c88cdeea4a2f6316a6785c1099251` (published `pnx-core-standalone` branch); Terra `016961c19c41c2501737599175937ae40699beb1`; adapter `74318b4a1eae95322550f12d5eb8a76d92a93731`. All exact revisions checked. Helper compatibility edits occurred only in temporary Terra checkout.
- **Command:** `JAVA_HOME_21_X64=... JAVA_HOME_25_X64=... HOME=/tmp/PNXRTP-continuation/home GRADLE_USER_HOME=/workspaces/PNXRTP/.gradle-user-home RUNNER_TEMP=/tmp/PNXRTP-continuation/logs bash PNX-Terra-stages1-36-unified-candidate/validation/verify-standalone-core-build.sh --pnx /tmp/PNXRTP-continuation/pnx --terra /tmp/PNXRTP-continuation/terra --adapter /tmp/PNXRTP-continuation/adapter --pnx-ref 94366754702c88cdeea4a2f6316a6785c1099251`.
- **Result:** Terra Gradle 8.12 on Java 21 configured and executed broad assemble tasks; 160 actionable tasks executed. Failed at `:platforms:bukkit:nms:v1_21_5:paperweightUserdevSetup`, `setupMacheSources`, nested Vineflower 1.11.1 exit 143. Terra shaded artifact gate did not pass; Core/adapter build steps did not run. This reproduces the previously documented failure, now in a restored exact pinned checkout. Full output: `/tmp/PNXRTP-continuation/logs/integration-build.log`; Paperweight decompile log remains in workspace Gradle cache under `caches/paperweight-userdev/.../decompile.jar.log`.
- **Observed resource behavior:** Terra Gradle daemon peak observed RSS about 2.3 GiB; host still reported ~5 GiB available around the remapping phase. No signal source attribution made. Kotlin compilation daemon reported an unexpected startup termination once, then compilation proceeded. Do not infer this caused Vineflower SIGTERM.
- **SHA correction note:** initially misread the pinned Core SHA and passed a different SHA, so helper rejected it before edits. Verified `git ls-remote` and checkout; no repository refs were edited. Retry with exact SHA above reached Terra build.
- **Files changed:** this ledger and recovery state; no root code or workflow changes in response to the failure.
- **Next:** preserve Terra result, inspect Core/adapter source patch prerequisites and ConfigPack pipeline, then independently run all gates not requiring Terra shaded JAR. Do not repeat expensive Terra decompilation without a changed diagnostic/build condition.

### 2026-12-16 — Clean GitHub checkout recovery

- Fresh `/workspaces/PNXRTP-LATEST` clone of `pnx-terra-standalone-integration`: HEAD and remote both `6bb64730c0ab91a35967426b09919f262f68c4bc`; initial tracked/untracked status clean. Old checkout had the same HEAD and no Git-visible local changes; ignored caches were not copied or removed.
- Restored clean pinned Core `94366754702c88cdeea4a2f6316a6785c1099251`, Terra `016961c19c41c2501737599175937ae40699beb1`, adapter `74318b4a1eae95322550f12d5eb8a76d92a93731`, and ConfigPack `445848bc9f9f28fab1d760f01f9a552d93944681` under `.git/recovery-checkouts`. Applied standalone Stage 1–48 overlay successfully to isolated component checkouts; this is not a build.
- Migrated the ConfigPack, applied fantasy content and audited it against pinned Core. Bounds generation: 235 roots, 118 static and 117 runtime bounded, zero deny-all; generated catalog byte-identical to candidate source. Input validator and 21 bounds analyzer tests passed. Stage 50 content JSON reports PASS, not runtime acceptance.
- First Stage 50 runner failed because single-branch clone omitted historical commit `cac756841677e4b44e9cfcc7be55b7443c8ac5a7`; fetched that exact object from origin and the WAL patch check passed. Full Stage 50 retry running; see `.git/recovery-checkouts/stage50-retry.log` for outcome.
- Root `./gradlew test` passed in 3m07s (7 tasks executed, 2 from cache); test logs emitted block-color errors and warnings, which require investigation before runtime acceptance. Tests created untracked `nukkit_fixture_*.yml` and `position_tracking_db_*` directories; preserve pending inspection. This test does not prove Terra integration.
- Standalone full build and runtime/gameplay remain unverified. Prior Terra Paperweight Vineflower exit 143 should be diagnosed before repeating the expensive build. Java 21 and 25 available in `/usr/local/sdkman/candidates/java/`.
- Stage 50 retry passed static checks, bounds/schematic tests, exact historical patch check, all Java core suites including compaction, and delegate/entity/BlockEntity contract suites, then failed compiling `PnxGenerationJournalRuntimeLifecycleTest` because type inference selected `Prepared<ChunkHandle>` in an identity comparison with `Prepared<FakeChunk>`. Added explicit `<FakeChunk>` to the invocation; `validation/run-runtime-contract-compile.sh` now passes both lifecycle tests. The complete Stage 50 runner was not rerun after this one-line test fix; the checks above are sequential evidence, not a fresh full-run PASS.
- Previous Vineflower log ends mid-decompilation and contains a 134-byte incomplete output; cgroup memory events show no recorded OOM, but do not identify the source of the historical SIGTERM.
- Targeted diagnostic reran the exact saved Vineflower command independently, writing only into the new checkout: exit 0 in approximately 65 seconds, ZIP integrity PASS, output 6.4 MiB, SHA-256 `b464cbe4f96ee83bd9b05dacbb27c899d5408dfce40aee563aaab2c56d05a15c`. This does not explain the earlier SIGTERM. Pinned integration helper is now running with isolated HOME and shared existing Gradle cache; log `.git/recovery-checkouts/logs/integration-build.log`.
- Integration build: Terra `assemble :platforms:bukkit:common:shadowJar` passed, including `setupMacheSources`; standalone Core build passed. Adapter first failed on the same generic type-inference error in `PnxCrossChunkFinalizer`; added explicit `<PnxChunkHandle>` and updated the static assertion. Adapter rebuilt successfully against the exact built Core; 14 deprecation warnings remain. Static Stage 50 check passed after correction; runtime lifecycle contract passed after its corresponding test fix. Full Stage 50 suite was not repeated after these narrow fixes.
- Artifact SHA-256: Core `9af200781f9d3e8b2b221a91853c74ee863f3201383ac8c27f22af9a837d7277`; adapter `f188aba374802af853e9331676c316dcb8c944e58c92d115d794c3702414ecd2`; Terra `e60c7481da3e1a40e77b73181caae62a432ed711ffc937ad421e1a2b5c93bbe5`. Core manifest has `org.powernukkitx.JarStart`; adapter ZIP and packaged bounds probe pass (235 profiles). First bounds probe invocation used incorrect CLI syntax; corrected invocation passed.
- Fixed runtime-smoke ConfigPack installation path to match deployment configurator (`plugins/PNX-Terra/packs/OVERWORLD`). Started smoke using a temporary script copy that preserves its world under `.git/recovery-checkouts`; inspect `.git/recovery-checkouts/runtime-run.log` and `runtime-output/server.log`. Runtime and gameplay are not yet certified.
- Preserved runtime smoke failed before world generation. Terra plugin and 36 addons loaded, but ConfigPack loading threw `IllegalArgumentException: PNX block minecraft:sandstone_stairs has no property facing`; world then failed with `Can't find terra config pack overworld`, followed by shutdown NPEs. This is a real runtime failure, not a missing artifact. The migrated pack contains Sponge schematics with Java stairs properties `facing`, `half`, `shape`, `waterlogged`; PNX `BlockSandstoneStairs` uses `weirdo_direction`, `upside_down_bit`, `minecraft:corner`. Direction mapping verified in `CommonPropertyMap` (east 0, west 1, south 2, north 3); proper corner/water semantics and other schematic states still need verification before implementing a strict bridge. See `.git/recovery-checkouts/runtime-output/server.log`; preserved world `.git/recovery-checkouts/runtime-world.O9JKAxgH`. No runtime or gameplay acceptance claimed.
