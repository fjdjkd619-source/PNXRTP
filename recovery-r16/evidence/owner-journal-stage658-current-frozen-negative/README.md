# Owner journal exact frozen-path re-audit — negative, no new candidate

Read-only audit on pinned parent `dfbf0c4e0fe28bcab952f49329ee6ecfc559cc63`. No code/behavior change, no native run, no release, no Nexuz, no selected optimization. The historical persistence timing is a real clue but not current exact subphase proof. Do not retry an already mixed optimization to find a favorable outcome.

## Exact frozen class path

Independently downloaded authorized actual Stage703 artifact18424709368 (run53198730789) to memory. Outer ZIP122477164 bytes SHA256 `5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722`, inner122465325 SHA `2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8`. CRC verified both ZIPs and actual adapter JAR, adapter SHA `6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0`, all6337 unique members. Independently decoded actual major65 classfiles, constant-pool symbolic references and actual Code bytes (using existing stage773b-independent-raw-bytecode-proof/rawcomp.py parser with only local supported version check expanded from major69 to major65/69). No source reconstruction substituted.

The actual Stage779b exact preparation workflow `.github/workflows/p121-stage779b-exact-owner-activation.yml` reconstructs selected Stage712 verify-only adapter from this kit. Its pinned `recovery-r16/candidates/stage712-sparse-verify-mirror/overlay.py` Git blob3b0d013dcec4a11bf706c2dff1ced8a2acea91d0 proves every original payload unchanged except bounds/P121SparseReach.class, and exactly adds bounds/SparseVerifyMirror712.class and Entry.class. Actual historical overlay class pins 181e10b7…, bb3a80ab…, 59fc8ced…; none are journal classes. Stage779b original RED step10 proof already passed Stage712 overlay and donor inventory6339 SHA16448256b60e0a000f1941f3e3dd7671740b0694c2eff1a9e600da888fe0220e. Thus journal class payloads below survive selected sparse mirror unchanged. No claim of reencoded container metadata identity.

All methods below in org/powernukkitx/terra/crosschunk/journal/.

| Class | Actual SHA256 |
| --- | --- |
| PlacementJournal | 7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731 |
| PlacementDigest | 4f21ad2d8f08af80f02275ef7eab3bb8fc59e51754918a687fb1d54ff6c6fe73 |
| JournalTargetIndex | 9dbd4355aec45b45cf213ddea7caa366a85528a754a2dfb9866516be88048b3e |
| JournalShardedIndex | 680f03e2e32e1b4eb371ac4c2018031258427eb07038df99f611d27fe0f11357 |
| PlacementKey | 1c0b386708257d26ae0da9d5d1548de3f02189545848303ec6ba30cd2a4f81f7 |
| PlacementRecord | 351b47d3d83159c6f43de439102e42c3f781333e4cb8c9363da57c7fa25f492f |
| BlockWrite | 4a84eb0044c5b6b40dd1aaafe8efb19c91fa690d6925f84b6a72f34205a3c65c |

| Actual method (unique named or exact streaming lambda) | Code length | Code SHA256 | Actual instruction anchors (PC) |
| --- | ---: | --- | --- |
| PlacementJournal.placementDigestForUnsafe |20|f556647bc948b20a5f7a051283629155071811f9d2a655d8d1faf6d809c9d98b|6 count; 16 computeStreaming (decoded, not raw)|
| PlacementJournal.lambda$placementDigestForUnsafe$1 |32|a58bdb5ee36b09e22e8c8594f1d6e29866f78cb10ba2563dd71efa87576c92ca|2 loadPlacementForDigest; null refusal; 26 consumer.accept|
| PlacementJournal.loadPlacementForDigest |109|aa1dd95629a2ac62f87d9c39eb462eff01f4cf6ff5b99bb8b5016eedc34fc269|2 readPlacementBytes; 26 heap reserve; 32 decode; 60 stableId identity; 93/103 lease close|
| PlacementJournal.readPlacementBytes |55|5908e26d2c40b83b2be3ee1c2e3047e468b8ef2908c532dd9df6b798d16ef6bf|15 actual legacy shard get; 26 recovery batch get alternative; 51 readIndexedCurrentPlacement|
| PlacementJournal.appendChunkApplied |401|a13a1d7dde1496ce4d0ffc9af4bdb5de519904467b0909a7c030a79d97e67979|51 lock;65 complete digest;110 readApplied;262 index preflight;285 appendFrame;291 history;317 exact applied state;383/395 unlock|
| JournalTargetIndex.count |9|6c7ef2c6fdc8468699ae79257f0317e1c7580ef4843db915a0ac7dfb5aff355b|2 directory;5 total|
| JournalTargetIndex.forEach |118|13732c490a37f390417ed558c7b726ae25be62184c04898f2c484d2fb320fdad|2 directory;24 readPage;50 reserve;79 hex ID;82 consumer;95/105 close|
| JournalTargetIndex.directory |102|2cecf087a0d5dc617eb531f158033338d73982c1b945fa487dfa6b5e29ec9e5c|10 actual store.get;34 length refusal;60 magic refusal;96 total|
| JournalShardedIndex.get |103|d0f93314ffa1289c1dcb5752f8b05fe5c4ee39859af4d66e7bccedb880bbb344|17 path gate;26 lock;35 readShard;39 TreeMap.get;58 value clone;70/87 unlock;75/97 release gate|
| JournalShardedIndex.readShard |657|23975986c6f4a7634997bed826a1f2ca00650f98adf1d397a14334b0c78b2e02|382/389 full key/value read;400/411 CRC;428 strict decodeKey;442 order;474 put;519 final CRC;547 trailing EOF;636 size reread|
| JournalShardedIndex.decodeKey |42|50c000e9ed439040012b125da7e0fb5c248c26fcec9c31566bdd2ede7537fe4f|UTF8.newDecoder REPORT/REPORT, decode, toString and typed refusal|
| PlacementDigest.computeStreaming |197|eb47072193ae7f1350d2d2d531e0154a2fcb7b921e3f7025c2519a8f6ba688fe|SHA256 version3 target/count;133 stream callback;146 count mismatch refusal|
| PlacementDigest.lambda$computeStreaming$0 |93|4c3dd4352200c4a6af4a05772ab8d81773d7238b562a2fa5ebd8a36b9ed68657|14 stableId;30 strict unique order;50 affectsTarget;77 writer|
| PlacementDigest.writeRecord |788|460f0669086ee1acf502e9fcd19f23731d50830cd53e303087108e7476703a07|5 stableId again;48/104 block target select;155 canonical payload clone; typed BE/physics/entity filtering/sorting/payloads|

