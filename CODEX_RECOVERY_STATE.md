# Current compact recovery capsule — 2026-12-15 22:22 UTC

## Goal and work order
- Finish the real PNXRTP/Terra procedural world generator using `PROJECT_COMPLETION_ROADMAP.md` A–G as the only current work order. Do not reorder A–G without a technical reason. Preserve data/evidence; no commit/push.
- Required end state is runtime verified generator: PNX↔Terra integration, biome/terrain/structure generation, safe cross-chunk/block-entity/entity placement, save/reload durability, stability, reproducible build, automated tests and real acceptance. A build/JAR alone is not completion.
- Keep statuses separate: IMPLEMENTED, BUILD PASSED, TESTED, RUNTIME VERIFIED, CERTIFIED. Never infer one from another.

## Current operation
- Following two bounded helper cycles, networking is classified `BLOCKED_EXTERNAL_DEPENDENCY` for Gradle dependency resolution: repeated verified-TLS EOFs across Central/Plugin Portal/Project repos, despite successful independent curl/JDK probes to some exact endpoints. OpenCollab timestamp cache was also stale; new metadata/POM/JAR is available. Do not spend the remaining work on identical retries.
- Helper runs: Terra full shaded assemble passed in runs 0305c and 0307; run 0307 Core failed resolving runtimeClasspath before task execution; run 0309 Terra buildSrc dependency resolution failed after 3 attempts. Logs `/tmp/PNXRTP-stage15/logs/standalone-integration-helper-0307.log`, `/tmp/PNXRTP-stage15/logs/standalone-integration-helper-0309.log`, `/tmp/PNXRTP-stage15/logs/0309/terra-gradle-attempt-{1,2,3}.log`. Diagnostics in `/tmp/PNXRTP-stage15/logs/pnx-tls-diagnosis-0307.log` and `kotlin-stdlib-transport-probe-0309.log`.
- Helper-only changes: plain-console output, glob artifact discovery, canonical Maven Central endpoint, up to 6 bounded retries only on explicit transient network failures, refreshing metadata during retries. Syntax and diff checks pass. No TLS bypass.
- Current active work: independent requirements/API/ConfigPack/bounds/WAL audit and traceability matrix. Keep roadmap order A–G; do not start Stage 2 as a stage, though Stage 2 API compatibility criteria remain technical references. No concurrent Gradle process.
- Terra last confirmed artifact: `/tmp/PNXRTP-stage15/terra-overlay/platforms/bukkit/common/build/libs/Terra-common-6.6.1-BETA+016961c-shaded.jar`, SHA-256 `d591195b2002b66f55574bbb51edbb25a39e88efccf60af2e997fdce1d0f3cea`. Core/adapter full builds, runtime acceptance, and certification remain open.

## Last confirmed results
- Branch `pnx-terra-standalone-integration`, HEAD `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`. Pinned checkout SHAs: Terra `016961c19c41c2501737599175937ae40699beb1`; Core `94366754702c88cdeea4a2f6316a6785c1099251`; adapter `74318b4a1eae95322550f12d5eb8a76d92a93731`.
- Terra full assemble run 0305c: Gradle 8.12/JDK 21/two workers, exit 0, `BUILD SUCCESSFUL in 2m 6s`, 240 actionable tasks (47 executed, 193 up-to-date). Log `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0305c.log`.
- Verified Terra shaded JAR: `/tmp/PNXRTP-stage15/terra-overlay/platforms/bukkit/common/build/libs/Terra-common-6.6.1-BETA+016961c-shaded.jar`, 11,646,324 bytes, SHA-256 `d591195b2002b66f55574bbb51edbb25a39e88efccf60af2e997fdce1d0f3cea`; `unzip -t` passed. Manifest has only `Manifest-Version: 1.0` (not a Core entry point).
- Missing runtime natives recovered into `/tmp/PNXRTP-stage15/local-maven-mirror/` with publisher SHA-256 verification; Terra succeeds with init repo `/tmp/PNXRTP-stage15/gradle-home/init.d/stage15-verified-native-mirror.gradle`. Upstream Gradle TLS EOF root cause remains unconfirmed.
- Java 21.0.13.1 and Java 25.0.5.1 installed. Wrapper `--version` checks passed without redownloading: Terra Gradle 8.12/JDK 21; Core Gradle 9.9.3/JDK 25; adapter Gradle 8.13/JDK 25. Wrapper cache uses verified extracted distributions. Before helper, Gradle 8.12 idle daemon was stopped; prior available RAM 3.4 GiB, free swap 6.1 GiB.

