# R16 WAL retention and compile-only build plan

Date: 2026-12-01  
Base commit: d5eac5a877b4d1beac4100ce0b67ad63f3dcc1e3

## WAL policy implemented

The journal's authoritative indexes are bounded without deleting information needed for idempotency or recovery.

| Retained state | Hard ceiling |
|---|---:|
| Placement records | 25,000 |
| Encoded placement payload | 64 MiB |
| Anchor identities | 100,000 |
| Applied chunk identities | 100,000 |
| Entity UUID ownership records | 100,000 |
| Placement-to-target index entries | 250,000 |
| Retained event history | 450,000 |
| Target chunks per placement | 256 |

When event history reaches its ceiling, checkpoint/compaction is attempted first. If the compacted authoritative indexes still reach a ceiling, the journal refuses the next append and refuses oversized recovery with an explicit IOException. No committed placement, anchor identity, applied digest or UUID owner is evicted. This prevents a false sense of safety from TTL/LRU deletion.

The policy guarantees bounded memory per journal shard but imposes a capacity ceiling. A truly endless world needs a disk-backed sharded index, active-partition loading and transactional proof before any partition can be evicted. That larger storage architecture is not claimed complete.

## Source integration

- Canonical PlacementJournal.java and PlacementRecord.java are copied into the adapter checkout by apply-stages1-48.sh.
- The script compares both installed files byte-for-byte against the candidate source tree.
- The same limits are enforced on normal append and checkpoint/WAL recovery.
- Target-index fan-out is capped before a placement can be durably appended.

## Build policy

- R16 full build runs on push to R16 or workflow_dispatch.
- Terra, PNX and adapter Gradle builds explicitly use -x test.
- Stage 50 acceptance and headless runtime smoke are excluded from this compile/package workflow.
- Manual regression workflows remain available but do not run automatically on every development push.
- The build still performs pinned checkout, ConfigPack migration/inventory, bounds generation, patch application, component builds, JAR validation and SHA-256 inventory.

## Verification status

The full build has not yet run on this source checkpoint. The build workflow is triggered only after this complete source edit set is committed. Build outcome, artifact names and hashes must be recorded here after Actions finishes.

Production deployment remains blocked until compile/package and separate runtime/recovery certification pass.
