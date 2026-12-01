# R16 upstream packaging task inventory

This file is the explicit task contract for the blocking `build` job. All Gradle
commands run from the checked-out upstream repository directory, never from the
PNXRTP repository root.

Pinned upstreams:

- Terra: `PolyhedralDev/Terra@016961c19c41c2501737599175937ae40699beb1`
- PowerNukkitX: `PowerNukkitX/PowerNukkitX@c57499365737654eca32df008751ef6bca5af142`
- PNX-Terra: `PowerNukkitX-Bundle/PNX-Terra@74318b4a1eae95322550f12d5eb8a76d92a93731`

## Terra

Working directory: `terra/`

```bash
./gradlew --build-cache --parallel --max-workers=2 assemble :platforms:bukkit:common:shadowJar --stacktrace
```

- `assemble`: normal main artifact assembly.
- `:platforms:bukkit:common:shadowJar`: required shaded Bukkit-common distribution consumed by the PNX adapter.
- The pinned Terra `configureDistribution()` attaches `installAddons` as a finalizer of `shadowJar`; that task packages the addon JARs into the shaded distribution. The task also depends on the default-pack download and resource-manifest generation configured on `processResources`.
- Terra's root `build` task is intentionally not invoked: its additional `check` lifecycle is not part of this job.

## PowerNukkitX

Working directory: `pnx/`

```bash
./gradlew --build-cache --parallel --max-workers=2 assemble buildForGithubAction publishToMavenLocal --stacktrace
```

- `assemble`: normal main artifact assembly.
- `buildForGithubAction`: pinned upstream custom packaging task. Its declared dependencies are `compileJava`, `processResources`, `classes`, `jar`, and `shadowJar`; the latter creates the runnable `build/powernukkitx.jar`.
- `publishToMavenLocal`: required so the adapter build consumes the exact patched PNX checkout.
- The upstream `buildForGithubAction` task does not depend on `test` or `checkFast`. Its source description explicitly separates CI packaging from tests.

## PNX-Terra adapter

Working directory: `adapter/`

```bash
./gradlew --build-cache --parallel --max-workers=2 assemble shadowJar -PpnxJar="$PNX_BUILT_JAR" --stacktrace
```

- `assemble`: normal main artifact assembly.
- `shadowJar`: required runnable adapter JAR. The pinned adapter's `build` task adds `shadowJar` as a dependency; it is named explicitly here rather than invoking `build`.
- `pnxJar` points to the exact runnable JAR produced by the preceding PNX packaging tasks.

## Exclusions and guarantees

- No `build`, `check`, `checkFast`, `test`, `testFast`, or `-x test` invocation is used by the blocking packaging job.
- Tests are owned by `test-required` and `test-full-report`.
- This list is derived from the pinned upstream Gradle scripts and the task dependencies declared there. If an upstream pin changes, re-audit the task graph and update this file before changing the workflow.
