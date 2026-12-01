# R16 status

Snapshot: 2026-12-01
Branch: `R16`
Repository: [fjdjkd619-source/PNXRTP](https://github.com/fjdjkd619-source/PNXRTP)

## Phase 0 — Step 1: CI/build gate

**Status: IN PROGRESS.** The required-test job is green on source commit `1b17dba9d6a3ba464ff5e04b8e0fc40c2247f3d6`; the blocking build job on the same commit is still running. Step 1 is not closed until both jobs are green on the current R16 HEAD.

- Blocking build workflow: [run #46742860635](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46742860635) — in progress at snapshot time.
- Required tests: [run #46742860569](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46742860569) — success; all 13 required checks passed.
- `buildForGithubAction` in pinned PowerNukkitX `build.gradle.kts` was inspected. Its dependencies are compile/package tasks only; it does not depend on `test`, `check`, `testFast`, or `checkFast`.
- `test-full-report.yml` is limited to `pull_request` and `workflow_dispatch`; no `schedule:` trigger.

## Other verified facts and limits

- `validation/verify-upstream-build.sh` contains no `-x test`, no Gradle `build` task invocation, and no Gradle `check` task invocation. It invokes wrappers from each upstream repository directory.
- The root `PROJECT_DOSSIER_R16.txt` already exists and contains the historical technical dossier; this session appends the Step 1 infrastructure decisions rather than replacing it.
- Runtime/live-server generation certification is outside this CI gate and is not claimed by this status file.

## Open risks / deferred items

1. Branch protection remains unavailable: the API returned 403. Direct pushes to R16 are not technically rejected; this is an administration risk, not a blocker for the CI definitions.
2. The daily scheduled `test-full-report` run is deferred because the repository default branch is `main`; no schedule is configured on R16.
3. This snapshot was taken before the build run completed. The final Step 1 decision must use CI results on the then-current R16 HEAD.

## Evidence

- [Step 1 open items](validation/evidence/STEP-1-OPEN-ITEMS.md)
- BUILD-001 is to be recorded after the build gate reaches a final result.
