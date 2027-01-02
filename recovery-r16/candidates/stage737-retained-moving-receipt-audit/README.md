# Stage737 retained native moving receipt — independent archive replay; original strict red (both seeds)

Run 53224119055, jobs 164821524138 (999) and 164821524472 (20261228). Both original jobs FAILED due unchanged Stage735 strict motion. The Stage737 diagnostic itself was positive in seed20261228 all four arms, seed999 fresh OFF/ON positive but both cold diagnostic red. Do not select, promote, or waive. Original CI artifacts remain intact. No native rerun, game server, hosting or user-world access.

| seed | exact archive | original strict | matched B→T→C members fresh OFF/ON | cold OFF/ON |
|---|---|---|---|---|
|999|18436670281, 31,031,123 bytes, SHA c821a2ae8602d14c512bcafc26fbdb7aa4b813e6758d2f3712fb865bcd9e1aa8|red|48/48, 52/52|57/58, 24/32|
|20261228|18435783968, 23,343,655 bytes, SHA 9c48a29edff96933ab885e28ae6c0f314278b4e47f9df2820eb56745093b3306|red|35/35, 37/37|36/36, 45/45|

Independently downloaded both exact ZIPs and verified SHA256, sizes, all 57 entries each, uniqueness and ZIP CRC. `audit.py` reads actual retained stdout using a distinct row parser, compares *all* original per-frame/member/client rows, independently reconstructs B→T exact digest/size/bucket/time relationship and exact per-name payload fingerprint uniqueness, reconstructs actual first-coordinate receipt gaps and every retained near-bitmask classification, and checks original matched lists exactly. It independently decompresses the physical stopped WALs, checks gzip/raw length/SHA, replays all 1,286,145 real frames /543,225,561 raw bytes using alternate hardware CRC32C (`crc_hw.c`, standard vector e3069283; not the original Python CRC table), verifies version/order/length, reconstructs exact whole ACK maps, verifies all eight driver/retained parser maps, fresh common raw/ACK158 (999) and96 (20261228) exact, all four prior fresh ACK maps preserved on cold resume (201,210,144,117 keys). All eight native arms CLIENT_MOTION_COMPLETE, actual server exit0 and durableError=false. This is actual native durability evidence, not release acceptance; no independent raw LevelDB cell replay claimed (raw proof is original native raw map).

Combined 286/286 sampled compressed frames exactly locally submitted; 334/343 sampled member keys uniquely matched to actual client-decoded payload. Total observed client decode rows1590. All sampled native queuedBefore bytes0; maximum observed same-native-JVM B→T11.758745ms (includes observer work). Native transport local successful submission isn't client decode; client decode isn't renderer/visibility; this bounded loopback sample isn't the distribution of internet latency or all sends. The original Stage735 motion/near/TPS/health gates were not met in any of eight arms; both seed999 cold co-travel gates also red.

## Exact diagnostic red source (seed999 cold)

Three sampled members lacked unique fingerprint C. All three are before the actual client diagnostic arm in the cold settle prelude: OFF-cold R16FixtureB(13,-5), ON-cold R16FixtureA(14,-6),(13,-6). For each, the retained unique coordinate receipt was already observed before CLIENT_ARM; sampled local T wall timestamps were respectively36/326/192ms before client arm. Actual client fingerprint instrumentation was not armed yet. Coordinate/byte size and coarse time corroborate that first receipt was observed, but cannot recreate the missing exact payload hash or prove which send instance was received. Preserve original red; do not call this packet loss.

Six actual repeated exact per-client fingerprints (ON-cold), one sampled member and two C occurrences for each. The timing-compatible C is within1–4ms coarse wall of sampled T; the other is tens of seconds earlier/later. Cross-JVM wall anchors and bounded samples cannot prove unique send-instance identity, so ambiguity stays original red. Do not count those as positive. Future instrumentation-only experiment may arm client immediately following true PLAYER_SPAWN before marker wait/cold settle while retaining original movement/ground/death gates and strict hash ambiguity; it cannot change the prior result.

## Near-gap attribution

During actual >=3s unique first-coordinate receipt gaps, independently replayed 4,661 cell observations ready+server marked used+prior unique native client decode and721 native-not-ready (712 seed20261228,9 seed999). No snapshot classification ready-but-not-used or marked-used-without-prior-decode appeared **within these sampled near 3×3 gap rows**. Largest existing scheduler request age observed7808ms (seed20261228 OFF-cold). Request age from retained already-existing non-atomic scheduler snapshot is not exact generation/admission duration. Prior unique decode is not actual current rendering or chunk retention; a gap in new unique receipts can occur while a player remains within already-decoded near terrain. No sweeping network/renderer conclusion or causal bottleneck claim. Per-arm, per-phase gap counts, maximum gaps, categories, observed age, exact match-list canonical SHA and all diagnostic cold ambiguities/unmatched time/first-coordinate evidence in independent JSON. Original proofs are referenced by exact SHA.

Reproduce in x86-64 SSE4.2 cloud environment, without starting any game:
```sh
gcc -O3 -shared -fPIC -msse4.2 -o crc_hw.so crc_hw.c
python3 audit.py seed999.zip seed20261228.zip crc_hw.so independent.json
```
Original audit output SHA c3d16bc3a872ad9393b2921bbc5b07770316ced31229e485cb985f9c0f5733ba; audit.py SHA d3fdc927ce51cccfb185aa29fdf2e2a49f2b52aad5b6430b74470d2871db5053; crc_hw.c SHA 4643a33a2892f68c4cc3f22f8ffec1bd475272a951b6cb6d1881ebbf2dca943e. Only generated loopback fixture coordinates, no user world, identifiers, payload bytes, or real network access.