Coordinator class exact current hash 0b0ad678cc4b43d02084a281c6d58326e8c967e62168a28d1705b92bf01401c6; actual Stage779 source/proof already pins its persist Code278 and native save→confirm/physics→fresh ACK boundaries. No new instrumentation or alteration here.

## Historical attribution and prior outcomes

Actual Stage658 artifact-derived retained `recovery-r16/evidence/stage655-656-657-658-native-results.json`, run53151706251. Walking per-arm complete owner calls strictly within shared intervals, exact heartbeat thread. Times below inclusive per-root/subphase CPU or measured lock-wait wall, not whole server CPU or proof of current native timing.

| Seed / arm | Calls | preflight CPU ms | ACK CPU ms | native save CPU ms | ACK digest CPU median ms | pre/ACK lock-wait wall totals ms |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
|20261228 OFF|76|1847.310|1835.266|109.912|16.701|2374.966 / 1097.512|
|20261228 ON|100|2540.873|2546.544|139.895|15.963|2201.636 / 1350.612|
|999 OFF|90|1936.128|2663.916|158.540|15.856|1431.231 / 704.107|
|999 ON|71|1727.034|1753.954|124.585|15.500|929.097 / 1610.201|

Stage658 applied after Stage414/636/637/644 isolated source overlays and Stage649 exact flags. Stage661 transform exact Stage658 transformed journal preimage is SHA36da404baaccd1e269f9a586d1499e6109d25a84fe680f39d2b61ede17bf7e8d and specifically invokes computeRawTargetDigest / computeStreamingRaw. Its README identifies selected COW path. Current legacy actual code above invokes fully decoded record path and legacy shard reads; Stage414's raw byte shortcut relied on independent fully decoded/validated COW frame. That authority cannot transfer to current legacy spool CRC boundary without complete typed decoder validation proof. Historical timing magnitudes are not current measurements.

- Stage661 actual run53158928177 (retained `stage657b-659-660-661-662b-664-native-results.json`): same-lock fresh single target directory eliminated658/444 reads ON under raw/COW, but median total wall only12.330→12.082ms and17.593→17.202ms; TPS17.67→17.54 and17.35→16.21, both strict red. Current count/forEach duplicate directory is real, but not a fresh distinct mechanism, no current transfer/gain established.
- Stage682 existing exact legacy selected value materialization contract (run53188220817, `stage681-682-confirmed-native-contract-results.json`): all corruption/identity controls retained, no speed proof. Stage685 actual production-shaped fixed12 paired OFF/ON run53189492296 (`stage685-exact-legacy-owner-native-paired-results.json`): exact fixed raw/ACK/cold; owner CPU median reduction seed999 fresh -3.356% / cold +2.774%, seed20261228 fresh +1.129% / cold -1.144%, no selection. Do not rerun broad selective lookup.
- Stage723 after-force immutable mutation key reuse already tried. Stage731 specifically computes order ID once and passes to writer, leaves independent decoded identity check; exact actual Stage731b original red replay `stage731b-native-owner-original-red-exact-parser-replay.json` concluded CPU medians mixed (seed999 +25.46/+14.659%, seed20261228 -1.21/-0.223% fresh/cold), no selection. Current writeRecord stableId repeat is the same known mechanism, not a new improvement.
- Stage704b exact current Stage703 JFR (`stage704b-native-jfr-attribution-results.json`, run53201374906) actual owner walking/sprint nearest app-frame weighted allocations for legacy decodeKey seed999491,345,032 /698,944,600 B and seed20261228 92,008,472 /252,793,208 B; v2AvailableBytes/readControl also major. These are sample-weighted allocation bytes, not exclusive CPU/RSS or expected saving. Legacy get/readShard→loadPlacementForDigest actual stack, no authority to cache parsed shard across native calls or skip strict UTF8/order/trailing/CRC. Stage745 already targeted exact native ASCII decoder (candidate README, exhaustive71,964 cases); Stage713/770 control work already explored fresh control parsing/absence. No new untested hot-path behavior is selected here.

## Decision

No distinct measured exact-semantics candidate with a demonstrated material current opportunity found. Reusing raw/digest/CRC after save, deferring ACK, moving native work/locks off-owner or caching external control measurements would change correctness/admission; neither historical attribution nor current source supports it. Replacing entire legacy shard parser or speculative batching is not a narrow validated opportunity. Current exact full checks must stay; Stage779 and Stage778 owner phase/callback diagnostic remain independent prerequisite. Only if their actual guarded shared-motion measurement identifies a distinct material bottleneck should a separate component contrast be designed. No performance promise, no release readiness.
