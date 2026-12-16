# Gradle Performance and Persistent Cache Report

Date: 2026-12-16  
Branch: `pnx-terra-standalone-integration`  
Checkout HEAD during measurements: `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`

## Configuration

The existing worktree already enables the Gradle daemon, local build cache, configuration cache, parallel execution, G1GC, Kotlin incremental compilation/cache, and VFS watching. The pre-existing uncommitted `gradle.properties` change sets a 3 GiB heap, 768 MiB metaspace, and 3 workers. It is preserved. Three workers are a conservative setting for this build: Java compilation forks its own compiler worker and tests fork JVMs up to half of reported processors, each configured with a 2 GiB maximum. Raising Gradle workers to four without measurement could increase concurrent memory pressure; retain three for now.

`.devcontainer/devcontainer.json` sets `GRADLE_USER_HOME` to `/workspaces/PNXRTP/.gradle-user-home`, which is within the persistent workspace mount in Codespaces. The directory is ignored by `.gitignore`. Its observed size after measurements was about 318 MiB. It holds dependency artifacts/metadata, Gradle 9.9.3 wrapper distribution and daemon state, local build cache (`caches/build-cache-1`), configuration cache, Kotlin/compiler state and workers. Note: this Codespace session did not have that containerEnv exported to its shell, so measurements explicitly used `GRADLE_USER_HOME=/workspaces/PNXRTP/.gradle-user-home`. Rebuild/reopen the Dev Container to apply it automatically in future shells. `/home/codespace/.gradle` was left untouched.

No dependency verification metadata or Gradle dependency lockfiles were found. Existing source processing uses Lombok and JMH annotation processors; incremental Java compilation is enabled for both main and test compilation. Kotlin incremental compilation is configured, but this root build has no Kotlin source compilation task. Root Gradle settings describe one root build; Terra integration sources are a source set rather than a separate Gradle subproject.

## Configuration Cache correction

Initial `./gradlew test` passed but reported one Configuration Cache problem: `tasks.withType<Test>().configureEach { onlyIf { !project.hasProperty("skipTests") } }` accessed `Project` at execution time. The predicate was changed to capture a primitive Boolean during configuration using `providers.gradleProperty("skipTests")`; no skip behavior was changed. A subsequent run passed and stored Configuration Cache without reported problems. Configuration cache remains enabled.

## Measurements

Times are Gradle-reported wall times, on the current Codespace; they are not cold-machine benchmarks. No `clean` task was run and no cache directory was deleted. Dependency network traffic was not measured at the socket level; Gradle output showed no new dependency downloads in the repeat builds, and dependency resolution completed from existing caches.

| Run | Command | Result | Tasks | Cache / time |
|---|---|---|---|---|
| 1 | `./gradlew test` (initial shell used existing default Gradle home) | PASS, all reported tests passed | 9 actionable: 5 executed, 4 up-to-date | 3m 50s; first configuration cache store emitted the single `Project` predicate problem |
| 2 | `GRADLE_USER_HOME=/workspaces/PNXRTP/.gradle-user-home ./gradlew test` | PASS | 9 actionable: 2 executed, 7 up-to-date | 2m 32s; configuration cache stored cleanly |
| 3 | same `test` command unchanged | PASS | 9 actionable: 9 up-to-date | 1s; `Reusing configuration cache`, configuration cache entry reused |
| 4 | `... ./gradlew compileJava` with no source changes | PASS | 2 actionable: 2 up-to-date | 1s; cache reused |
| 5 | `... ./gradlew compileJava --info` after a temporary trailing-newline change in `CustomForm.java` | PASS | 2 actionable: 1 executed, 1 up-to-date | 5s; Gradle incremental compilation reported 1 class compiled in 2.474s and stored a build-cache entry |

The temporary source edit was restored from a byte-for-byte backup and verified equal with `cmp` before finalizing. It was never a product change. `compileJava --info` found a build cache key and stored the output; a distinct clean workspace/cache was not created to test a `FROM-CACHE` hit, in line with the instruction not to remove caches.

## Cacheability and remaining build issues

- Compile tasks are incremental and up-to-date; Gradle tracks stable source inputs, snapshots classpaths, and caches `compileJava` outputs.
- `test` and `jacocoTestReport` were up-to-date on the immediate repeat. Test execution itself is not treated as an output-reuse substitute for validating source edits; Gradle's normal inputs decide whether it reruns.
- Archive tasks set reproducible file order and disable preserved timestamps, which supports repeatable archive output.
- `generateGitProperties` is up-to-date on unchanged source state. It is tied to repository state and may rerun as Git metadata changes.
- `copyDependencies` syncs dependency files and is side-effectful; it is not assumed to be reusable across changed dependency inputs.
- Configuration Cache and local Build Cache both work for the tested `test` and `compileJava` paths after the predicate fix.
- Existing Gradle 9.9.3 output warns that `sourceSets.creating` delegate APIs used at `build.gradle.kts:140` are deprecated, and that some build features will be incompatible with Gradle 10. This is unrelated to cache failure and was not changed.
- No complete clean build was run; the first requested audit build was `test` without cache deletion. Full `buildSkipChores`, packaging, component build matrix, and Terra/adapter integration remain unverified in this performance check.
- A one-class incremental edit was measured. Its changed source was restored afterward, so final repository source returns to its prior contents.

## Recommendations

Keep daemon and the workspace-local Gradle home enabled. Open/rebuild the Dev Container so `containerEnv` is present in all shells. Use the same `GRADLE_USER_HOME` path for subsequent sessions. Do not run `clean` between iterative builds. Keep three Gradle worker leases unless a representative full-build measurement demonstrates four is faster without memory contention. Review the deprecation warning separately before any Gradle major upgrade. Test exact pinned Terra/adapter tasks in their own worktrees because root results do not prove their Configuration Cache or Build Cache compatibility.

Follow-up confirmation: after the measured source edit was restored, `GRADLE_USER_HOME=/workspaces/PNXRTP/.gradle-user-home ./gradlew compileJava --console=plain` completed in 2s with `:compileJava FROM-CACHE`, 1 cached task and 1 up-to-date task. This confirms local Build Cache restoration on the same workspace after outputs were replaced by the one-source incremental compile; it is not a clean-workspace cache hit.

## Follow-up full packaging build (2026-12-16)

- `GRADLE_USER_HOME=/workspaces/PNXRTP/.gradle-user-home ./gradlew buildSkipChores --console=plain`: BUILD SUCCESSFUL in 30s; 7 actionable tasks, 3 executed and 4 up-to-date; Configuration Cache entry stored.
- Immediate repeat: BUILD SUCCESSFUL in 2s; 7 actionable, 1 executed and 6 up-to-date; Configuration Cache reused.
- Third unchanged repeat: BUILD SUCCESSFUL in 792 ms; all 7 tasks up-to-date; Configuration Cache reused.
- No clean task or cache removal. This is the root PowerNukkitX build/package path, not the separate pinned Terra/adapter integration assemble.