## Active risks and evidence discipline
- Core and adapter full builds, artifact checks, package/deployment/manifest/checksum gates, regression tests and runtime acceptance are not yet confirmed.
- Terra emits `Could not determine Mixin version for jar manifest` for remapped mixin artifacts; relevance to the Bukkit shaded JAR remains to be assessed if the integration output requires it.
- Do not repeat the old 0302 TLS failure without using the local verified mirror or another concrete cause change. Do not disable TLS, purge useful caches, or call partial artifacts a pass.
- Keep detailed command output in logs and history in `PROJECT_EXECUTION_LEDGER_10_STAGES.md`; this capsule is the concise resume point. Avoid rereading unchanged large documents/logs: use exact sections, `rg`, and short `tail` windows.
- No explicit context-usage meter or `/compact` tool is exposed in this Codex tool set. Do not simulate compaction or claim it occurred. Update this capsule before a turn boundary/context pressure; use native compaction only if the runtime exposes it and no critical process is active.

---

# Codex recovery state

## Android — LOG-0292, 2026-12-15

JDK 25.0.5.1 Debian arm64 installed at /usr/lib/jvm/java-25-openjdk-arm64. JDK 21 remains at /usr/lib/jvm/java-21-openjdk-arm64. System alternatives changed to Java 25. Explicitly select Java 21 for Terra.

Overlay applied successfully in /tmp/PNXRTP-stage15/{pnx,adapter,terra-overlay} using isolated candidate and pinned TerraOverworldConfig 445848bc9f9f28fab1d760f01f9a552d93944681. Generated catalog has 235 profiles. Terra build-preparation patch applied after overlay. See overlay-retry.log and LOG-0292. Earlier clean-checkout descriptions below are historical.

Gradle 8.12 archive is verified against the pinned wrapper SHA and unpacked under /tmp/PNXRTP-stage15/gradle-distributions. Gradle dependencies are absent. Gradle 9.9.3 archive SHA matches the Core wrapper and it is unpacked. Gradle 8.13 download was interrupted at approximately 40 MiB after a slow transfer; the .part file remains. Cache population remains outstanding. No assemble, tests or server run. Memory availability for Vineflower is unproven.

## Historical state at LOG-0291

Stage 1.5 and Stage 1 remain IN PROGRESS. Stage 1.3 and 1.4 were certified in LOG-0276/0277. Stay on Android. No builds, tests, server, runtime smoke, Stage 2, commit or push under the current instruction.

Branch `pnx-terra-standalone-integration` at `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`. Preserve the two recovery documents and fork checkpoint files.

Verified detached checkouts under `/tmp/PNXRTP-stage15/` (recheck after any restart)

- `pnx` — `94366754702c88cdeea4a2f6316a6785c1099251` from local PNXRTP, clean.
- `adapter` — `74318b4a1eae95322550f12d5eb8a76d92a93731` from PowerNukkitX-Bundle/PNX-Terra, clean.
- `terra` — `016961c19c41c2501737599175937ae40699beb1` from PolyhedralDev/Terra, clean before the four helper edits in LOG-0291. Only those edits are present.

Historical evidence (LOG-0288): direct pinned Vineflower invocation completed on Java 21 (exit 0; valid 6.7 MiB `decompile.jar`; trace did not record SIGTERM), but this does not explain the Paperweight child exit 143. The official full Terra assemble failed at `setupMacheSources`; a later offline retry in the restricted sandbox failed before Gradle tasks because local daemon TCP socket access was denied. An elevated offline full assemble was requested but aborted by the user before execution. Verified no build/trace process remains and no elevated-build output files were created.

Android has JDK 21 at /usr/lib/jvm/java-21-openjdk-arm64. JDK 25 is missing. RAM 7.5 GiB total, 113 MiB free, 3.0 GiB available, swap 5.4 GiB free. No ~/.gradle, ~/.m2/repository, stage15 gradle-home or checkout .gradle directories. Previous logs and decompile.jar were not recovered. Offline build is not ready.

