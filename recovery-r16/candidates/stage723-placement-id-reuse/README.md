# Stage723 — after-force reuse of exact prepared placement ID (cloud fixture candidate)

Status: **prepared source/bytecode audit and isolated test candidate, no Java build or CI result yet.** No release, no Nexuz, no speed acceptance. Parent object 815900fc5a9497b058bba54e78ac1ba2f4609c85.

## Attribution and source decision

Actual Stage704b JFR artifact summary (blob c6dc2c847d4293d7e85adf65675b1832d1e84ae4): cumulative compute-thread park nearest application frame PlacementJournal.appendPlacementGroupForTest for seed999 login/walk/sprint 3373.9/4557.0/5574.9 ms and seed20261228 20663.3/7427.5/8639.7 ms. Multiple workers overlap; this is not wall time or CPU. JournalShardedIndex.publishShard, heap/disk admissions, and native WAL write/force are also sampled; no causal lock-hold phase attribution is implied. PlacementKey.stableId nearest app-frame allocation weight in seed999 sprint was ~1.12GB across all call sites, not this specific repeated call. Do not equate allocation weights with resident memory or claim this removes that amount.

Historical ledger/recovery: Study07 already introduced bounded groups with durable force; Stage207 coalesces final target rows only after full ordered preflight and WAL force, bound immutable mode; Stage245 thin index retains exact current-format spool pointers; group rollback/poison and disk/heap rejection semantics were explicitly hardened. Repository commit search is limited to indexed/default branch; queries for placement group, group lock, journal lock, group preflight, placement encoding, group planner, group lease and precompute found no matching commit. No claim of exhaustive history. No new batching, group size, WAL sync, admission, owner/index projection, sequence or recovery change.

Pinned source tree PlacementJournal.java blob eb02198f1c46933a9561bc710f9e398052304d29 lines388–497: method lock includes ensureOpen/policy, budget reservations, duplicate lookup/collision/refusal, sequence-dependent codec, target planning and ordered preflight, authoritative group force, then per-item history/store/owners/targets publication. Outside-lock precomputation of payload/targets would change admission or failure ordering without proof; not proposed. Source PlacementKey.java b1eb219035b80b1477386c694a83fc0661fdbbbe, PlacementRecord.java 7b2e589c2101c4879f5710cf59eb6fbf8b8e2191, JournalShardedIndex.java b8d9e1aceb16f12b8ec95d851310546240ee9ff5. The key is a record of immutable strings/primitives/immutable ChunkPos; stableId uses the exact canonical ordered fields and SHA-256. No mutable coordinate or capability data involved.

## Independently verified frozen native bytecode

Actual authorized GitHub Actions artifact 18424709368 (run53198730789) downloaded to memory and SHA256-checked:
- outer ZIP 5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722
- inner ZIP 2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8
- adapter 6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0
- Stage703 core pin 89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02 (build re-verifies entire package).

