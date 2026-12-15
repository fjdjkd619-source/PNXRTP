# Codex recovery state

Updated: 2026-12-15 17:27 UTC

## Active objective

Continue Stage 1.5 from ledger LOG-0279. Complete the pinned Terra full assemble, investigate Vineflower exit 143 with retained logs/process diagnostics, run the integration helper after Terra succeeds, audit package/deployment/manifests/checksums, then certify Stage 1 if its full criterion is met. Do not start Stage 3, launch PNX, or run runtime smoke. Stage 2 begins only after Stage 1 certification.

## Repository state

- Branch: `pnx-terra-standalone-integration`
- HEAD: `f766dc3f1a71f1c6653cf96b33ca2837038fd101`
- Existing uncommitted changes are preserved.
- `CONTRIBUTORS.md` contains the fork checkpoint entry `fjdjkd619-source via GPT-6`.
- `AGENTS.md` is unmodified. `i-didnt-check-my-work.md` must remain in place.

## Build preparation

- JDK 21: `/usr/local/sdkman/candidates/java/21.0.13.0+2-ms`
- JDK 25: `/usr/local/sdkman/candidates/java/25.0.5.0+2-ms`
- Pinned Terra checkout: `/tmp/PNXRTP-stage15/terra` at `016961c19c41c2501737599175937ae40699beb1`, restored during LOG-0282 and prepared with the four previously documented deterministic build-only edits.
- Pinned PNX checkout: unavailable in this execution filesystem; no PNX task is needed before Terra succeeds.
- Pinned adapter checkout: unavailable in this execution filesystem; no adapter task is needed before Terra succeeds.
- Prior successful component builds are recorded in LOG-0278 but their raw logs/artifacts were not present at this session's start. They have not been repeated.
- SIGTERM cause remains unknown. The next Terra attempt must preserve the complete Gradle log and process/resource samples.

The Terra checkout has received only the deterministic build-preparation edits already present in `PNX-Terra-stages1-36-unified-candidate/validation/verify-standalone-core-build.sh` (Allay exclusion, Maven Central mirror, redundant Kotlin plugin removal, and the pinned 1.21.5 VillagerType compatibility fix). The clone and dependency/build command each used separate user approval. The pinned full assemble ran under JDK 21.0.13 and failed at Paperweight `setupMacheSources` with Vineflower exit 143. Complete output and one-second process/resource samples are retained under `/tmp/PNXRTP-stage15/diagnostics/`.

## Current status

Stage 1.3 and 1.4 are certified by LOG-0276/0277. Stage 1.5 and main Stage 1 remain IN PROGRESS. Stage 2 has not started. No PNX server/runtime smoke, commit, or push has been run.

## Next operation

Current stopping point (LOG-0288): direct pinned Vineflower invocation completed on Java 21 (exit 0; valid 6.7 MiB `decompile.jar`; trace did not record SIGTERM), but this does not explain the Paperweight child exit 143. The official full Terra assemble failed at `setupMacheSources`; a later offline retry in the restricted sandbox failed before Gradle tasks because local daemon TCP socket access was denied. An elevated offline full assemble was requested but aborted by the user before execution. Verified no build/trace process remains and no elevated-build output files were created.

Next step when authorized: run the pinned Terra full `assemble :platforms:bukkit:common:shadowJar` on JDK 21 with `--offline` and elevated local daemon socket access (no dependency download expected). If it passes, run the existing integration helper, complete Stage 1.5 artifact/deployment/manifest/checksum gates, and certify Stage 1 only when all criteria are met. Then proceed to Stage 2 without mini-stages, per user instruction. Do not launch PNX/runtime smoke, commit/push, or start Stage 3.