Before integration, prepare JDK 25 and dependencies, reconcile the standalone overlay (apply-stages1-48.sh --standalone-core) with the prepared Terra diff. Overlay not applied in this recovery. The helper uses Terra Gradle 8.12 on JDK 21 for assemble :platforms:bukkit:common:shadowJar and Core Gradle 9.9.3 on JDK 25 for Core and adapter. Adapter's own wrapper is 8.13. Retain full logs and resource samples. Require full Terra success, integration helper, artifact, deployment, manifest and checksum checks and final audit before certification.

## LOG-0293 — Tectonic diagnosis
Terra dependency resolution failed on CodeMC TLS handshake for `com.dfsek.tectonic:common:4.2.1` at `https://repo.codemc.org/repository/maven-public/.../common-4.2.1.pom`. Full log: `/tmp/PNXRTP-stage15/logs/terra-dependencies.log`. No alternative repository has yet been confirmed and no repository change was applied. Gradle 8.13 official checksum matches `20f1b1176237254a6fc204d8434196fa11a4cfb387567519c61556e8710aed78`; archive extraction is pending. Stage 1.5 remains IN PROGRESS.

## LOG-0294 — Tectonic endpoint verification

Logs at `/tmp/PNXRTP-stage15/logs/tectonic-network/`. CodeMC POM GET and JAR HEAD each returned HTTP 200 with TLS verify result 0. Both redirected to `https://maven.solo-studios.ca/releases/`; POM parsed as Maven XML and identifies `com.dfsek.tectonic:common:4.2.1`. Maven Central returned 404 for both endpoints. Solo Studios is a confirmed mirror endpoint for the requested artifact/version. No Gradle/build task ran. No Terra repository change was prepared or applied in this check.

## LOG-0295 — Prepared Tectonic repository fix
In isolated `/tmp/PNXRTP-stage15/terra-overlay/buildSrc/build.gradle.kts`, added SoloStudios Maven repository after Gradle Plugin Portal and before CodeMC. Existing Google mirror, Maven Central, Plugin Portal, CodeMC and PaperMC entries remain. It applies only to buildSrc dependency resolution. `git diff --check` passed. No Gradle task ran. Ready for later resolution check. Stage 1.5 remains IN PROGRESS.

## LOG-0296 — Tectonic isolated Gradle probe
Independent probe at `/tmp/PNXRTP-stage15/tectonic-probe`, Gradle user home `/tmp/PNXRTP-stage15/probe-gradle-home`, run on Gradle 8.12/JDK 21. Only `resolveTectonicProbe` ran, resolving Tectonic common 4.2.1. Exit 0. Full log `/tmp/PNXRTP-stage15/logs/tectonic-probe.log` confirms POM/module and JAR from SoloStudios. Cached JAR path: `/tmp/PNXRTP-stage15/probe-gradle-home/caches/modules-2/files-2.1/com.dfsek.tectonic/common/4.2.1/917a5cd4b9071ae6df61ac52a815db8fff3c7305/common-4.2.1.jar`. This verifies the mirror. No project task, compile or Terra assemble ran. Stage 1.5 remains IN PROGRESS.

## LOG-0297 — Dependency resolution gate
Verified current pins and wrappers: Terra 8.12, Core 9.9.3, adapter 8.13. SoloStudios repository change remains confined to Terra overlay buildSrc. Gradle caches measured 475 MiB project cache and 2.2 MiB probe cache; 152 GiB disk available. No project dependency resolution was run because Terra's previous `dependencies` task necessarily ran `:buildSrc:compileKotlin`, prohibited by current instruction. Thus resolved config counts for Terra/Core/adapter are all zero in this operation and project dependency caches are unverified. Full Terra build not ready. See LOG-0297.

