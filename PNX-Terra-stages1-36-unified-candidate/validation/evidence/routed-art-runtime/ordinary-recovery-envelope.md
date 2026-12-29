# Scoped maintenance reservation in canonical grouped-shard recovery

2026-12-29, source candidate on work/r16-full-20261228. This is a source
fix to the existing public grouped-shard recovery constructor, **not selection
of the native V5–V9 derived database or stable-input scheduler in production**.
The existing 1060 MiB maintenance envelope, non-journal memory floor, cgroup
checks, WAL force/CRC/checkpoint semantics and derived publication remain.
Only nonempty ordinary grouped constructor replay borrows temporary child leases
from the already admitted exclusive maintenance lease. Empty, block-only,
legacy comparison, publication callbacks and live writes are outside the scope.

## Anchor of evidence
Clean CI 52429316402, head 51900185061ea0464a68b7e83ebcc8444356c7a2,
artifact 18107096163, ZIP SHA256
74d1d58f67256bf1f2a6ed75b8124727ee31594608b4364d2a35c0075aacdbf1,
all 1630 member checksums verified. Core 0de88ce92c447d1047a26c78ae2d426ae45640bb63f1377a8914db1a50ce65b4,
adapter 5200d241d9a30a60ee10177349414cd5ca02e672a380d8755813311538053bed.
Candidate three canonical source classes compiled with JDK25 --release 21,
preceding the unchanged clean adapter on classpath. Full clean build pending.
Borrow parent globally visible; every child checks actual live memory and
other reservations; owner-thread only, bounded cap, zero-byte leases tracked,
foreign close rejected even on parent, gate cannot be released mid-scope.

## Full authentic ordinary replay
Input is exact stopped Study10 V5 WAL from private restart source kit,
137699893 bytes, SHA256
533921c2f8d57e673be8c4160232837d24c61b5e4cf9ce169197871a9cdaaf7e.
No checkpoint/marker. Both public grouped-shard modes received the same WAL
in separate directories on the same 20 GB workspace disk; Xmx2560m, 3 visible
processors, explicit heap-only diagnostic. No production cgroup or host test.

| measurement | clean | scoped source |
|---|---:|---:|
| CRC/sequence events | 328145 | 328145 |
| placements | 325410 | 325410 |
| anchors completed | 1365 | 1365 |
| ACK | 5 | 5 |
| open ms | 136757 | 137846 |
| raw replay ms | 132050 | 132963 |
| explicit full GC | 0 | 0 |

All 11726 files in the ready index are exact byte/hash matches, 168915081
logical bytes, manifest SHA256
3fdbef254a21eff4498c6cf67323374b561ff3d460cae7d857449c91d7b2485b.
Both authoritative WALs unchanged. No throughput gain asserted; this proves
equivalence of scoped ordinary replay at this input. Earlier separate tmpfs
candidate passed in 51.897s, control hit real FileStore reservation denial;
that unmatched comparison is not used as speed evidence.

## Meaningful pressure regression from the new Echo dungeon
Same exact draft a05edbbfa1f37b27dc046d89a39cbb58ebc338a03196823b0f7af3280a6b3bef
compiled native on both clean and scoped source classpaths, Xmx2100m, 2
visible processors, heap-only. Clean first trial cold actor-only journal
opening failed at indexPlacement: requested 49565536, available 19579416
(after reclaim; initial available 19632952). The admitted maintenance
parent was already accounted. Scoped candidate at the same heap and same
inputs passed all eight native geometry/actor-WAL reopen trials (64 actors,
144 stacks). No floor or heap increase. This is real old-red/new-green,
not a simulated capacity calculation; it is not an OOM or host claim.
The actor-only WAL proofs are not proof of full natural dungeon generation.

## Contracts
18 journal contract classes run locally; 17 first-pass, one disk boundary
test raced real writes to the shared filesystem by the concurrently running
authentic comparison. It passed unchanged in a quiet repeat. Includes
RecoveryEnvelopeScopeTest (new), GroupedRecoveryPublicationTest,
JournalHeapBudgetTest, JournalMaintenanceGateTest, failed-open cleanup and
admission, compaction, poison, capacity, shard preflight, close, disk,
scheduler grouping, group durability, append rollback, legacy policy,
checkpoint and external compactor cleanup. New test included in clean CI.
No live server, no user world, no change to diagnostic native derived release
selection. Next: clean CI, actual active Study11 fresh/restart, stable policy,
native derived backend and real target host/client gates.
