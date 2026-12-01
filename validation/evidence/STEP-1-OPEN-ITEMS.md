# R16 Step 1 — open infrastructure constraints

Date: 2026-12-01
Branch: `R16`
Commit at recording: `1b17dba9d6a3ba464ff5e04b8e0fc40c2247f3d6`

## buildForGithubAction

**VERIFIED.** The pinned upstream PowerNukkitX `build.gradle.kts` defines `buildForGithubAction` with dependencies `compileJava`, `processResources`, `classes`, `jar`, and `shadowJar`. The definition does not depend on `test`, `check`, `testFast`, or `checkFast`. No workflow replacement is needed.

## CI status at recording

- `test-required`: **GREEN** on `1b17dba9d6a3ba464ff5e04b8e0fc40c2247f3d6`, run [#46742860569](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46742860569). All 13 required checks completed successfully.
- `build`: **IN PROGRESS** on `1b17dba9d6a3ba464ff5e04b8e0fc40c2247f3d6`, run [#46742860635](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46742860635). Step 1 remains open until this job and the required tests are green on the current HEAD.

## Deferred daily schedule

Ежедневный scheduled-запуск `test-full-report` отложен: default branch — `main`, инфраструктурные изменения туда не переносятся. Workflow в R16 содержит только `pull_request` и `workflow_dispatch`; `schedule:` отсутствует. Возвращать schedule без отдельного решения нельзя.

## Branch protection risk

Branch protection API вернул 403. Прямой push в R16 технически не запрещён. `test-required` запускается на push и PR и сигнализирует о провале, но не отклоняет уже принятый push. Это остаётся риском администрирования, но не блокером определения/работы CI.

## Script/workflow audit

Проверка `validation/verify-upstream-build.sh`:
- `-x test`: отсутствует.
- Gradle task `build`: отсутствует (используются явные задачи упаковки, включая проверенную `buildForGithubAction`).
- Gradle task `check`: отсутствует.
- Wrapper invocations are executed from the respective Terra, PNX, and adapter directories; no root-R16 `./gradlew` invocation is used by the build workflow.

## Scope constraints

- No changes to `main`.
- R15 remains at `49f97af9611b2759faa83cf43407092a4b5ae330`.
- No game source files changed as part of this infrastructure step.
- Step 2 and later project steps have not been started.
- BUILD-001 will be added after a final CI result is available.
