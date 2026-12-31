# PNXRTP / Fantasy R16 — checkpoint 2026-12-31 16:52 MSK

**Not a release.** No new ready server ZIP; no modifications to the owner's live Nexuz instance. The frozen earlier test package remains on `work/r16-p121-ready-server-20261230` at `e52f4b9e89b86e69b62479a8feeeaef1f7767076`.

## Verification boundary

The following results are from real native PNX/Terra server processes and two independent local Bedrock-protocol clients on GitHub Actions, Java 25, 3 CPU affinity, 2560 MiB JVM heap. They are not measurements of Nexuz or actual Android devices. The clients perform real movement with observed server positions, not repeated teleportation. The old live test reported gaps in terrain and 0.2–0.5 visible chunks/s. No candidate here yet passes **all** sustained movement requirements.

Strict entry gate remains: both players each 24 s slow/fast motion; actual forward ≥85/170 blocks; ≥1 newly delivered unique chunk/s each mean and every rolling 6 s ≥6; exact near 3×3 coverage throughout, TPS ≥18, p95 tick sample interval ≤1250 ms; no generation/identity/persistence errors, independent save/cold readback. Higher speed is preferred. Generator ≥95% and R16 100% remain separate final acceptance gates; art/natural occurrence/loot/mobile visual are not validated by engine tests.

## Confirmed correctness work

- Stage397: synthetic native 1,146,880-record journal, 29 sealed segments, cold mount 35.218 ms, stopped no-write process 2.762 s; previous raw/receipt unchanged. This is journal scaling evidence, not terrain startup or real-host performance.
- Stage421: observed direct native `BlockLeaves.onUpdate → Level.setBlock` modifying private target before publication. Exact boundary fence defers that mutation until the actual native publication boundary, with original scheduled leaf callback retained. On/off controlled witness, natural former mismatch site and dual fresh/cold raw proof. No disabled physics or fabricated COMPLETE.
- Stage433: deliberate process halt after full authoritative WAL group force and first derived shard publication. Recovered exact 32 rows, no duplicates, no false completion/ACK, 6176 final placement records/6208 links match uninterrupted control and repeat-cold; previous sealed bytes/receipt unchanged. This is isolated native journal crash evidence.
- Distinct offline identities and persisted separate inventories (Apple3/Bread5) across actual native loopback reconnect; self-signed test fixture code is not a production auth change.

## Recent performance experiments

| Candidate | First joint spawn (s) | Slow / fast delivered unique chunks per second, A and B | Strict |
|---|---:|---|---|
| Stage437 synchronous root writer | 84.599 | A 1.000/.167, B .917/.167 | RED |
| Stage437 bounded async writer | 129.020 | A .583/.417, B .375/.292 | RED |
| Stage438 scratch off, profile | 120.674 | A .458/.167, B .500/.292 | RED |
| Stage438 scratch on, profile | 156.241 | A .333/.292, B .417/.250 | RED |
| Stage439 scalar off (scratch on) | 134.043 | A .625/.167, B .417/.333 | RED |
| Stage439 verified scalar on | 61.092 | A .958/.625, B 1.083/.417 | RED |
| Stage439 scalar shadow | 101.212 | A .500/.375, B .458/.167 | RED |
| Stage440 decoded COW page cache off | 88.162 | A .875/.542, B .833/.375 | RED |
| Stage440 decoded COW page cache on | 120.177 | A .583/.125, B .417/.167 | RED |
| Stage440 decoded COW page cache shadow | 96.617 | A .750/.333, B .625/.333 | RED |

All above completed functional/cold/inventory checks; none is a promotion decision. Hosted runners can differ even at equal affinity, so Stage442 pairs flags in sequential fresh copies on the same runner.

- **Stage438 JFR:** over approximately 59 seconds motion, scratch off compute estimated allocations 32.49 GB, `double[]` 13.04 GB, journal park 37.19 s; scratch on 17.10 GB, `double[]` 3.95 GB, journal park 49.86 s. Allocation samples are estimated churn, not resident memory; different work completed. A specific allocation reduction is demonstrated, but overall throughput remains constrained by journal and dependencies.
- **Stage439:** exact new scalar entry on actual generated classes, original array entry kept, constant reads only, fresh context, malformed/unproved forms use existing path. 1,152+ actual class admissions, 32,768 raw-bit shadow checks passed. One strong sample, not a reliable rate guarantee; paired test in progress.
- **Stage440:** bounded decoded page reuse only after mandatory fresh full SHA-checked object read. Actual shadow 32,768 checks, unit 24,576 comparisons and corruption/missing/wrong-bucket failures; on path >151k hits. No robust throughput improvement; do not select on performance evidence.

