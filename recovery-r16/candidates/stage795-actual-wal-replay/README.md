# Stage795 actual retained r512 WAL replay (record-only proposal)

This is the next separate non-native test of Stage794 actual Java25 candidate
artifact18474394326 SHA5b12072c488a7188de2f5e4c8468d2e596308d30df5c1fcbd6f4a72b3c8ab18d,
candidate JAR af2809137300b6816103136608f7ac96821d09d92da522465c4c6cbffc50348e.
Stage794 synthetic OFF/ON proof is positive; actual long-WAL memory estimate remains
unproven. Old r512 workflow53301204717 remains strict red; no server or player in
this test. Actual LevelDB is not archived and must not be reconstructed or transplanted.

Exact archive18473607060 outer SHA28769c1a30a08f4e00b2464571ff82961b16f487c25c484f55e5bfcd5953a3e7;
member saved-evidence/off/stage743-stopped-wal.gz SHA f296e19b6ec931b871db1793ec42343657d98776ad037b050df848a038184c47,
decompressed original WAL186107690 B SHA b04bc1c0bb92d9f1f8c250b13c543560cafcde27c7fda1b6b34baf76666a1968,
receipt member saved-evidence/off/stopped-native.generation-policy SHAfe12bb22923b896d2d2bc6bb66d42d81068fef17570cbc16e0be9112ef9369bf.
Actual immutable world key world|999|dimension=0 SHA3dc527de56b0b5c2f3e7925c5edd5de85fdf79ff931a36ce64f256ed2be90c84.
Independent local in-memory parser actually rechecked all450021 CRC32C frames
(using Abseil CRC32C on immutable archive), exact sequence/type counts and 1405 ACK
map SHA1cd406f20e3635ee39fc06bcedb1d108a55df89ff1a60f9b8eff1a023bb18567.
Logical v4 payloads minus version byte total180257417 B SHA785ccb1aab60e6fdfc1cafbf2b154626dcc9bdbbb1c6728852da0a7a83050b9b.
Largest actual frame payload243902 B, spool max243901. Diagnostic metadata coordinate
(1000000,1000000) absent from original started anchors. No guessed count or modified
counter; CRC proof and exact data pins precede any Java replay. Local parser synthetic
v1/v2 SHA/decompression/length parity and corruption refusal passed, Java21 syntax
parser and Python AST/YAML/Bash/heredoc passed (Java25 actual CI pending).

Two independent exact WAL+receipt copies only, separate actual Java processes
OFF and ON both Java25 512–2560MiB heap, actual cgroup CPU3/memory6GiB/swap0.
No native server, Terra generator, terrain/mobs, player, old user data, LevelDB,
host, or auth. Original archive and independent source remain immutable. Each
recover verifies seq450021 and all1405 stored ACK digest index rows via public
appliedDigestFor, exact receipt and original WAL bytes, absent diagnostic start.
After ordinary GC, actual JournalHeapBudget weighted pressure reservation leaves
target1047776137 B from observed failed run; each arm must actually measure within
±16MiB after acquisition, below original1111490560 B and above candidate82718528 B.
If initial availability cannot support this experiment, fail red; no floor change,
clock spoof, pressure lowering or fake evidence. Log initial available, actual
pressure reservation and remaining availability, exact actual heap/cgroup/GC samples.
Then use ordinary appendAnchorStarted for the independently absent diagnostic
coordinate: this inserts at most one test metadata start, never fake terrain,
placement, target ACK or native completion. The original450000 event interval
naturally triggers automatic compaction at seq450021. OFF must reproduce original
1060MiB admission IOException without changing WAL/receipt/marker or permanent latch;
ON must observe canonical admission events450021, max243901 B, heap82718528 B and
original canonical writer watermark450021, rotate checkpoint and append precisely
one diagnostic tail seq450022. All1405 ACK digests remain exact. Pressure and
maintenance reservations release; no repeat of the original failing request.

Third separate JVM/cgroup reopens the exact stopped ON copied authority;
verify all ACKs and diagnostic sequence/anchor, then public original
writeCheckpoint to separate diagnostic v1 export, independently serializing
rebuilt spool. Hash original ON v2 checkpoint, tail WAL and receipt before/after
cold process/export, exact unchanged. This **is record-only cold restart**,
not same-world native/LevelDB recovery and not gameplay. Independent Python
checks original physical CRC32C/sequence + exact v2 checkpoint header
and SHA256 compressed bytes, streamed strict logical prefix and complete
original180257417 event bytes; tail exactly one CRC-valid type3 seq450022
metadata start with exact world/coordinate and no other event; cold v1 logical
SHA exactly same original event stream + this one diagnostic event. No event
identity/row loss or fake ACK counted as progress. Output actual logs and
hashes plus stopped record authority (compressed copies) even if red; no derived
index or game files included. 90min hard bound for each of three record-only JVM
runs, total job cap290min; never extend to pass. Actual sample heap peak is sampled,
not a universal object bound; actual cgroup memory.peak recorded and no OOM.
No selection/production/host claim until actual test + later unchanged native
radius512 test and full strict client gates. Root integrates this isolated source
only after reviewing exact evidence and code.
