# Stage768 actual independent negative-selection audit (cloud only)

Actual run53272321760, HEAD798b7eccbd8635cccab0a7dd71cd5e88bef02210, jobs164975665906 (999),164975666084 (20261228). Both native execution and artifact upload succeeded, both strict balanced performance decisions failed; no Nexuz, no release, no native patch or selection.

## Independent physical and workload replay

- Seed999 artifact18455641386,12960172 bytes SHA256 b10e3be29a50ce967401910bdc00f08dba8e34ca9adef6ac84daa5f8b87616bc.
- Seed20261228 artifact18455703357,14578583 bytes SHA256 dcc27a6901ff3a3eb7f3b6263783f8609f5fd558c726090d0273b6cb3d58be7b.
- Each archive2673 ZIP members, all CRC and unique. Both exact orders off/on/on/off and on/off/off/on verified, all actual cgroup membership and caps, 0 OOM/kill, exact prior receipt policy across each own fresh/cold and original paired parity green. Independent Abseil C++ Castagnoli CRC32C replay checked **659232 physical WAL frames / 274800536 raw bytes** across both seeds (321736 / 130424240 and337496 / 144376296). Complete 13-coordinate ACK maps exact across all eight fresh/cold phases per seed, fixed12 exact, each own cold physical WAL bytes **unchanged**. Independent raw replay re-read 5184 actual captured section/biome/BE/extra values incl absent vs present-empty, exact byte equality across all eight phases per seed, exact native checksum-enabled framed raw/biome/BE/extra digests and native prephysics proof before genuine persistence for each fixed target. No fixed cold regen/prepare/persist, normal native COMPLETE/lighting/available/publication guards. Water both actual layers seed999 401/58 cells81 columns and seed20261228 2826/1192 cells1504 columns, identical all phases per seed. Raw captures are actual keys read from native DB in the probe, not post-stop independent database reopen or whole LevelDB disk byte equality.
- Independently parsed raw log exact phase markers and all work events: seed999 177 feature-stage rows / 2301 actual stage executions,153792 stagedBlocks,177 apply/applied/durable anchors,39 apply ready,13 prepared/persisted/prephysics incl spawn,10865 projected cells; seed20261228 179/2327,189012 stagedBlocks,179 anchors,39 apply ready,13 prepare/persist/projection,15686 projected cells. All counts exact four runs per seed; cold 26 apply-ready rows and zero feature-stage/population/prepare/persist/prephysics events. These are native emitted feature and durable pipeline events, not all unlogged terrain/internal scheduler call counts. Both real workers actual monotonic metrics, trace zero all runs. Actual peak max2621333504B. Original paired physical gates preserved.

## Material speed result: negative

Independent recomputation from raw phase logs (not driver boot wall) reproduces exact pre-registered decisions, both adjacent differences positive but all three median thresholds red for each seed. OFF repeats quantify actual within-runner A/A spread; no retrospectively chosen seed/order/run.

| seed | metric | median OFF → ON | actual gain | required |
|---|---|---:|---:|---:|
|999|fresh wall|48.1136→44.9199s|6.638%|14.479%|
|999|fresh process CPU|114.535→103.675s|9.482%|19.345%|
|999|allocation / feature stage|22.731→22.293 MB|1.929%|10.000%|
|20261228|fresh wall|85.7702→79.2971s|7.547%|12.289%|
|20261228|fresh process CPU|145.320→141.520s|2.615%|10.000%|
|20261228|allocation / feature stage|21.859→21.105 MB|3.450%|10.000%|

All original comparative regression checks independently matched (fresh/cold p95, min level TPS, cold time/CPU and peak memory). They do not establish >=18 TPS, moving chunks/near visibility or Nexuz quality.

## Abnormal host gate precisely attributed to observed GC reason, not host quotas

Every one of16 actual phases contains at least one Full GC. All19 actual Full GC log rows explicitly say **Pause Full (System.gc())**, ~257.6–376.1ms each (999 11 rows, 20261228 8). None exceed the pre-registered total pause wall fraction10%, and coarse observer cgroup throttle and IRQ/steal far below10%/5%: 999 max0.01632% throttle,0.02675% IRQ/steal; 20261228 max0.16028% throttle,0.03675% IRQ/steal. Seed999 peak total pause wall fraction6.57%, seed20261228 ~2.10%. The additional predefined Full GC=0 criterion is therefore red in both fresh/cold, both seeds. Gains are insufficient even without this condition, so do not rerun by suppressing GC, relax thresholds, or change JVM config post hoc.

Read-only exact frozen archive census (Stage703 artifact18424709368, original core SHA89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02 and adapter6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0) scanned42246+5804 class files using complete instruction lengths, constant-pool resolved actual invocation opcodes, not mere string matches. Direct System.gc calls:
- Core Server$2.onRun(int), bytecode0, class SHA eaef2727104ae4ea2c0fd0822b30ea46a404dea651d6284bc258e81b19d8d4af, code SHA3bfcf0f100ae14f047ac38b0746929c30790a515a8b796d35f79746467c9591e.
- Exact Server.tickProcessor() bytecode12 constructor Server$2, bipush60 (hex103c), bytecode17 ServerScheduler.scheduleDelayedTask(Plugin,Runnable,int), core class SHA8fe96ae9141c2b6139c0a417d5b3af79aa4c6ab387c80b8462f000fec01efc3b and code SHAdd55ac9b4bbe959302e2883ebb9ee2a681c7066bb4e9e3cd5d0d47624770142d. Exact current repo source src/main/java/org/powernukkitx/Server.java blob323def17e5b06aa633ad45f84e8138d850f595d9 lines1299–1305 corroborates a scheduled one-time System.gc after60 server ticks when tickProcessor starts. This naturally explains at least a plausible startup explicit GC in both arms; actual GC rows contain reason, **not stack/caller**, so cannot attribute each individual call from timing alone.
- Core manual GarbageCollectorCommand.execute bytecode171, adapter guarded JournalHeapBudget$RecoveryScope.reserve bytecode114 and JournalHeapBudget.reserve bytecode177 (all exact code/class hashes in gc-census.json). The latter surround admission/check/retry, so blindly removing could alter fail-closed heap admission. There were no manual GC commands in the fixed fixture. Seed999 extra cold explicit calls could originate from budget guard or other caller; no stack evidence. Same frozen core and adapter except exact four Stage764 classes; direct bytecode census of all four actual candidate-overlay class members found zero System.gc/Runtime.gc calls, archived class hashes pinned. No causal claim about every System.gc call, no GC bypass proposal.

Verifier scripts are independent of candidate analyzer; local actual artifact bytes decoded directly and replay passed with Abseil ABI CRC32C test vector. `audit.py 999 [artifact.zip]` / `audit.py 20261228 [artifact.zip]` (stdin supported) verify exact archive SHA/size, real raw/ACK and numerical decisions. `gc_census.py [frozen-outer.zip]` replays exact frozen JAR census and Server delayed-task opcode proof. The actual four overlay class census was additionally run against seed999 archive members. All evidence is cloud-only. **Stage764 optimization remains mechanism-valid but material throughput/allocator win unproven, not selected.**
