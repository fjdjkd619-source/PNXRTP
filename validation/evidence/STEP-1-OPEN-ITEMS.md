# R16 Step 1 — open infrastructure constraints

Date: 2026-12-01
Branch: `R16`
Commit at recording: `4ef9b57364eeaea98d349c5728390df08dfcd05c`

## Deferred daily schedule

Ежедневный scheduled-запуск `test-full-report` отложен, потому что default branch — `main`, а инфраструктурные изменения в `main` запрещены. Включать после отдельного решения по default branch или после появления workflow в `main`.

The workflow on R16 intentionally has only `pull_request` (targeting R16) and `workflow_dispatch` triggers. It has no `schedule:` trigger. The repository default branch remains `main`.

## Branch protection risk

Прямой push в R16 технически не запрещён. `test-required` запускается на push и PR и падает при провале, но не отклоняет уже принятый push. Для запрета нужны branch protection rules; доступ к API вернул 403.

This is an open repository-administration risk, not a blocker for Step 1's CI workflow definition. No attempt was made to bypass the 403 and no branch-protection setting was changed.

## Scope constraints

- No changes were made to `main`.
- R15 was not modified; its observed head remains `49f97af9611b2759faa83cf43407092a4b5ae330`.
- Step 2 and later project steps remain unauthorized and were not started.
- Step 1 remains open until `build` and `test-required` are green on the then-current R16 HEAD, all 13 required checks have final non-empty statuses, the explicit-task grep checks are recorded, and the `buildForGithubAction` test behavior is verified (or explicitly marked not verified, in which case Step 1 cannot close).
