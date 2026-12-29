# Stage72: private native group checkpoint, actual crash boundary

Base clean CI 52477270159 artifact 18125639172, Core SHA256
235aba80e99b6ba82cf951a0fccacb3d4e82b402b09be442dd8b5de1ba79ad93.
Exact strict overlay SHA256 15a0cbc9a96d65a95ca6f907a3db85e2f5c63cfc246392cda0a24ce8a004532b
built by validation/build-private-group-core.py.
Six exact native participants (-1,0),(0,-1),(0,0),(0,1),(1,0),(1,1):
six native chest inventories, six native armor stand digests and six terrain markers.
Separate disposable normal world, previously completed native chunks retained and made
private again by the fixture only; no Terra caller and no player.

RED: initial lenient prototype committed changed marker terrain but retained stale
center chest/stand data; raw labels from actual stopped LevelDB in red-raw-labels.txt.
Server autosave can capture old serializationSnapshot, even if provider later skips
private writes. Strict current checkpoint ignores stale snapshots, serializes live
tile and actor NBT, refuses foreign/closed actor participants and does not silently omit
a failed tile. Ordinary private bulk/single saves cannot publish pending chunks.
Group is bounded 2..8 and rejects uncertified global actor deletions.
Dirty flags and dictionary restored on write failure; actor deletion staged until
native write succeeds, not consumed on failed write.

GREEN: actual six processes in strict-actual.txt. Three actual SIGKILL boundaries
precommit (old six complete despite ordinary saves), postcommit (new six complete
despite injected center stale actor and tile snapshots), negative (duplicate, public
participant, global deletion refusal; old six complete). Independent offline copied DB
verification and separate cold JVM old/new preservation both pass. No partial group in
these boundaries. This does not inject a kill *during* a native DB write or verify
arbitrary crash/recovery of executing physics, scheduled ticks or cross-owner actor
removal; not a production group integration. No Nexuz/cgroup/client.

Reproduction: validation/build-private-group-core.py and
validation/run-private-group-checkpoint.py --help; use exact clean base and JDK25.
Patch 72 installed after Stage71 on standalone staging; canonical local byte parity;
full clean CI needs verification.