## Ongoing work

- Stage441 bounded ephemeral *local thin placement location* prototype: only exact receipt-bound writable composite tail, 32-byte spool pointers, authoritative WAL and spool validation unchanged, fixed admission plus disk spill at cap; sealed history already omits placement pointer shards and rebuilds stable locators from the verified WAL. No legacy/ordinary mode change. Both actual arms built and started; mandatory native cold and controlled crash gates are still open. Run [52954957376](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/52954957376).
- Stage442 same-host scalar pair, two seeds with reversed order, full native dual/cold gates. Run [52955123502](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/52955123502).

## Evidence

See `recovery-r16/evidence/stage437-native-*.json`, `stage438-native-*.json`, `stage438-profile-*.txt`, `stage439-native-*.json`, `stage440-native-*.json`, and candidate source directories. Use the full 62-section project specification, acceptance matrix and the latest `recovery-r16/POST_GENERATOR_ACCEPTANCE_20261231.md` for remaining world/art/biome/texture gates. The direction is a coherent, varied fantasy world with high-quality original structures and mobile-friendly visuals; speed fixes must not reduce content or correctness.

## 14:37 MSK follow-up

- Stage441 RAM-only local thin pointer on/off both pass actual native dual functional/cold/inventory, strict RED. Off joint entry 62.074s, A 1.292/.417 and B .917/.625, TPS17.76. On 142.715s, A .625/.333 and B .542/.250, TPS17.48; actual >20,480 memory pointer publications, 57,344+ reads, bounded weight ≤13.56MB in last sampled epoch, no spill. The isolated cap-spill unit passes 289 exact checks. This change alone is not selected for actual speed.
- Stage443: forced process halt after authoritative group force and first **memory-only placement pointer** publication; the actual process exited 23, then recovery found all 32 group entries, exact sequence and no premature completion/ACK. Final metadata semantics: 194 positions, 6176 placements, 6208 links, sequence6756, digest b088d4ca252c45692629731dcc0cab3b1b91e5f1eb7381af69f1c141581a1914 identical across disk control, crash recovery and re-open. Two old sealed segments/receipt unchanged. Synthetic prefix 7.132s memory vs14.197s disk (approximately 2x), not a terrain or Nexuz speed claim.
- Stage442 seed999 same physical hosted runner, off→on: first joint entry64.076→62.577s, A fast .500→.750/s, B fast .458→.667/s; slow A1.25→1.042, B1.25→.750; TPS16.24→17.49. Near coverage still3/1 or2/1; both strict RED. Reversed-order seed20261228 pending.
- Stage444 now tests full bounded active-tail metadata in RAM, exact snapshot/heap lease transferred into immutable COW merge at seal, only on receipt-bound writable composite runtime; the normal native disk spill/fallback stays. Stage445 independently compares metadata and locator row hashes after actual forced crash at ephemeral metadata publication. Neither is promoted or tested on Nexuz yet.

## 15:25 MSK follow-up

- Stage453 pressure relief: two actual local native seed tests functional/cold/identity/inventory/raw PASS after earlier cold failure; actual unused memory reservation trimmed on both, no increased RAM limit, no error. Cold first login still slow (64–241s). Stage454 exact native pressure trim and Stage457 actual sustained pressure defer→durable completion→resume→cold exact (160 anchors, 5600 sequence) proved without relaxing hard bounds.
- Stage456 both exact same-host, two-seed combined disk vs full memory/aggregate/small-direct/pressure: seed20261228 joint entry102.120→83.602s (18.1% decrease), slow A.458→.667 B.417→.875, fast A.125→.375 B.208→.292. Seed999 joint entry149.739→128.213s (14.4% decrease), slow A.375→.542 B.292→.500, fast A.167→.208 B.333→.250. Both strict red despite improvement; no final ZIP. Cold both exact across flags; no real Nexuz test.
- Stage461 diagnostic safe contiguous cohort, seed999 same host: original configured sent threshold56 vs exact alternative only when all 25 contiguous near accepted chunks are currently native COMPLETE/lighting-ready/available and safe respawn ready. Actual accepted counts28 fresh,32/37 cold. Fresh joint entry91.753→59.678s, worst cold173.781→66.092s; native identity/inventory/raw/cold gates PASS. Still strict movement RED; no production threshold change, second seed pending. This demonstrates an alternative spatially verified login gate, not fabricated COMPLETE or a substitute for improving chunk generation.

