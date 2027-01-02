# Stage745b actual paired result — not selected

Run 53237289208, exact head d61615899da062e8392a1341bcb91cc3d9f0ca00, both native fixed12 jobs successful. Prior Stage745 red run 53237007128 remains preserved; Stage745b changed only the standalone fixture canonical root registration. Downloaded exact artifacts 18440338972 (999) and 18439624857 (20261228); direct ZIP SHA and full CRC verified, both exact candidate jar and helper/class SHA pinned. Independent replay script accepts freshly authorized artifact URLs as arguments (999, 20261228), works in memory and never changes server files.

All eight stopped WAL files re-read from bytes: 40,217 frames and 16,303,030 bytes per seed999 arm/phase; 42,187 frames and 18,047,037 bytes per seed20261228 arm/phase. Each frame CRC32C, version4, uninterrupted sequence, exact world identity and ACK grammar verified. All 13 ACK entries (including all 12 target ACKs) match across OFF/ON/fresh/cold for each seed. Fresh and cold WAL bytes are identical within each arm; cross-arm WAL file SHA differs so no whole-file cross-arm equality claimed. All 12 actual native raw, biome, extra, block entity, ACK, record counts and section counts match; all 12 native prephysics raw proofs match across fresh arms. Cold had no fixed-target re-prepare or re-persist. Exact decoded ASCII vs legacy owner witness in every native phase; read/CRC/corruption contracts match frozen/OFF/ON/ON-quiet. No production acceptance.

Quiet owner read workload (36 samples each arm/phase, zero pending/suspended/in-flight): reductions in total (positive = beneficial):
| Seed | Phase | CPU | wall | allocation |
|---|---|---:|---:|---:|
|999|fresh|3.898%|3.862%|10.102%|
|999|cold|-10.402%|-9.932%|7.444%|
|20261228|fresh|0.211%|0.961%|7.488%|
|20261228|cold|-2.072%|-6.336%|7.349%|

Cold median CPU on seed999 worsened 11.657%. Generation-inclusive fresh wall increased 60.048→63.148s and 43.345→46.697s; process CPU 110.02→118.74s and 95.88→115.42s. Driver cold 39.635→39.134s and 33.031→33.481s; memory peaks slightly higher in ON (about 25MB per seed), no OOM. The allocation reduction is specific to measured owner read rounds, not overall process allocation/RSS. Results mixed despite exact semantics; do not select, no motion comparator now. No player movement, no Nexuz, no release claim.
