
# PNXRTP CODEX PROJECT CONTEXT

## Project
PNXRTP / PowerNukkitX / Terra procedural fantasy generator.

## Authoritative documents
Read before every implementation task:

1. PROJECT_DOSSIER_MASTER.md
2. PROJECT_EXECUTION_LEDGER_10_STAGES.md
3. Relevant stage specifications.
4. Relevant architecture and implementation documents.

## Current development scope

Main stage: Stage 1.
Current mini-stage: 1.3.
Status: IN PROGRESS.

Do not start mini-stage 1.4 or any subsequent main stage.

## Authorized branch

pnx-terra-standalone-integration

Never modify:
- R16
- pnx-core-standalone

Verify actual branch and HEAD before changes.

## Technical environment

- Java 21
- Gradle
- Terra 6.6.1
- PowerNukkitX standalone integration
- PNX-Terra adapter

Verify actual dependency versions against repository files.

## Mandatory execution cycle

INSPECT
RECORD
PLAN
IMPLEMENT
TEST
VERIFY
RECORD

Update PROJECT_EXECUTION_LEDGER_10_STAGES.md
after every completed logical change.

## Restrictions

- Do not overwrite existing documentation.
- Do not invent APIs.
- Do not silently skip failing tests.
- Do not claim runtime verification without a real runtime test.
- Do not launch the PNX server without explicit permission.
- Do not commit or push without explicit permission.
- Preserve all unrelated changes.
- Never mark an incomplete stage as completed.

## Reporting

Report:
- Actual starting HEAD.
- Files inspected.
- Findings.
- Files changed.
- Tests and exact results.
- Remaining blockers.
- Next task.