## 16:52 MSK checkpoint

**Still not a release.** No changes to the live host or user world. All paired motion tests still fail at least one strict gate, notwithstanding useful isolated improvements.

- Full memory metadata candidate under exact quota: controlled forced crash retained all 6,176 placement rows and exact metadata/locator digests; original raw sealed files/receipt unchanged. Synthetic prefix 4.528s vs10.741s after combined protections; not actual terrain rate.
- Stage468 guarded optional final roll when the exact heap admission is denied before mutation: controlled actual journal pressure verified 5,565 records and unchanged 1,052,421-byte active WAL, then cold exact read and seal; no lost acknowledged work. Stage477 independently verifies stopped CURRENT, root/page authentication, sealed raw bytes, actual active-tail frame CRC/sequence/world, previous raw/receipt and separate inventories. Two actual native seeds pass normal stopped audits. Natural optional-close deferral occurred in two earlier actual runs, but earlier fixture classified every nonempty WAL as sealed; those earlier pair failures are not retroactively promoted. Controlled actual two-player fresh close pressure and verified active prefix cold replay now in Stage486.
- Stage469: selected authenticated native frame + bounded scratch envelope improves paired joint login in both seeds (61.083→53.570 and125.231→112.754 seconds), but movement mixed. Stage471 immutable page identity cache has high hits, exact cold but no robust gain. Stage472 canonical SHA routing scratch paired improves first login ~7–8%, strict RED. Stage470 exact actual pool test 2 vs3 workers on the same three CPUs: third worker no robust gain, retain two.
- Stage473/479: several actual near3×3 rings had zero native COMPLETE demand on one player throughout sampled movement. With Stage474 ordinary free-slot fairness, a previously starved client's zero-demand observations dropped 56/56→9/56 (seed999), and53/57→24/58 (seed20261228). This is a measured distribution improvement, **not** a claim of stable chunk speed. Stage477 exact same-host repeat both seeds confirms native correctness but strict movement still red. Shared coordinates count for both players; no extra cap, no eviction, no synthetic centers. Most remaining missing samples are native NEEDS_LIGHTING awaiting neighbor state5→8, not missing client transmit. Stage475 total balanced certified blocker weighting had mixed throughput; not selected.
- Stage476 current JFR paired native motion profile valid in both arms (~58.67 seconds): compute allocation estimates 48.19/48.49GB, not live heap; major hot stacks readPlacementBytes ~15GB and nested ExpressionFunction ~14GB; cgroup root missing control probes allocate NoSuchFileException stack traces and regex/hash/family work dominates repeated COW reads. See Stage480 detail. Stage478 decoupled exact ASCII + fresh control scratch (no absence/usage/quota cache) first seed999 functional/cold exact PASS, worst cold149.235→115.658, strict red; second seed pending. Stage484 fresh directory enumeration instead of exceptions is slower; rejected. Stage485 isolated Java25 Linux access(F_OK) errno microbench exact and faster (real missing root243.468→160.203ms per100k), actual fixture experiment pending; no production native-access flags altered.
- Current isolated tests (all no prewarming): Stage481 certified scalar expression under current journal, Stage482 fresh bounded per-target read-only digest envelope, Stage483 canonical Air locator shortcut with old-function shadows, Stage486 forced close with authentic active-prefix audit, Stage487 optional fresh native control access in isolated fixture only, Stage488 genuine co-travel directional admission on current baseline. Each must keep all exact raw/cold/identity/inventory and strict motion gates. User's hardware 3 cores, 6GB RAM, 25GB disk, two players remains the target.

Evidence: `stage470-475-paired-native.json`, `stage473-actual-near-hole-state.json`, `stage474-fairness-pair-seed999.json`, `stage476-native-profile-rootops.txt`, `stage477-stopped-audit-pairs.json`, `stage479-fairness-near-demand-diagnostic.json`, `stage480-hot-allocation-detail.txt`, `stage484-485-fresh-control-microbench.md`. Full R16 creative/natural/mobile acceptance remains pending after strict engine motion and actual Nexuz are validated. No structure/biome/texture content has been removed to accelerate the engine.
