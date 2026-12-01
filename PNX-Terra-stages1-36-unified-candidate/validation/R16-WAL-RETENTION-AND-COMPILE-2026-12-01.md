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

## Corrective WAL audit — 2026-12-01

The deeper R16 source audit identified and corrected the following:

1. **Compaction/restart event-cap defect.** Compaction now builds the canonical deduplicated event list first and publishes that list in the checkpoint before marker publication and WAL truncation. The same compacted list is installed in memory only after the marker/truncate/directory durability sequence succeeds. The checkpoint retains the full sequence watermark, so gaps from deduplicated history are valid and newer WAL events resume at watermark + 1. Crash windows remain safe: before marker publication the checkpoint-covered original WAL is skipped on recovery; after marker publication recovery completes the truncate.
2. **Identity-string heap bound.** World keys are limited to 256 UTF-8 bytes consistently in append, WAL replay, checkpoint encode/decode and checkpoint validation. Aggregate anchor/applied identity key bytes are capped at 32 MiB. The placement payload ceiling continues to account for placement-key world names. Invalid UTF-8 is rejected instead of replacement-decoded.
3. **Adapter source parity.** The Stage 1–48 installer now installs and byte-compares the canonical JournalCheckpoint.java in addition to PlacementJournal.java and PlacementRecord.java. This ensures the checkpoint decoder enforces the same 256-byte world-key ceiling in the adapter that is compiled by CI.
4. **Regression tests.** Added a boundary test that seeds the retained event list to 450,000 entries, forces automatic compaction with a new WAL event, closes and reopens the journal, then checks placement state, event count and sequence watermark. Added tests for 256-byte UTF-8 acceptance, 257-byte rejection, anchor/applied/placement rejection, aggregate identity-byte fail-closed behavior and 256/257 target-chunk boundaries.

The new source/test changes are queued for push-triggered validation. The preceding full Gradle build [46539539222](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46539539222) succeeded on parent source HEAD 75fcc53be24c239cbfe3263763e4e6be05a5b73d; it does not include these corrective changes. The next build must verify the corrected source. Gradle -x test still means the full compile/package workflow does not execute Java regression suites; the separate R16 core-validation workflow must also pass.

Production remains BLOCKED pending current-source build, runtime generation, restart/replay and live-server certification.

## Verification status

The corrected source and adapter installer passed the full compile/package workflow on current commit f1a84d618f26eef9df3a5cd9aefad5b5a8e7c9fc: [run 46548574410](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46548574410). Stage 1–47 pinned patch validation passed: [run 46548574332](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46548574332). The separate push-triggered R16 core-validation workflow passed all 26 platform-neutral Java suites and the adapter contract suites: [run 46548574258](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46548574258). Artifact pnx-terra-r16-jars has ZIP SHA-256 420307c66883483891b0037c77a38593c4ba841090e96f0303c223b0aa4d8b2e. The full Gradle workflow excludes tests (-x test); tests run in the separate workflow.

Production deployment remains blocked until compile/package and separate runtime/recovery certification pass.
