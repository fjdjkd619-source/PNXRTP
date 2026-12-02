# R16 Step 1 — open infrastructure constraints

Date: 2026-12-02
Branch: `R16`
Commit audited: `9f4ad84f9ab374c0e83514abaaf0eef472d565b7`

## buildForGithubAction

**VERIFIED.** Pinned upstream PowerNukkitX commit `c57499365737654eca32df008751ef6bca5af142`, file `build.gradle.kts`, defines `buildForGithubAction` with dependencies `compileJava`, `processResources`, `classes`, `jar`, and `shadowJar`. No dependency on `test`, `check`, `testFast`, or `checkFast` is declared. The workflow can retain this task.

## CI status

- `test-required`: **GREEN** on `9f4ad84f9ab374c0e83514abaaf0eef472d565b7`; run [#46743809628](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46743809628). Job conclusion: success, exit code 0. All 13 required checks passed.
- `build`: **IN PROGRESS** on `9f4ad84f9ab374c0e83514abaaf0eef472d565b7`; run [#46743810139](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46743810139). The upstream compile/package step was still running at the last API check; no final exit code is available. Step 1 is **not closed**.

The evidence file `BUILD-001.md` records this state as BLOCKED rather than claiming a successful build.

## Deferred daily schedule

The daily `schedule:` trigger for `test-full-report` is deferred until a separate decision. The workflow on R16 has only `pull_request` and `workflow_dispatch`; no `schedule:` trigger is present. The repository default branch is `main`, and infrastructure is not to be added there.

## Branch protection risk

Branch-protection API access returned HTTP 403. Direct pushes to R16 are therefore not technically rejected. The required workflow runs on push and PR and reports failures, but it cannot reject a push already accepted by GitHub. This remains an administration risk, **not a blocker** for the CI workflow definition.

## Build script / workflow audit

For `validation/verify-upstream-build.sh`:
- `-x test`: absent.
- Gradle task `build`: absent as a task invocation.
- Gradle task `check`: absent as a task invocation.
- PNX invokes `assemble buildForGithubAction publishToMavenLocal`; `buildForGithubAction` has been inspected as described above.
- Terra, PNX, and adapter wrappers are invoked after changing directory to the corresponding upstream checkout. No root-R16 `./gradlew` call is made.

## Scope constraints

- No changes to `main`.
- R15 is not modified; its previously audited SHA is `49f97af9611b2759faa83cf43407092a4b5ae330`.
- No game source files were changed for this infrastructure evidence update.
- Runtime smoke remains local/manual in phase 0; this CI evidence does not certify live-server generation.
- Step 2 and later phases have not been started.
