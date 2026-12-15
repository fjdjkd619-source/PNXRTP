# Stage 1.5 execution plan for the local Android ARM64 device

## Goal

Finish Stage 1 with evidence while minimizing repeated work, avoid exhausting Android memory, and expose failures as early as possible. Stage 2 starts only after the ledger's Stage 1 certification criteria pass.

## Current evidence

- Terra pin `016961c19c41c2501737599175937ae40699beb1`, Core pin `94366754702c88cdeea4a2f6316a6785c1099251`, adapter pin `74318b4a1eae95322550f12d5eb8a76d92a93731`.
- Terra runs on JDK 21 with Gradle 8.12. Core uses JDK 25 and Gradle 9.9.3. Adapter uses JDK 25 and its wrapper Gradle 8.13.
- The isolated Terra checkout includes the Stage 1–48 overlay, the documented compatibility preparation edits, and the confirmed SoloStudios Tectonic repository.
- Earlier Terra attempt failed downloading `error_prone_annotations:2.21.1` from Maven Central due to TLS EOF. The artifact subsequently returned HTTP 200 from Central and the configured Google mirror.
- Current run is `assemble :platforms:bukkit:common:shadowJar`, Gradle 8.12, `--parallel --max-workers=2`, build cache enabled. Log: `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0302.log`. At the latest check, Paperweight had finished `setupMacheSources` in 4m32s and `:platforms:mixin-lifecycle:compileJava` was active. Available RAM was 3.4 GiB, free swap 6.1 GiB, disk free 150 GiB. No final result yet.

## Execution order

1. Let the active two-worker Terra run finish. Preserve its log and cache. Check exit status and verify exactly one shaded Bukkit-common JAR exists, then inspect its manifest and SHA-256. A JAR appearing on disk without `BUILD SUCCESSFUL` and gate checks is not a pass.
2. If Terra fails, classify the first failing task from the full log. For a transfer failure, probe the exact artifact URL with TLS verification and use only already configured repositories or a confirmed mirror. For a source error, inspect the exact pinned source and apply the smallest fix in the isolated checkout. Do not clear caches.
3. Once Terra passes, run the existing integration helper with the pinned Core, Terra and adapter paths. Keep one or two workers based on observed RAM. Use Java 25 for Core and adapter as the helper requires. Save separate logs and verify each artifact immediately.
4. Run the existing package, deployment, plugin manifest and checksum gates against produced artifacts. Keep runtime server and smoke acceptance separate and report any gate that cannot run on this device.
5. Close Stage 1 only when all five mini-stage criteria and final audit evidence in the ledger pass. Then begin Stage 2 by its API-compatibility specification, fixing and verifying one boundary at a time.

## Speed and resource choices

- Keep `--parallel --max-workers=2` for Terra. Four workers previously caused the Android environment to terminate the process before Gradle wrote a final result. One worker was stable but slower. Two is the current measured compromise.
- Keep the existing Gradle user home and build cache. Do not run `clean`, remove caches, or redownload completed artifacts.
- Reuse the Gradle daemon between sequential invocations when possible. This avoids repeated JVM startup and preserves configuration/cache state.
- Keep builds sequential. Do not overlap dependency downloads, compilation, Vineflower, or other heavy JVM processes.
- Use offline mode only after logs and cache inspection confirm all required artifacts are present. Otherwise allow normal TLS-verified resolution and retain its full log.
- Do not lower JVM heap preemptively. First inspect active heap/RSS and available memory. Vineflower's known `-Xmx4G` demand is a separate high-memory risk and must not overlap another build.

## Why this order

The ledger makes full integration build and final artifact/deployment/manifest/checksum audit the Stage 1.5 gate. Existing CI and source history provide substantial Stage 1–48 implementation, so broad source rewrites would add unverified changes. The recent failure was a transient repository TLS error, and the same artifact was reachable on a subsequent probe. The current two-worker run has passed the prior Paperweight setup point, so interrupting it would discard useful execution progress. Completion therefore depends first on obtaining a full build result, then fixing only concrete failures, and applying the existing integration gates in their recorded order.

## Status discipline

Record each command, JDK, Gradle version, worker count, exit code, log path, artifact path, SHA-256 and relevant resource sample in `PROJECT_EXECUTION_LEDGER_10_STAGES.md` and `CODEX_RECOVERY_STATE.md`. Never infer a pass from partial log output. Never certify Stage 1.5 or Stage 1 until every required gate has evidence.