## LOG-0298 — Terra full assemble attempt
Pinned Terra assemble on Java 21/Gradle 8.12/max-workers=1 ran 24m34s and failed resolving dependency of `:platforms:fabric:shadowJar`. Maven Central JAR request for `com.google.errorprone:error_prone_annotations:2.21.1` failed TLS with `Remote host terminated the handshake`, deepest `EOFException: SSL peer shut down incorrectly`. Full log `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0298.log`; JVM thread dump `/tmp/PNXRTP-stage15/logs/gradle-thread-dump-0298.txt`. All processes exited. No successful Terra shaded artifact. Current available memory 3.6 GiB and free swap 5.7 GiB. Stage 1.5 remains IN PROGRESS.

## LOG-0303 — Active two-worker Terra build and completion plan
Detailed order and rationale are in `STAGE_1_5_ACCELERATION_PLAN.md`. Terra run 0302 remains active with Gradle 8.12, JDK 21 and two workers. Latest log `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0302.log` reached `:platforms:mixin-lifecycle:compileJava` after Paperweight setup completed in 4m32s. Resource snapshot: 3.4 GiB available RAM, 6.1 GiB free swap, 150 GiB free disk. No final result or certification yet.

## LOG-0304 — Project-wide completion roadmap
Created `PROJECT_COMPLETION_ROADMAP.md`, an A–G dependency/result-based execution route linked to the original 10-stage ledger, dossier and acceptance documents. It reorganizes work without weakening official criteria. Latest Terra run 0302 failed after 11m03s: `:platforms:fabric:remapJar` could not resolve native dependencies due TLS EOF (`lwjgl-openal:3.3.3` Linux ARM64 from Maven Central; `jtracy:1.0.29` Linux from libraries.minecraft.net). Full log `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0302.log`. Partial shaded JAR is not a successful build. Stage 1.5 / Stage 1 remain IN PROGRESS.

## LOG-0305 — рабочий маршрут и удаление постороннего трека

Пользователь заменил прежнюю стадийную последовательность собственным утверждением ранее предложенного project-wide плана. `PROJECT_COMPLETION_ROADMAP.md` теперь единственный рабочий порядок задач A–G. Старый 10-stage ledger, Dossier, спецификации и acceptance-документы используются как справочные источники требований и доказательств, не как блокировка очередности.

Удалён каталог `AI mobs/` (14 tracked BDS research файлов, ранее 607 KiB) и tracked archive `reference/BDS/bedrock-server-1.26.66.1.zip` (98,095,547 bytes) вместе с `.gitkeep`/пустыми каталогами. Это отдельный BDS 1.26.66.1 исследовательский пакет, не используемый генератором. Поиск ссылок нашёл только исторические упоминания в Dossier и source inventory; поиск имени ZIP/пути нашёл только inventory ссылку в Dossier. Dossier помечает эти упоминания как snapshot предыдущей ревизии. `STAGE_1_5_ACCELERATION_PLAN.md` оставлен как относящийся к проекту исторический материал.

Проверено: `git diff --check` прошёл; `AI mobs/` и `reference/` отсутствуют; 14 tracked BDS research files и 2 tracked reference entries удалены. Java production sources и `.github/workflows/` не менялись (удалённый Java файл был только research tooling). Новые сборки данным housekeeping действием не запускались. Последний известный полный Terra assemble 0302 завершился TLS EOF (см. `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0302.log`); это остаётся активным техническим блокером до устранения причины и успешной проверки артефакта.

## LOG-0306 — Terra build baseline recovered

Pinned Terra `/tmp/PNXRTP-stage15/terra-overlay` HEAD `016961c19c41c2501737599175937ae40699beb1` собрана: JDK 21.0.13.1, Gradle 8.12, `--parallel --max-workers=2`, `assemble :platforms:bukkit:common:shadowJar`, exit 0 за 2m06s (240 actionable; 47 executed, 193 up-to-date). Лог: `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0305c.log`; ресурсы: `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0305c-resources.log`.

Причина прежних download failures не подтверждена как постоянный дефект TLS: `curl -4` с обычной TLS verification получил оба exact URL и publisher `.sha256` (verify result 0); SHA совпал. Использован узкий временный local Maven repo для `com.mojang:jtracy:1.0.29` и `org.lwjgl:lwjgl-openal:3.3.3`; regular repo init script сработал, `exclusiveContent` init не сработал для Loom-added dependency repo. Файлы mirror и init scripts находятся под `/tmp/PNXRTP-stage15/`; не удалять до завершения integration helper.

