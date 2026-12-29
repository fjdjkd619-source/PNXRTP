# Stage123 — Actual full-reach native held checkpoint, frozen exterior Beehive

The explicitly marked immutable detached Terra diagnostic uses exact Study11 pack
74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8,
seed 20261228, reach 256, not ordinary production policy. Core
e031c1f5c6a50846434bbd2c1a83fcae6b910ba4df12a9e7f2271382185aed04,
adapter e2ee17a0c9c816b93feea329c5e3a9a0d06760a309ce3a32a0cf0d1a201d6f34.
Actual PENDING hold at 294.36s (controlled child -9): 4 effect owners and
8 exterior chunks, all 2,359,296 raw/live states. Sole exterior native Beehive
frozen at (9,70,-13), exact normalized NBT SHA
7ed5b5219c07577e91075eb5d60bcdb1b60995c99b047029578b996a7155251e.
Hold identity 24b119773c96591d92bbc33be858f0c9ccb3e107ab0244cebdc744042bdfc7d6;
WAL SHA 6db94e46e49fc35d3353ddfdcf761c0b7944b6aaee6985825a4d43abbf46227d,
147400722 bytes, 352570 CRC frames, 349690 placements, 1440 completed anchors,
0 ACK/torn. 38 actor-domain contract checks pass on a disk with actual capacity.
Independent raw verifier refuses actual mutated Beehive ShouldSpawnBees 0->1
while receipt remains intact. No native effects, release, or publication.

Ordinary cold server startup **FAILS**: at 14.01s Level.initLevel eagerly
loads held spawn and forceLoadChunk refuses; network never becomes available.
Child exit 0 does not imply successful startup. On fresh disposable copied
held world, detached native Level cold witness **PASS** 60.15s, controlled -9:
all 12 private chunks, actual native tile frozen and read-only; 2,359,296
exact live/raw states, all 600 independently enumerated raw key hashes match
warm disk (588 known physical plus 12 hold metadata, 191 present). WAL before
and after exactly identical; no effects or ACK. Detached witness is not a
normal startup or client test.

The strict initial offline material footprint has 264 direct subjects, 528
two-layer coordinates, all 250 conditional reads inside effect roles.
154 base/inert; 70 water schedules, 21 lava initially schedule-only, 16 magma
initially without bubble source, 3 gravity columns with water below. Actual
callbacks and evolving cascade have not run. Do not treat initial read scope
as a complete effect proof. Next: marked mixed native capture and explicit
held-spawn recovery before production publication. Ordinary 420s baseline
still red (Stage121a); Nexuz and real client untested.

Private exact held archive (engine + WAL + copied DB + policy):
116686553 bytes SHA256 5ea21414bbe58bca722920ce7bdfa4e1c2045da6e5c07a744083202f75ea5c10.
