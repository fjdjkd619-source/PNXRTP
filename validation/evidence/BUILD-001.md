# BUILD-001 — R16 phase 0, step 1

- **Evidence ID:** BUILD-001
- **Related task:** Phase 0, Step 1 — CI/build gate
- **Date:** 2026-12-02
- **Branch:** R16
- **Commit SHA tested:** `9f4ad84f9ab374c0e83514abaaf0eef472d565b7`
- **Tester / Reviewer:** Not recorded / not assigned

## Environment

- Java: Temurin 21 (configured by both workflows)
- PowerNukkitX: `c57499365737654eca32df008751ef6bca5af142`
- Terra: `016961c19c41c2501737599175937ae40699beb1` (Terra 6.6.1)
- PNX-Terra adapter: `74318b4a1eae95322550f12d5eb8a76d92a93731`

## Execution

### build

- Workflow: [R16 build and JAR artifacts — run #46743810139](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46743810139)
- Workflow file: `.github/workflows/build.yml`
- Build script command executed by the workflow:

```bash
bash candidate/PNX-Terra-stages1-36-unified-candidate/validation/verify-upstream-build.sh \
  --pnx "$GITHUB_WORKSPACE/pnx" \
  --terra "$GITHUB_WORKSPACE/terra" \
  --adapter "$GITHUB_WORKSPACE/adapter"
```

- PNX Gradle tasks in the script: `assemble buildForGithubAction publishToMavenLocal`.
- Status at evidence capture: **IN PROGRESS** (compile/package step); exit code: **not yet available**.
- Log: [GitHub Actions build run](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46743810139).

### test-required

- Workflow: [R16 required tests — run #46743809628](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46743809628)
- Workflow file: `.github/workflows/test-required.yml`
- Result: **SUCCESS**, exit code **0**.
- All 13 required checks completed successfully.
- Log: [GitHub Actions required-test run](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46743809628).

## Result

**BLOCKED** — the required-test gate passed, but the blocking build had not reached a final successful conclusion at evidence capture. Step 1 cannot be closed until build and test-required are both green on the current R16 HEAD.

### What was checked

- Pinned PNX `buildForGithubAction` task definition: dependencies are `compileJava`, `processResources`, `classes`, `jar`, and `shadowJar`; no `test` or `check` dependency is declared.
- Required-test workflow: all 13 checks passed.
- Build script contains no `-x test`, no Gradle `build` task invocation, and no Gradle `check` task invocation.
- Full upstream compile/package result: pending.
- Runtime/live-server smoke and generation certification: not tested by this evidence.

## Open risks

1. Branch protection API returned 403. Direct pushes to R16 are not technically rejected; this is an administration risk, not a blocker for the workflow definition.
2. The `build` job is still in progress; no successful build result is claimed.
3. Scheduled `test-full-report` execution is deferred until a separate decision because the default branch is `main`. No `schedule:` trigger is configured.
4. Runtime smoke remains local/manual in phase 0; CI does not prove live-server generation or certification.
5. The full non-blocking test report is separate from the required-test gate and is not a substitute for runtime certification.