Verified Terra artifact `/tmp/PNXRTP-stage15/terra-overlay/platforms/bukkit/common/build/libs/Terra-common-6.6.1-BETA+016961c-shaded.jar`: 11,646,324 bytes, SHA-256 `d591195b2002b66f55574bbb51edbb25a39e88efccf60af2e997fdce1d0f3cea`; ZIP test passed; manifest saved at `/tmp/PNXRTP-stage15/logs/terra-manifest-0305.txt` and has no Main-Class. Build log warning `Could not determine Mixin version for jar manifest` remains to assess only if it affects integration.

Next: prepare wrapper distribution cache entries pointing at already verified extracted Gradle 8.12 and 9.9.3 without downloading archives; add the temporary filtered native mirror as a Gradle init.d script for the stage15 Gradle user home; verify wrapper `--version`; run existing `validation/verify-standalone-core-build.sh` with `JAVA_HOME_21_X64=/usr/lib/jvm/java-21-openjdk-arm64` and `JAVA_HOME_25_X64=/usr/lib/jvm/java-25-openjdk-arm64`, capturing component logs. Pinned Core and adapter already contain overlay edits. After Core/adapter pass, verify artifact count, manifest Main-Class, checksums and deployment/package gates per roadmap. Stage remains active until runtime acceptance and delivery evidence complete.


## Codespaces continuation — 2026-12-16

Updated: 2026-12-16 UTC

## Current checkout

- Branch: `pnx-terra-standalone-integration`
- HEAD: `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`
- Existing worktree modifications are preserved; see `PROJECT_EXECUTION_LEDGER.md`.
- No branch switch, commit, push, or PNX runtime launch has occurred in this work cycle.

## Roadmap state

`PROJECT_COMPLETION_ROADMAP.md` has been recovered from the remote branch and restored unchanged. It is the authoritative current A–G work order. The earlier local provisional reconstruction must not replace it.

## Latest completed task

- Re-established exact branch/HEAD and worktree state.
- Recovered the authoritative roadmap from the remote branch; verified byte-for-byte against the remote backup.
- Prior same-HEAD evidence is recorded in `PROJECT_EXECUTION_LEDGER.md` and `GRADLE_PERFORMANCE_REPORT.md`: root tests and build packaging pass; warm repeats reuse Configuration Cache/up-to-date outputs; candidate core contracts pass.

## Current task

Continue Workstream A / integration readiness: inspect pinned component checkout instructions and determine whether exact Terra/Core/adapter sources can be safely restored to a task-specific temporary location. Do not mutate upstream sources or start runtime without first checking exact expected revisions and existing artifacts.

## Changed files this cycle

- `PROJECT_EXECUTION_LEDGER.md` (new)
- `CODEX_RECOVERY_STATE.md` (updated)

## Blockers

- Original roadmap recovered; use the remote A–G document.
- Prior `/tmp/PNXRTP-stage15/terra` checkout absent.
- Pinned Terra, adapter and standalone Core checkouts not currently available at the previous temporary path.
- Full current pinned integration, runtime startup, chunk-content inspection, save/restart, and Bedrock acceptance unverified.

## Exact next commands

1. Inspect `validation/verify-standalone-core-build.sh` argument and clone behavior and check free disk/network availability.
2. If safe and feasible, acquire pinned Terra/Core/adapter repositories under `/tmp/PNXRTP-continuation` at their exact commits, without changing this working branch or repo source.
3. Run only the required staged build helper after verifying expected patches and resource budget; preserve complete logs and avoid deleting caches.
4. On failure, isolate root cause and update ledger/recovery before the next operation.

## Resume instructions

Resume on the same branch and HEAD. Read this file, `PROJECT_EXECUTION_LEDGER.md`, provisional `PROJECT_COMPLETION_ROADMAP.md`, `CODEX_CODESPACES_INITIAL_AUDIT.md`, `GRADLE_PERFORMANCE_REPORT.md`, and the latest entries of `PROJECT_EXECUTION_LEDGER_10_STAGES.md`. Never claim product completion from root PNX build alone. Continue with the exact next commands above.

## Progress update before pinned component build

