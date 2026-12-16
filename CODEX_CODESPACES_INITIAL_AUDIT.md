# PNXRTP Codespaces Initial Audit

Updated: 2026-12-16 UTC  
Branch: `pnx-terra-standalone-integration`  
Starting HEAD: `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`

## Scope and evidence

This audit records the actual checkout available in this Codespace, its local project documents, Gradle configuration, and source inventories. It does not claim a live PNX/Terra runtime test. User-provided `AGENTS.md` instructions were applied; `find . -name AGENTS.md` found only the root file. Required contribution, security, conduct, and README materials were inspected. No `PROJECT_COMPLETION_ROADMAP.md` exists in the checkout (also checked with `rg --files`), so the requested A–G workstreams cannot yet be reconciled or treated as a source of task order.

## Initial repository state

- Branch: `pnx-terra-standalone-integration` (matches requested branch).
- HEAD: `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`.
- Pre-existing worktree changes: modified `.gitignore`, modified `gradle.properties`, untracked `.devcontainer/`. Preserved without editing.
- Fork origin: `https://github.com/fjdjkd619-source/PNXRTP`.
- Existing review checkpoint `i-didnt-check-my-work.md` and contributor disclosure are present; retained.
- No nested `AGENTS.md` files found.

## Documentation and history reconciliation

`CODEX_RECOVERY_STATE.md` and the latest ledger entries describe a different snapshot: recovery document names HEAD `f766dc3f1a71f1c6653cf96b33ca2837038fd101`, and LOG-0288 pauses Stage 1.5 pending an offline pinned Terra assemble after a user-cancelled privileged request. Actual checkout is newer/different by its recorded HEAD; `/tmp/PNXRTP-stage15/terra` is absent here, so the precise prior Terra build cannot be resumed from this filesystem. Ledger LOG-0288 must be treated as historical guidance, not proof about the current checkout.

The recovery note says Stage 1.3/1.4 certified and Stage 1.5 in progress, while ledger entries also document contradictory Stage 1.3 acceptance boundaries. The master dossier contains the former ten-stage plan. The user's requested A–G roadmap is absent. Do not silently substitute the legacy stages for the requested authoritative roadmap.

## Source and integration inventory

- Root Gradle project is PowerNukkitX (`build.gradle.kts`, `settings.gradle.kts`); `settings.gradle.kts` configures repositories and does not declare additional Gradle subprojects.
- `PNXRTP/` is a separate plugin source tree with `PNXRTP/src/main/java/ru/leshaxarisha/pnxrtp/PNXRTP.java` and its own `plugin.yml`; it is not shown as a root Gradle module.
- `PNX-Terra-stages1-36-unified-candidate/` contains candidate Java overlays, patch/application scripts, Terra fantasy content, validation scripts, and extensive WAL/cross-chunk tests. This is a staged integration package, not itself an upstream Terra or adapter checkout.
- Root PNX source is under `src/main/java/org/powernukkitx`; current repository presence does not alone demonstrate that the separate pinned Terra and adapter builds succeed.
- Historical records identify pinned Terra `016961c19c41c2501737599175937ae40699beb1`, adapter `74318b4a1eae95322550f12d5eb8a76d92a93731`, and standalone core `94366754702c88cdeea4a2f6316a6785c1099251`; their source checkouts are not available under the prior temporary path in this session.
- CI/workflow, deployment harness, content pack, and candidate integration source inventories were located; static presence is not runtime proof.

## Build and Codespaces configuration

- Installed runtime is Microsoft OpenJDK `21.0.13.0.2`; Gradle wrapper reports Gradle `9.9.3` running on Java 21.
- `.devcontainer/devcontainer.json` selects Java feature version 21 and puts Gradle user home in the workspace.
- Current `gradle.properties` enables daemon, parallel build, build cache, configuration cache, and VFS watch; heap is 3 GiB, max metaspace 768 MiB, and workers are capped at 3. This leaves substantial headroom on the stated 16 GB machine.
- Exact current diff to `.gitignore`, `gradle.properties`, and `.devcontainer/` predates this audit and belongs to the user; preserved.
- Java 25 availability and toolchain resolution for every pinned upstream component were not rechecked in this audit.
- Reproducibility remains unproven until current exact-HEAD clean/incremental build gates and pinned component checks are completed.

## Terra, adapter, reliability, and acceptance status

- Terra implementation/runtime loading is not directly present as a standalone subproject in this checkout; its pinned source is unavailable at the expected temporary location.
- Fantasy ConfigPack and migration/deployment tooling are present in candidate package. Static catalog and historical build reports do not establish that Terra loads it in a running PNX world.
- Adapter is represented by patches/source overlays and integration scripts, not a separately available pinned checkout here.
- Candidate includes placement journal/WAL, checkpoint/compaction, bounds, cross-chunk scheduling, block entity capture, and tests. Current exact-HEAD execution of those suites has not been performed in this audit.
- No live server was launched. Chunk generation, block entities in generated chunks, cross-chunk completion, save/restart/replay, and Bedrock acceptance remain open.