Classfile was independently parsed from the exact adapter, not presumed from the tree. PlacementJournal.class 88346 bytes SHA7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731; appendPlacementGroupForTest Code length1426 SHA b9977e82feb964be6b5c3791686973117732bc2bd7490a6c78f1f63c02739e40. Relevant exact bytecode offsets:
- 372 PlacementRecord.key, 375 PlacementKey.stableId, 378 astore local24 (original String).
- 641–657 new JournalShardedIndex.Mutation("placements", same local24 ID, storedValue, false); first mutation of fresh list before entity/target additions.
- 954 List.copyOf(mutations), 957 PreparedPlacement constructor; record is placed in ordered prepared list at 978.
- 1199 full placementStore.preflightBatch, 1216 appendBoundedFrameGroup (authoritative WAL force).
- 1273 cast PreparedPlacement, 1276 astore local25, 1278 aload local25, 1280 getfield record, 1283 key(), 1286 stableId(), 1289 astore local26 (redundant post-force String); local26 is used at 1308 appendToPlacementStore, 1329 publishEntitySpawnOwners.
- PreparedPlacement.class SHA89185e096894604d8f2d3e8d1e1047718875dc92f6d22056caaf13d08489b25d has final record, payload, storedValue, mutations fields.
- PlacementKey.class SHA1c0b386708257d26ae0da9d5d1548de3f02189545848303ec6ba30cd2a4f81f7; stableId exact hash and UTF-8/hex method Code 157B ffa15f6d87297946a380b1e1ff06704702ee862b09461640fd4a6a235a538357.
- PlacementRecord.class SHA351b47d3d83159c6f43de439102e42c3f781333e4cb8c9363da57c7fa25f492f, ChunkPos.class SHA7afb5acedf359a0f31a475ef991b34807feb9d0f650636ff5e4da55c575926a3.
- Mutation.class SHA38278d1f1cb89515f256df59896a6394aca21b50c4895195d5516cd18e635899 has final String family,key, final byte[] value and boolean onlyIfAbsent. Constructor requires nonnull key/family and clones only value. key()/family()/onlyIfAbsent() exact 5B direct field getters, no replacement of key. Ordered immutable List.copyOf preserves the exact first mutation even with later target coalescing.

## Candidate

Only after-force repeat is redirected to same-package helper; exact first prepared immutable placement mutation key is reused, not a cache. OFF (default) evaluates original PlacementKey.stableId() exactly at the original callsite through helper. ON only uses known placements first mutation with expected non-insert-only flag and 64-character key; otherwise invokes original. Optional direct shadow compares actual original hash, never enabled in performance A/B. No lock release/reacquire, no movement of work outside lock, no changes to input validation, first digest, duplicate/collision, per-plan bounds, WAL bytes, preflight, write/force, rollback, poison, spool, ownership, target publication or disk/heap guards. No new per-record identity storage, global cache, or capability behavior. SHA-256 is mandatory JVM algorithm; frozen fixture does not mutate JVM provider semantics between first successful digest and publication. Unproved dynamic provider manipulation is not a supported optimization scope.

The exact overlay rewrites one method, fails closed on immutable artifact and class hashes or mismatched callsite shape, compares every unrelated raw method_info byte and field exactly, and verifies JAR entry inventories: one changed PlacementJournal class, one new helper only. Original core/adapter and direct controls remain distinct. All tests are in disposable cloud loopback roots, no actual operator kit. The native witness records only per-kind powers-of-two lower bounds, never payload/identities; trace on both paired arms. No speed claim from witness alone.

Required tests in workflow:
1. Small real bound native journal direct frozen original/OFF/ON/shadow with ordered duplicates, pre-WAL collision refusal, placement/ACK parity, cold native reopen/retry exact sequence and byte-identical WAL. Test fixture bytes are not terrain. Helper fallback tested separately.
2. Actual Stage704b-derived two-player grounded fixture, seeds999/20261228 opposite arm order; exact core, packs/addons, fixture-only auth+identity, 3 CPUs/6 GiB and retained RLE/header/close flags. Only new ID reuse OFF/ON differs. Strict native motion gate and exact common-coordinate observed prephysics raw and stopped CRC-WAL ACK gate remain separate. Actual positive original/reused lower bound and no fallback/shadow in native arms.
3. After both native arms complete and close, reopen actual native journal with exact receipt and independently select the same 9–12 common nonempty raw+ACK coordinates for both. Recompute projection and compare cold ACK values, exact WAL sequence/bytes and receipt; this is native journal cold reopen, not full client reconnect/server startup proof. No generation or ACK writes during cold verification. Preserve historical strict motion failure if red.
4. Any mixed speed/near/TPS or cold failures mean no promotion; run quiet A/B again before asserting a meaningful performance gain. No claim of faster Nexuz or mobile play.

Static checks before object creation: Python AST parse all scripts and YAML parse + bash syntax per workflow step passed. Local cloud JRE is Java21 without compiler; native Java25 compilation and all runtime tests must happen in CI. No Nexuz access.