The exact pinned checkouts have now been restored under `/tmp/PNXRTP-continuation`:
- PNX Core `94366754702c88cdeea2a4f6316a6785c1099251` from branch `pnx-core-standalone`.
- Terra `016961c19c41c2501737599175937ae40699beb1`.
- PNX-Terra adapter `74318b4a1eae95322550f12d5eb8a76d92a93731`.
All HEADs verified; clean status before helper.

Current operation: run `verify-standalone-core-build.sh` on those temporary repositories. It applies the documented candidate overlays and build-compatibility edits only inside `/tmp`, builds Terra on Java 21, Core on Java 25, then adapter against the built Core. Existing workspace Gradle cache is reused via `GRADLE_USER_HOME`; an isolated temporary HOME protects user Maven-local data. Full logs are directed to `/tmp/PNXRTP-continuation/logs`.

## Integration build result update

The exact pinned checkout helper ran against the restored temp repositories. Terra failed in `:platforms:bukkit:nms:v1_21_5:paperweightUserdevSetup` because Paperweight's `setupMacheSources` child Vineflower exited 143. 160 Terra tasks ran; no Terra shaded JAR gate passed, and helper consequently did not build Core or adapter. Full output: `/tmp/PNXRTP-continuation/logs/integration-build.log`. This matches the earlier recorded Paperweight failure. Do not rerun this expensive task without a changed condition or a targeted new diagnostic.

Next independent work: clone pinned TerraOverworldConfig at `445848bc9f9f28fab1d760f01f9a552d93944681` to the temp workspace; inspect and run its migration/content/bounds static gates; inspect current workflow ordering to determine minimum safe steps for Core and adapter compilation. Core checkout currently remains at exact baseline; no overlay application has been run yet.

## Clean checkout continuation — 2026-12-16

Active checkout `/workspaces/PNXRTP-LATEST`, branch `pnx-terra-standalone-integration`, starting HEAD `6bb64730c0ab91a35967426b09919f262f68c4bc`. See latest entry in `PROJECT_EXECUTION_LEDGER.md` for checks and generated test files. Pinned component checkouts, migrated pack, generated bounds and logs are in `.git/recovery-checkouts/`; component overlay was applied there. Stage 50 retry output is `.git/recovery-checkouts/stage50-retry.log`. Check its final result before another run. Root tests passed; runtime and gameplay remain unverified. Next: diagnose previous Terra `setupMacheSources` exit 143 with current resource/process evidence; then build the exact patched Terra/Core/adapter if justified, followed by actual server generation and save/restart acceptance. Do not equate static Stage 50 with runtime proof.

Stage 50 retry reached the final runtime contract, where a generic type inference error prevented compilation. The lifecycle test now supplies `<FakeChunk>` explicitly and `run-runtime-contract-compile.sh` passes. Earlier phases of that retry passed, including compaction; full runner has not been rerun after the fix. See latest ledger entry.

A separate run of the saved Vineflower command completed successfully with ZIP integrity PASS; the original SIGTERM cause remains unknown. Integration helper started against isolated overlaid pinned checkouts; consult `.git/recovery-checkouts/logs/integration-build.log` and the process state for its actual outcome before any retry.

Terra, Core and adapter compiled after fixing explicit generic inference in the adapter finalizer; see ledger for artifact hashes and validation scope. Runtime smoke ConfigPack path fixed. Preserving smoke runner started; inspect `.git/recovery-checkouts/runtime-run.log`, `.git/recovery-checkouts/runtime-output/server.log` and process status for result. Preserve runtime world for save/restart investigation.

Runtime smoke exited 1: Terra plugin loaded but Sponge schematic Java block properties failed PNX translation (`minecraft:sandstone_stairs` property `facing`), so pack registration and world creation failed. See latest ledger entry and preserved server log/world. Next: implement and test exact, fail-closed Java-to-PNX schematic state translation (including direction, corner and waterlogging semantics), regenerate adapter, rerun preserved runtime smoke; do not silently drop unsupported properties.

## Fresh checkout continuation — 2026-12-16

