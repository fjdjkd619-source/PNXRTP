# Stage794 actual build-only corrected canonical heap candidate

First actual run53320357785 job165127459749 at c84d11d... RED. Artifact18475246520
548B SHA5c8a2ff217a28813b9528bd434911e6ff26edf692b4191dab9529405f40cc689:
independent ZIP CRC and sole exact-inverse.log validated. Java25 exact transform
and helper compilation passed; only Python JAR overlay second serialization
failed BadZipFile due mutable donor ZipInfo offsets. No link/contracts or JAR.
Narrow overlay.py copy.copy(ZipInfo) correction only7f1340eb... preserved candidate.

Corrected actual run53320522377 job165127988411 SUCCESS all steps, artifact18474394326
11,616,640B SHA5b12072c488a7188de2f5e4c8468d2e596308d30df5c1fcbd6f4a72b3c8ab18d.
Actual candidate JAR12,588,850B SHAaf2809137300b6816103136608f7ac96821d09d92da522465c4c6cbffc50348e.
Independent direct download of old Stage703 outer and corrected actual archive,
all ZIP CRC/unique safe members, 6334 original unchanged JAR members and exact
old mode bits, only three candidate class changes + two helper classes. Raw old
method full attributes independently compared: PlacementJournal128/129 original
methods exact (compact only), Spool27/29 exact (append/read only, one field/getter),
Gate10/10 old methods raw exact (one cloned dedicated new entry). Actual exact inverse
three classes matches first red artifact, link verified four. Full hashes in proof.json.

Actual Java25 OFF/ON contracts passed: real journal synthetic 8 events max240369 B;
ON canonical reservation82492480 B, OFF original1060MiB denied under controlled
pressure leaving256MiB target (actual available bound asserted >new+32MiB and
<old; numeric actual pressure value not logged). ON used same original canonical
ordered writer at watermark8, exact compressed checkpoint SHA
832db5fbf9220f20fdef84a9356354a9d2a6ee895bf7bab8147fc84187030198 both modes.
Exact same-policy synthetic cold recovery, ACK/digest/sequence/snapshot,
step9 tail replay, all reservation cleanup. Actual dedicated new nonblocking
gate no heap/disk reservation under pressure; old tryAcquire still denied,
nested busy unchanged. Pre-I/O severe24MiB target refusal non-latching;
legacy repeated-ACK fallback still admitted1111490560 B when pressure gone;
true scratch CRC failure after successful canonical admission (4 events, max332,
67130112 B) latched without publishing authority. Original malformed-count and
large mixed-intent/UTF8 tests pass. Logs include only assertion-level pressure
witness, not measured large-WAL or cgroup/GC peak. No native runtime, actual
long-WAL replay, live game, Nexuz, mobile, deployment or release.

Next only separate actual archived450021-frame WAL + exact receipt record-only
replay with real observed canonical branch, current max243901, actual resource
pressure and process/cgroup/GC telemetry, all logical sequence/ACK/record parity
before and after/checkpoint/policy and same-copy cold. Actual LevelDB is missing;
do not claim a playable restored world. Then separate native radius512 repeat
with original strict gate. Reproduce audit.py with exact Stage703 outer,
first red Stage794 outer, corrected Stage794 outer; no writes.
