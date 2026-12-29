# Stage99 — recover durable SETTLED+hold without native effect replay

Previously Stage98 intentionally quarantined all four held native owners after
a failure preceding WAL ACK or a failure in derived history after force. This
stage adds a distinct cold, exact, narrowly player-free recovery path. It
requires the independent original v3 PENDING receipt, exact independently
expected final two-layer terrain digests, frozen ticks, actual current WAL
roots/digests and checked identical durable SETTLED receipt/hold. It pins the
entire group before the native snapshot. It refuses PENDING, divergent
receipt/terrain, altered WAL and unsupported actors/queues. Native runtime
activation is private and no owned-effect batch is created. Complete or verify
the actual WAL ACKs while the hold still exists, then sync release atomically;
raw native final+no hold and actual ACKs are independently read back before
ordinary lifecycle (four exact initial load callbacks once). No automatic
blind replay, public COMPLETE, or individual fallback on failure.

Stage98 clean CI52553460104 SUCCESS, source a2a534d5cb6dee136d5b86126b59604122f72d1e,
artifact18157568752 114189124 B SHA256
616cddff7bd795cd49f22640f5df0adb6e88e51f7709673f39b8a5ca2d01e258,
ZIP CRC and all1630 SHA paths verified; clean Core
05d08b76d9d3f1d74eb5ad5bef6cf5e8702805915554f4346fff51738d928626 and adapter
babe2b7fd397bc2201157d7c21e208edf815ec233b5f9feab33f7f436dbd7c53.
Native Stage99 diagnostics Core c786888b170c2228291f3dc709d7093156cfa3cd39b5f443eb16367a7b104c48
exact one changed member on prior Stage98 native scoped Core; adapter
727b56a135758a2ab6311b923f945995d48ca833c18efd2c80ca628240b03d96
four changed members, exact unrelated ZIP members preserved. These are isolated
diagnostic overlays, not final complete builds.

Actual preserved Stage98 native normal terrain dry-pool fixtures:
four owners, previously completed 8 real falling gravel landings, exact 24+48+48
normal effects, full786432 native cells and 26 frozen ticks. Full independent
effects digest35de6952a0cf805c04688f3d946f0307db270603d35388508f21d5488815b45f,
eight exact raw tick keys unchanged. Eight actual native JVMs on new copies:

| Case | seconds | result |
|---|---:|---|
| held SETTLED zero ACK | 20.62 | recovered exact final group, ACK4 before every normal callback, effects replay0 |
| independent cold restart | 16.84 | full raw/live final exact, ACK4 before every callback |
| held SETTLED one complete ACK + torn header | 15.85 | actual journal prefix/tail recovery; append exactly missing ACKs; same byte-exact WAL |
| independent cold restart | 21.08 | same full final and callbacks |
| held SETTLED all four ACK | 14.95 | no new frames; native release only, same exact WAL |
| independent cold restart | 18.63 | same full native final and callbacks |
| actual PENDING native copy | 14.16 | SETTLED recovery refused, original hold4/ACK0 |
| changed current WAL projection in disposable held copy | 15.41 | binding refused, hold4/ACK0, no publication |

Before each positive recovery, wrong independent final digest refused with no
ACK or public change. Independent before/after original fixture tree identical
(all original worlds and WAL files). All positive final WAL/readback exactly
1764 B SHA efe043bb05d15889e40ceff34e8d834191f7460526b8927437f20b03df52c1f4.
Partial prefix fixture legitimately torn only on its separate copy and recovered
from the actual frame boundary. No effects replay path by design (core refuses
any preexisting owned-effect batch/actor/normal queue). Existing v2 real native
nine JVM regression all passed incl raw ticks, wrong queue capture, precommit and
postsync crash; timing in v2-regression.txt, source unchanged.

Private Stage98–99 fixtures archive PNXRTP-Stage98-99-PRIVATE-NATIVE-FIXTURES.zip,
615253 B SHA621176811843e3998a3ec9e25a812de4f9e50b14bac3a07482cb3dd23c690bb2,
212 SHA paths and CRC verified; Library libfile_fde3_f-0709eb58c828819194cedf50ea3d97b5_ec12372c978881918cff54d7d509809c.
Derived indexes omitted; all authoritative test worlds and WAL preserved.
Use a fresh marked disposable path and exact independent receipts. Never touch
a live server or overwrite user worlds. Reproduce with
run-native-wal-held-settled-recovery.py CORE ADAPTER EXACT_STUDY11_PACK JDK
PRESERVED_STAGE98_FIXTURE_ROOT FRESH_DISPOSABLE_DIR.

**Open:** general production post-storage hook still uses individual persistence.
Next exact prepared source group storage-COMPLETE readiness (without self public
future wait), irreversible claim lifecycle and durable warm PENDING capture;
then actual scoped warm group effects and acknowledgement before Core public
futures. General runtime independent final evidence, old/full actor and fluid
handling, overlapping closures, bounded scheduling, graceful shutdown, user
clients and real host acceptance remain open. No automatic production recovery
or percentage inflation.