Active working directory `/workspaces/PNXRTP-LATEST`, branch `pnx-terra-standalone-integration`, starting HEAD `9052a6893e73edbd76446c8170798a3b42ab0e0f` (matched remote at clone). Previous latest directory, including component builds and smoke evidence, was preserved with permission at `/workspaces/PNXRTP-LATEST-PRESERVED`; original `/workspaces/PNXRTP` is clean at `6bb64730c0ab91a35967426b09919f262f68c4bc` and has not been modified. Earlier references to current HEAD and temporary paths above are historical.

Added schema-gated Java stair facing/half mappings in candidate `PNXBlockStateDelegate.java`; Java 21 delegate contract passed. This is incomplete: shape and waterlogged properties still prevent the recorded ConfigPack load. Preserve strict rejection until semantics are verified. The preserved migrated pack has 25 readable schematics and 112 stair palette entries, all `waterlogged=false`, with straight and outer-corner shapes; see latest ledger. `CanonicalBlockState` currently disallows the colon in PNX `minecraft:corner`, an additional issue to resolve carefully. No new runtime or Bedrock validation was performed. Next implement and test shape/water handling against actual pinned PNX, build adapter and rerun smoke; inspect actual chunks and save/restart after pack registration succeeds. Root Gradle test result is recorded in the ledger once complete.

Root `./gradlew test --console=plain` completed successfully in 3m34s (7 tasks executed, 2 from cache), but emitted block-color errors, level-thread division-by-zero and block-entity fixture errors; investigate independently. The test pass does not verify Terra runtime. The Java 21 narrow delegate contract passed. See the latest ledger for details.

## Main-checkout continuation — 2026-12-16

Active `/workspaces/PNXRTP`, branch `pnx-terra-standalone-integration`, starting updated HEAD `440827cfaa2ed1bb71883175a925451424df591b`. `PROJECT_DOCUMENT_CATALOG.md` inventories tracked documents and integration artifacts, but complete reading/traceability remains open. See latest `PROJECT_EXECUTION_LEDGER.md` and roadmap for this cycle. Stair shape mapping and namespaced PNX properties pass focused contracts; they are not yet a runtime fix because waterlogged intent is absent from the adapter representation. Do not ignore it: both `PNXProtoChunk` and `PNXServerWorld` otherwise infer fluid from the previous block/layer. Implement tri-state water intent through Terra state and placement, test round-trip and WAL layer behavior, build actual adapter and rerun preserved smoke. Bedrock acceptance remains external and unverified. The current root test log is `.git/stair-root-test.log`. Isolated adapter plus exact Core JAR for build are `.git/integration-continuation/`.

Root test passed in 2m29s (4 executed, 5 up-to-date); actual copied pinned adapter assembled offline in 26s against saved Core JAR, adapter SHA-256 `bd0ddd781a393bfc97b582aa515c71d4979a7867087a0cf3fc0e16d1832ea109`; see latest ledger. Test-created untracked fixtures must be preserved. Continue tri-state water intent implementation and regression tests before runtime smoke.

Correction: fixture paths observed during test execution disappeared when tests completed; final Git status before commit contained no untracked fixtures. No manual cleanup was performed.

## Water-intent and Sponge runtime continuation — 2026-12-16

Started at `c0e9f0257c351e48e5b02d2d01d5bac4968bddff` on `pnx-terra-standalone-integration`. Explicit waterlogged intent is now carried through parsed Terra states and applied by both ProtoChunk and transactional structure placement; Java contract tests, root test and pinned adapter build pass. This remains incomplete: world/ProtoChunk readback does not reconstruct the water flag, and live layer writes, cross-chunk WAL/replay and save/reload are unverified. See the latest `PROJECT_EXECUTION_LEDGER.md` for exact paths/results.

Five fresh preserved runtime probes still failed before pack registration. After wall, iron-bars, Java/Bedrock stair IDs and single slab aliases, the latest failure is `PNX block minecraft:chest has no property facing`, in `.git/integration-continuation/slab-runtime-output/server.log`. Four Sponge mob-room schematics contain chest/spawner BlockEntities, but pinned Sponge loader reads palette/block data only and its generator never forwards those BlockEntities. Do not silently drop chest `type` or NBT. Continue by designing and testing Sponge BlockEntity intent capture, chest orientation/pairing and durable cross-chunk restoration, alongside water readback/replay. The independent build/probe artifacts are under `.git/integration-continuation/`; preserve them. Full document traceability and Bedrock acceptance remain open.

