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
