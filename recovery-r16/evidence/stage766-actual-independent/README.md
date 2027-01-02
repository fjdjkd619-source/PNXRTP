# Stage766 actual capped cold-persisted candidate independent archive replay

This is **offline-only** native fixture evidence, not release acceptance, actual Nexuz, mobile, player-visible generation or gameplay latency. One same-runner seed999 OFF then ON, frozen Stage762b plugin SHA 2a909b52574b8e081b274a26e3bd602a2f74ea71d455c4d1a7cbd65280851941 both arms, Stage738 base ON both arms. No Stage748 DB copied. Actual workflow run 53267358150/job164959798032 SUCCESS at commit 2d5a2c4646b352322e0d39e26d1719e90c874324. Artifacts Stage766 18452704845 (25,484,074 bytes, SHA a0aaf044625e923fad4ae8c040294f8ddda11fbca139a2813c7889c86e8d3097; 35 unique ZIP entries CRC OK) and Stage748 18443520559 (31,404,732 bytes, SHA a437dabd50b9ee823930a9d3fa8265cde7dd1a1161a9acae38289123ec938775; 18 unique entries CRC OK). Both independently downloaded and checked locally in memory. Executed exact pinned audit `recovery-r16/candidates/stage766-cold-persisted-batch-native/audit.py` from parent 093c7e0c600954b577e0d2ac05a4bcdd2327ce0a (only substituting in-memory input for filesystem reads), against both archives, using the installed independent libabsl CRC32C known vector 123456789 => e3069283. Output in proof.json. No branch or host changes.

| Arm | Phase | Verified cursor s | Native entries | Raw log projection rows | ACK | WAL frames | peak bytes |
|---|---|---:|---:|---:|---:|---:|---:|
| off | fresh | 273.606 | 112 | 113 | 113 | 75668 | 2437070848 |
| off | mixed | 126.659 | 36 | 36 | 149 | 85143 | 2014183424 |
| off | mixed-resume | 35.525 | 0 | 0 | 149 | 85143 | 2226737152 |
| off | resume | 29.521 | 0 | 0 | 113 | 75668 | 2106798080 |
| on | fresh | 286.658 | 112 | 113 | 113 | 75668 | 2559389696 |
| on | mixed | 120.657 | 36 | 36 | 149 | 85143 | 2295590912 |
| on | mixed-resume | 29.521 | 0 | 0 | 149 | 85143 | 2360786944 |
| on | resume | 25.768 | 0 | 0 | 113 | 75668 | 2212843520 |

Independent actual framed physical WAL CRC/sequence/version/ACK replay: **643,244 frames, 265,635,560 bytes**, plus **398,518** prior Stage748 fresh WAL frames. Own/prior projections compared independently via literal native prephysics logs (not physical LevelDB reread). 113 fresh common raw+ACK (95,643 cells), 36 new mixed common (33,239 cells), prior exact expanded149 common raw+ACK; all old113 retained. In each same-world cold, zero new wrapper, native entry, error, raw, or ACK additions; stopped WAL and generation policy bytes exactly equal to preceding fresh/mixed. Exact prior policy equality. Eight phases actual attached Java cgroup CPU300000/100000, memory6442450944, swap0, CPUs[0,1,2], no OOM or kill. Native log start/end bounded cursor time corroborated within 2s; no join candidates in eight logs.

Native stage762 literal marker audit: OFF no read/result any phase. ON fresh no marker; ON radius96 cold four accepted reads (24+24+24+17 =89 coordinates), radius112 cold six accepted (24*5+5=125 coordinates), mixed two accepted full persisted24 then one rejected24 and ordinary reprobe, no abandoned reads. Per-phase direct paths and cgroup constraints checked. Both cold thresholds >=1.05 ratio and >=1s reduction pass:
- radius96 cold 29.521 ->25.768s, 3.753s saved, 12.71% less time, 1.14565 ratio.
- radius112 cold 35.525 ->29.521s, 6.004s saved, 16.90% less time, 1.20338 ratio.
- fresh 273.606 ->286.658s (slower, no actual mechanism); mixed126.659 ->120.657s (no fresh-speed conclusion).

No production selection, multi-seed generalization, or gameplay claim from this one seed. Supports consideration of explicit cold-only opt-in in offline test harness; retain existing Stage738 selected manual option independently. Repetition and actual host acceptance remain separate. No Nexuz access.