### 2026-12-16 runtime continuation checkpoint (HEAD `80d4117efa6f8f0b29d713e06b27dc7ea89c44b3`)

- Working tree contains three uncommitted candidate edits: `BlockStatePropertyBridge.java`, `PNXBlockStateDelegate.java`, and `run-delegate-contract-compile.sh`.
- Last focused Java 21 delegate contract passed. Isolated Adapter assembled against the pinned Core jar; latest adapter build + runtime run reached ConfigPack parse but failed on `minecraft:brown_mushroom_block` property `down`. Log: `.git/integration-continuation/chest9-runtime-output/server.log`. Preserve all `.git/integration-continuation/*-runtime-output` folders and logs.
- Changes made after HEAD add chest `type=single` default-only handling (reject double chest type), spawner identifier mapping, sculk vein face-bit packing, bubble-column drag alias, double-plant half alias, bamboo age/leaves aliases and default-only stage handling. See latest append in `PROJECT_EXECUTION_LEDGER.md`; these candidate edits are not yet added to the production patch series or committed.
- **Do not claim runtime success:** Terra config pack has not registered, no world/chunks were generated. `waterlogged` readback, dual placement path, WAL/recovery and save/reload remain unverified; Sponge schematic BlockEntities are still dropped by pinned Terra addon; no Bedrock client/gameplay acceptance.
- **Immediate next command/task:** inspect `BlockBrownMushroomBlock`/`HUGE_MUSHROOM_BITS` and config's mushroom directional states; establish verified mapping before changing code. Then run `bash PNX-Terra-stages1-36-unified-candidate/validation/run-delegate-contract-compile.sh`, rebuild isolated adapter offline against `.git/integration-continuation/powernukkitx.jar`, and rerun preserved-output smoke to expose next issue.

### 2026-12-16 follow-on checkpoint — campfire signal state is current runtime blocker

- Branch `pnx-terra-standalone-integration`, HEAD `58b739d672cff1a371bc0ee32836e4329b602dcd` before pending state-compatibility changes; branch had been pushed and matched origin at that point.
- Focused Java 21 delegate contract passes. Isolated Adapter `assemble shadowJar` passes against pinned Core source revision `94366754702c88cdeea2a4f6316a6785c1099251`; latest artifact SHA-256 `8277e7cb90734366466576c5ceee4a621e15e7dc547d4658d89aa0ef4d36c34f`.
- Latest preserved runtime evidence is `.git/integration-continuation/state9-runtime-output/server.log`: Terra reaches ConfigPack palette parsing and fails on PNX campfire lacking `signal_fire` while parsing `minecraft:campfire[lit=true,signal_fire=true]`. ConfigPack is not registered, no world/chunks are generated. Do not strip this property silently; four geothermal scripts rely on signal-fire smoke. Previous exact failures are preserved under `.git/integration-continuation/*-runtime-output`.
- Candidate source currently has further uncommitted state schema fixes after `58b739d`: mushroom all-false face flag omission with true rejected; bamboo stage→`age_bit` with age=1 omitted; crop age→growth for exact 0..7 schema; sugar cane→reeds and age→age_16; leaves persistent→persistent_bit and validated distance omission; dripstone direction/thickness mapping; ladder mounted-face orientation; campfire lit→extinguished; aliases for sugar cane, cobweb, flowering azalea leaves. Focused contracts/build/runtime above include these candidate edits.
- A test output directory `PNX-Terra-stages1-36-unified-candidate/validation/delegate-contract-build/` is untracked; preserve it unless deliberately regenerated/ignored.
- **Next:** inspect `BlockCampfire`, its BlockEntity and Bedrock block-state/runtime behavior; determine whether signal-fire can be represented faithfully with existing protocol semantics or requires a Core change plus behavioral tests. Keep all work on this branch. After a meaningful implementation rerun focused contract, root tests if Core changes, pinned Core/Adapter build and smoke. Then continue remaining pack errors and structure BlockEntity integration.
- Waterlogged is still not accepted: readback, dual placement path, cross-chunk WAL, save/reload absent. Sponge addon BlockEntity forwarding remains absent. Bedrock client unavailable/unverified.