## Commands and results so far

- `git branch --show-current`: `pnx-terra-standalone-integration`.
- `git rev-parse HEAD`: `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`.
- `git status --short`: pre-existing `.gitignore`, `gradle.properties`, `.devcontainer/` changes.
- `java -version`: OpenJDK 21.0.13.
- `./gradlew --version`: Gradle 9.9.3, launcher and daemon JVM 21.0.13.
- `find . -name AGENTS.md -print`: root `AGENTS.md` only.
- `ls /tmp/PNXRTP-stage15/terra`: absent.
- No build or test command has yet been run against the current checkout in this audit.

## Blockers and next actions

1. Restore/provide the missing authoritative `PROJECT_COMPLETION_ROADMAP.md`; until then, A–G priorities and the user's requested order are unknown.
2. Reconcile this actual HEAD with stale recovery/ledger snapshots and record exact current state.
3. Run requested baseline Gradle build/tests on the current checkout and classify existing failures before edits.
4. Recreate pinned component worktrees only if their required evidence/build task is still applicable and the exact revisions can be verified.
5. Proceed with the next confirmed roadmap task; do not claim product completion without runtime and in-game acceptance.

## Substantial changes

- Date: 2026-12-16.
- Problem: no current Codespaces audit documented the actual checkout, and recovery notes did not match its HEAD.
- Cause: restored workspace is a different snapshot from the one named in the recovery file.
- Files changed: `CODEX_CODESPACES_INITIAL_AUDIT.md` only. Existing user modifications were preserved.
- Commands: branch/HEAD/status inspection; document/source inventory; Java and Gradle version checks; missing Terra checkout check. No build/tests run yet.
- Results: environment is Java 21 / Gradle 9.9.3; no roadmap file or prior Terra temp checkout found.
- Remaining issues: missing roadmap, absent pinned Terra source, no current baseline build/test, no runtime acceptance.
- Next step: recover authoritative roadmap, then run current checkout baseline and follow its next executable task.

## Follow-up: Gradle performance and baseline tests (2026-12-16)

- Ran `./gradlew test` on this checkout: BUILD SUCCESSFUL, 9 actionable tasks (5 executed, 4 up-to-date), 3m 50s. Full suite passed; the output did not print a consolidated test count. The first run exposed one Configuration Cache issue in the `Test.onlyIf` predicate.
- Changed `build.gradle.kts` so `skipTests` is read from a Gradle provider during configuration and only a Boolean is captured by the predicate. First attempted provider capture still serialized Gradle `Project` and failed; revised to resolve provider to Boolean at configuration time.
- Reran test with `GRADLE_USER_HOME=/workspaces/PNXRTP/.gradle-user-home`: BUILD SUCCESSFUL, 9 tasks (2 executed, 7 up-to-date), 2m 32s, clean configuration cache store.
- Immediate repeat: BUILD SUCCESSFUL in 1s, 9 tasks up-to-date, configuration cache reused.
- `compileJava` no-change run: 2 tasks up-to-date; one-source reversible content edit then caused only `compileJava` to execute and Gradle reported one class incrementally compiled in 2.474s. Restored source byte-for-byte.
- Added `GRADLE_PERFORMANCE_REPORT.md` with cache paths, measurement details, cacheability limitations, and warnings.
- Current shell did not inherit devcontainer's `containerEnv`; explicit `GRADLE_USER_HOME` was used for persistent-cache validation. Existing default Gradle home was not deleted or modified intentionally.

## Follow-up verification (2026-12-16)

- Warm `./gradlew test`: PASS in 888 ms, 9/9 tasks up-to-date, configuration cache reused.
- `validation/run-core-tests.sh` in `PNX-Terra-stages1-36-unified-candidate`: PASS; candidate integration contracts including scheduler, cross-chunk finalization/physics, WAL recovery, journal checkpoint/compaction, retention, disk/heap admission and bounds validation all completed. `PlacementJournalCompactionTest` took about 2m40s due to its 65,537-event external compaction case.
- Root `./gradlew buildSkipChores`: PASS in 30s; produced 94 MiB `build/powernukkitx.jar`; ZIP integrity check passed. SHA-256 `2665da27d546e86fa4e736b39fe0a41d62c57949139f362c866573fc40869e15`.
- Unchanged repeats of `buildSkipChores`: 2s (6/7 up-to-date) and 792 ms (7/7 up-to-date), each reusing Configuration Cache.
- Neither pinned Terra nor adapter checkout/artifacts are present; no packaged PNX runtime smoke or Bedrock gameplay acceptance was run.
- `PROJECT_COMPLETION_ROADMAP.md` was created as a clearly labeled reconstruction because no original or history entry exists in the checkout. Its A–G sequence is provisional pending recovery of the owner's intended original.
