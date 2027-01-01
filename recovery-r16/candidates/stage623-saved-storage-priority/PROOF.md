# Stage623: actual persistent storage hint for native saved-root scheduling

Stage619 exact native diagnostics both seeds (jobs 164412791798 and
164412792004) show stationary prior-durable packet state0 request ages at
worker entry p50 1.63–2.85s, p95 2.22–3.16s. Actual LevelDB read calls p50
1.10–2.42ms, p95 13.64–24.58ms; real lighting p50 2.43–4.59ms. No storage
false for these delivered coordinates. The problem is waiting, rather
than necessarily disk or lighting computation. Do not mark anything ready.

## Ordering-only candidate
* The existing exact native `LevelDBChunkSerializer.deserialize` first
  reads the coordinate/dimension VERSION key. If absent, it returns false;
  if present the remaining full serializer checks still run. Exact source
  blobs pinned for serializer/provider/storage/key and Stage379 priority;
  additionally inspect the actual fixture serializer bytecode for the exact
  VERSION getKey preceding first DB.get and its native null conditional.
  VERSION presence is only an advisory storage-admission hint; not a valid,
  durable, verified, complete, initiated, or light-ready chunk.
* At most 16 actual VERSION reads per level per 100ms sample and stop
  initiating probes once total sample budget exceeds 4ms; an individual
  DB call cannot be preempted (measure actual p50/p95/max rather than
  misclaiming a hard duration ceiling). Native DB.get uses existing
  LevelDBProvider.getStorage().getDb() exactly as native serializer does;
  never calls getChunk/acquire/readChunk, never creates a key, never
  mutates storage. Observe only current already-retained, already-physical,
  non-discarded, state0 unresolved actual roots in near closure or live
  initial login cohort; coordinates sorted near before login. Recheck
  identity/state/retention/provider after read. No journal/ACK query,
  no assumed durable receipt, no fake positive on null/exception.
  Probe runs before the existing pending scan and outside both private
  advisory memory locks (the native refill is not holding the queue lock
  at this callsite); no native storage lock is acquired by this code.
* Both arms sample the same code. Weak level maps retain primitive
  coords/identityHash/timestamp only, no chunk or DB references. A sample
  is refreshed at 100ms, expires after 200ms, cached root membership
  rechecked. Stale or wrong identity can at worst affect advisory order
  inside lifetime; ordinary native current-chunk/demand/dependency/CAS
  and full read remain authoritative. Failed/missing observations retain
  old priority. Provider close/transient RuntimeException is advisory
  miss and counted, never interpreted as positive.
* Candidate-only score3 (actual retained near closure) or 4 (live login
  cohort) for existing state0 work with positive native VERSION observation;
  original state>=4 urgent/closure scores0–2 unchanged, state2/other work
  unchanged, 1/8 actual oldest dispatch unchanged, original queue cap 4/12,
  fairness, CAS, dependency barriers, storage, lighting, publication,
  generation and recovery untouched. Only priority hints; no new demand.
  Identical fixture bytecode and both arms' trace; flag defaults false.

## Exact native evidence
Source includes only candidate fixture overlay, not production release.
After the Stage619 native manager exact equality check, require native
manager SHA dc959812b4fa0354ca1a03172094042ca6a35e15456975fbb481aa4850c5b52d
and all nine actual entry/callback/read/light/refill/score/interleave/submit
anchors. Keep unchanged Stage619 real persistent-read and lighting calls.
Trace per-refill primitive score+probe coordinates and weak planned
candidate references; actual post-CAS pre-executor submit marker records
lane, id, score, tier, age and exact native monotonic time. Existing
Stage619 actual full native storage success links coordinate+object id
and later call time to this submit. Require positive matched preferred
candidate submit and actual successful storage call on a real delivered
prior-ACK stationary packet coordinate, not mere key presence or a
selected candidate that never executed. Probe cost distribution, counts,
errors, rows, matched near and preferred witness reported. Bounded and
atomic output. Actual process diagnostics may affect timing. No promotion
without uninstrumented confirmation, full strict gate and native durability.

Both seeds exact unassisted same co-travel profile and saved-region
cold/warm native reconnect, same 3 CPUs/6 GiB/no swap/3328 MiB Java25,
fixed raw/ACK overlap, identity, inventory, authoritative stopped recovery
and recorded native storage/lighting preserved. Positive witness is
independent from strict native streaming/TPS/coverage gate; both are
required for candidate CI success. No Nexuz nor mobile claim, no ZIP.

Pure Java contracts cover retained root scope, near/login rank, no promotion
of unobserved coordinates/other stages, TTL, and actual unchanged oldest
partition. Full native compile and lifecycle/runtime checks pending CI.

## Stage623b zero-witness attribution only
Both Stage623 jobs 164432721508/164432721939 completed actual cold/warm native reconnect, with real persistent-read and lighting traces, but the paired assertion failed because every fresh/frontier/stationary/warm saved-priority section had zero raw VERSION attempts. No malformed parsed rows. Native overlay build, exact first-read pin and nine call anchors passed; configured debt flag was true and native cohort witness was positive. The gating reason is not yet proven. This diagnostic-only edit records bounded eligibility partitions from the existing reserved sample scan and actual state0 score call membership, plus presence of the existing effective startup marker. It changes no candidate admission, no priority and no I/O. Both arms identical tracing and all existing positive native and strict motion assertions retained. If the stationary phase has no retained state0 roots in this callsite, do not claim throughput from it or promote. If diagnostics show candidate roots outside the request snapshot, a future separate exact actual-candidate path must preserve native safety, cap and current retained identity requirements.
