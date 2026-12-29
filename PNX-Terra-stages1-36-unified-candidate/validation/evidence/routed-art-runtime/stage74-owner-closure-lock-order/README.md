# Stage74: bounded direct owner fixed point and native DB lifecycle deadlock

Stage73 exact fresh isolated bound-native full-reach diagnostic (Core ee1af3f3…,
adapter7158bef3…, active Study11 exact74ba49f7…), 3 visible CPUs, heap-only
test admission and real scratch FileStore. All five durable targets in 260s from
persistence phase, actual child0/runner0, full reach 1365 start+completion,
325410 placements, 328145 frames and 5 ACK. Strict stopped physical 6567/6567,
zero differences, peak RSS1882108 KiB. **No post-receipt settle period (0s)** and
no prephysics marker option in this run; not proof of recovered or fully settled
gravity. Exact source WAL SHA256 964dca7a872a28e1d81f556544eaea0010f3ed30bbaa51689246d2f4c8650768.
Previous Stage72 concurrent-load strict420 FAIL0/5, 1248 anchors, preserved
separately. No host or production grouped policy claim.

New pure direct owner closure planner: exact supplied projection hashes, sorted
active roots, negative coordinates, checked integer overflow, fixed-point
expansion of every newly discovered owner, 8 owners/4096 roots, explicit UNKNOWN
if projection not provided, limit refusal rather than partial dispatch. 22
focused checks PASS. On actual stopped Stage73 WAL, each six candidate owner
has 1089/1089 completed anchor closure, all five actual ACK digests re-derived
and equal. Diagonal (1,1) has 571 relevant placement records and 44 active
roots (no native ACK); it therefore cannot be treated as a passive empty owner.
The central request expands transitively to four owners, 91 direct roots
including diagonal. All five starting targets expand to six owners, same
91 roots; no additional missing projection in this full WAL. Direct closure
is not native retention, publication or evidence of settled cascading effects.
No production caller; stage source and shipped contract installation included.

Independent historical Core lock inversion: provider acquisition takes CACHE
then storage (incrementRefCount), old LevelDBStorage.close() takes storage then
CACHE. Actual marked headless PNX with real separate LevelDB, controlled two
threads, ThreadMXBean confirms both exact threads monitor-deadlocked on old
ee1af3f3…; child137 controlled after marker. New Core18c5509130db8d2bfd64ddb6de870fbd916a3a717e691133e4c88e1c614cbfa2
uses CACHE→storage in close and removes only its own cached entry, actual native
workers both complete, retained ref valid, final close releases cache, native
reopen and final close pass, child0. Patch74 applies to exact prior standalone
baseline with exact canonical cmp. Initial standalone constructor attempt
refused missing Server singleton; initial plugin access attempt refused
package-private crossing classloader; both tests corrected without modifying
production API. Reproduce with run-native-storage-lock-order.py exact inputs.

Exact Stage73 cold copy completed in 60s, actual child0, independently strict
before and after both 0, same WAL/receipt, five raw terrain hashes, no repeat
generation. The explicit stopped-source mode rechecked all five independently
before native boot and preserved the original prephysics-witness route for other
runs. This proves normal cold durability, not settled native initial physics:
source stopped with post-receipt settle=0 and no native movement witness.
