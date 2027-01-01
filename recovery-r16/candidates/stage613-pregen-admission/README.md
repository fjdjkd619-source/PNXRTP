# Stage613: bounded directional pregen admission audit and isolated candidate

Parent 2897676c7a3e4de3e181e584ef36728c13d30bd5. **No production promotion,
branch movement, live changes, or completed runtime claims.** The current
execution computer was unavailable; the source and exact transform preimages
were inspected via GitHub. Java contracts and native A/B have NOT run.

## Actual shipped/fixture coverage

- Frozen ready server e52f4b9e89b86e69b62479a8feeeaef1f7767076 has manifest
  a8dbcfa72fafd89554b4eb28ecacb3208a88d084, no PNXRTP plugin in its recorded
  server package. Stage608 builds a separate installed plugin from pinned
  source/JAR branch 7b9292a765c7c6a5800f8daf2f2e70004d2bd253 plus
  Stage352 PNXRTP.java, PrefetchPlanner.java, PrefetchContracts.java overrides
  (pinned by apply.py). It pre-creates plugins/PNXRTP and uses the existing
  build-p121.sh against the native candidate kernel.
- The independent Pregen1.2 test branch has actual prior 2021 geometry/storage
  contract scenarios, fresh manual spawn 2 native COMPLETE+lighting/no hold,
  clean cold 2 persisted observations plus one native completion, child exits 0,
  stopped 34,787 CRC/sequence WAL frames and 4 distinct ACK targets matching
  DONE/current migration/no hold metadata in a copied LevelDB. This is not
  whole-cell comparison, current journal/cadence integration, or moving-client
  acceptance. Exact old JAR SHA 51eb621df7ec3ea634f00ac01467a135f390d5e9030db16ec09aa8dc4fc9b8e7.
- Stage352 optional near corridor uses real player displacement, first forward
  rows 2/1/3 and narrow outside-view lead, deduped round-robin owners; no rear,
  idle gaze or implicit manual spawn spiral. It uses the real Level owner
  scheduler and requestChunkGenerationToState(COMPLETE). It uses
  hasCompleteChunkGenerationDemand for near retained partial work, otherwise
  skips already-generating coordinates. Native kernel and journal own
  publication/persistence. Plugin does not write LevelDB or mark COMPLETE.
  A read-only native metadata snapshot is a separate DONE/hold/migration witness,
  not a substitute for WAL/physical durable verification.
- Existing bounds: max 24 coordinates/read, one bounded async storage worker,
  at most 2 own pending wrappers, 1 at memory >=65%, one request per interval
  4..1s; TPS/memory/native pending/suspended/inFlight gates, 3 consecutive
  native failure circuit; no cancellation of entered native work. Near opt-in
  permits one near target over pending threshold only at spare reported TPS
  and memory, without bypassing suspended/inFlight caps.
- Stage352 run.py c5d662ef31f0c0c26a801490c3860db7ab6d88c9 explicitly tested
  travel after earlier spawn prewarm/positioning, not equivalent to current
  unassisted dual-client route. Stage608 workflow .github/workflows/p121-lazy-column-pages.yml
  (blob 5722dfeba6b77279754ae3a9cda83aec52006fa2) uses matrix
  travel=0; stage608/run.py blob a1d9e447aa68ec02b388e9e89c7d0d33f46016be
  contains no rtpgen command and no PNX_TRAVEL reference. The installed plugin
  remains explicitly idle until /rtpgen start. Unassisted native first-login
  and actual co-travel gates cannot be inferred as plugin-assisted.

## Concrete admission shortcomings and scope of fix

Stage352 checked global server TPS only; actual Level doTick cadence may be
lower (getMeasuredTps is volatile measured wall-clock ticker, initially zero,
unlike target-clamped capacity). It checked corridor and pressure on producer
submission but queued level-owner task validated only producer epoch; normal
turns/idle/disconnection do not necessarily change it before dispatch. Finally
the P121_TRAVEL_REQUEST witness was logged before the scheduler wrapper actually
entered native generation, and cgroup v2 root memory.current/max may not reflect
a named delegated process cgroup (as in hosted 6 GiB fixture).

Candidate:
- Use both global and actual Level cadence for **new voluntary plugin** admission.
  A zero first Level sample permits a single conservative warm-up entry only
  with memory<65, server TPS>=19, pending<=8, suspended=0, inFlight<=1. No
  near congestion override in this fallback. Zero after a positive sample is
  not warm-up. Existing native hard pressure and memory cap remain.
- Publish immutable owner/epoch/coordinate/memory/warmup ticket from real
  current motion. A synchronized claim and 2.5s monotonic freshness check at
  level-owner entry guard delayed wrappers. Recheck native demand, current
  loaded readiness, queue pressure and actual cadence immediately before entry.
  Claim is compared against the same snapshot used for diagnostics, with
  release of only unentered slot on replacement. Later stop/turn may never
  cancel or retract an accepted native request.
- Hard CAS lease on the count of entered native futures (<=2, <=1 if current
  admission requires it). Release in actual native completion callback or
  synchronous failure; do not time out or cancel accepted native futures.
  Distinguish wrapper deferrals from native failure/completion. Log actual
  producer native entry with monotonic time only at request invocation.
- Sample process's own cgroup-v2 path from /proc/self/cgroup before root/v1/heap
  fallback. No synchronous filesystem read added to level-owner dispatch.
- No changes to native generation, scheduler/lighting, journal, storage
  projections, visibility, content, or strict acceptance conditions. Plugin
  remains idle by default. Manual spawn mode stays opt-in.

## Reproduction on a connected build runner

After exact Stage608 checkout/build and its existing Stage352 plugin source
overrides, run `python3 recovery-r16/candidates/stage613-pregen-admission/apply.py plugin-source/PNXRTP`.
It verifies exact Stage352 input blob hashes, overlays only plugin source/tests.
Run existing build-p121.sh against exact native candidate; existing
PrefetchContracts invokes new PrefetchAdmissionContracts. Contracts assert
actual cadence low/zero fallback, all 86,400 bounded pressure combinations,
immutable/expired/turn/clear ticket semantics, simultaneous CAS native slot
caps 1/2, delegated cgroup path; neither native client nor kernel is mocked
by a success assertion.

For **optional separate** assisted A/B, use derive-driver.py on the exact
Stage608 run.py into a NEW driver path. Run under the same kernel/adapter,
seed, cgroup, settings, and all cache/feature flags. Set PNX_PLUGIN_ASSIST=0
for unassisted, 1 for trial with explicit /rtpgen start **at the existing
actual native-motion barrier only**, never before initial two-client login.
Use identical PNX_PREFETCH_NEAR for both arms. The derivative retains existing
strictMotionGate and all native persistence, raw, recovery and client checks;
it records stage613Plugin native entries, deferrals, status cap, first login
unassisted and cold idle. Off has zero plugin entries; on may legitimately
admit zero because foreground has priority, which is an inconclusive
assistance test, not proof of improved throughput. Do not waive strict native
motion acceptance, alter its workflow, or promote a prewarm producer based on
this optional comparison.

Required next proof: actual Java build, pure contracts, runtime native two-player
co-travel off/on, no hidden pregen, positive entered-native witness if assessing
assistance, sampled max nativeOutstanding <=2, all existing native durable
ACK/LevelDB/reconnect gates and strict unassisted movement gate unchanged.
