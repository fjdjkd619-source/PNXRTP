# Nightly operator UX — source-only design, not implementation or release

This isolates the next **operator** work from Stage796 full native r512 repeat.
No host access, deployment, launcher edit, server command, active branch change,
gameplay acceptance or release. The existing Stage789/792 optional benchmark
archives and normal launcher remain immutable. Real Nexuz short test still
requires exact owner approval; no unattended real-night use until actual gates
pass. The user wants one action before sleeping, finite pregeneration using
the same world with no lost saved progress, a short status, and safe operation
on 3 CPU / 6 GB / 25 GB while two mobile players normally travel together.

## Pinned reference chain and honest scope

- Base PNXRTP source donor Stage613 (the basis of existing Stage686/738/762b/786/790
  transform chain): `recovery-r16/candidates/stage613-pregen-admission/PNXRTP.java`
  blob4a017c5aa0b5f6880e51cf1fbfea505571e8ed5a. Inspect/reconstruct exact current
  Stage790 before implementation, not patch this historical donor in place.
- Stage786 actual selected nightly safety source transform d83199f9cb404f78e997e9573446d2e70e17dc49,
  guard 87703c73eb343e8adab4a34f967495e41bb3aeca; exact Stage786 generated
  main c0b38664cecee3682bbc407f197f96c6e9407f86.
  Both producer and final owner gate prevent discretionary native entry when
  non-SPAWN / online players / missing, invalid, stale or low disk sample.
  Existing collectFinished first and accepted native ownership untouched.
- Stage790 source transform653f57d4c8c23758d61ebde61579afcfb6e4fdca,
  NightlyDeadline790.java159ae7986ce7a99001d8c3475ed03faa35809e09; generated
  main385e2a0b5175976c8332a2ba6f19b6efd230a238; actual JAR
  4a721156fbb33b182a4ce8ae5757ade17695b38135f151e35e98084ed3719182.
  Process property `pnxrtp.nightly.maxSeconds` is immutable config, absent means
  disabled, explicit invalid refused; range1..86400 seconds. The attempt arms
  on explicit new successful start, not Java process start. Elapsed monotonic
  time includes holds and manual pauses. Redundant start/resume does not rearm.
  It is an admission cutoff, not server shutdown, cancellation or persistence
  proof. Stop clears the attempt; restart is unarmed until explicit start.
- Stage792 optional exact benchmark wrapper724c5f74fdfb26169350fde57007da0a9d8cc3c6
  and Russian operator manual1e02f20ec9079e5a951a6256369f635b4fd984de,
  actual build-only archive13dbb3558aaa8eaaafeecbf07c1325736e8a66cf.
  Isolated marked benchmark directory, explicit canonical panel quota root,
  explicit duration, no auto-start, no auto-stop. Never rename this wrapper
  into production or point it at old live worlds.
- Actual Stage788 disk hold and Stage791 deadline accepted-drain positive
  independently verified; Stage793 actual native online hold and accepted-drain
  positive (corrected read-only full replay, original CI JSON-key type red
  retained), archive393904d034aa30b3e5245b43d1ee7050a0abdfeb.
  Stage793 native first spawn ~118s still NOT acceptable gameplay; postlogout
  additional entries observed after actual disk refresh/pressure/storage checks,
  not an immediate resume guarantee. Disk boundary accepted drain is still
  unobserved, distinct from timer or online boundary.
- Actual r512 old negative archive00de09de0820caa91a51540aaa178467cc7ad4a1:
  1405/3209 partial, journal memory admission repeated; actual Stage794 small
  contracts + Stage795 record-only replay exact original450021 logical events
  and1405 ACK preserved through compaction (archive2846d0ab0e5211ec7a57c72a6064d42e37cebf34).
  This is not a native full-area or gameplay pass; Stage796 exact repeat
  4e2321efd68587c2b91a2842918d0d249182d984 is ongoing at design time.
- Synthetic isolated PlanStore source0d399c4c3178e0712e09a5d559078495c2bbe800,
  build-only proof216f9d769ed65e3307eaffec9dea22cf12eeff95, adapter/lifetime
  contract eb946ebe9c7674d4b860601e1dc76ea07b796a14. It is not a native owner
  adapter, completed-coordinate proof, external process lease or scheduler.
  It explicitly forbids auto-start and ambiguous restart; no integration claim.

## Recommendation: one native console command, fixed timer at boot

Once a **separately accepted** production candidate with exact authorized
world and correct whole-panel quota evidence exists, set the opt-in guard +
default time budget ONCE in the reviewed launcher/configuration (8h =
28800s; 10h = 36000s). Keep guard off for normal default behavior, and avoid
the test-only fixture auth and benchmark launcher in any future production
package. On an already running explicitly nightly-enabled server propose
a single operator action in the panel console:

```
rtpgen night world 512
```

This is **proposed syntax only**, not supported or safe to try in today's
archives. It means finite SPAWN disk around exact bound world's actual spawn
chunk, approved radius in blocks, speed4 / existing max pending2, with
already configured time budget. Before candidate acceptance use initial
short isolated radius192 only; any later larger radius is an explicit
per-profile cap, not automatic. The literal example512 is conditional on
actual validation; do not extrapolate 8h coverage. Radius512 has 3209 disk
targets centered on chunk grid; dependencies may include other coordinates.
Radius is not a world border and does not limit player-generated chunks.

At startup user sees the configured time (8h/10h), maximum allowed radius,
world identity and the quota scope or refusal. No nightly pregen starts
automatically on boot, no action scheduled at a wall-clock hour, no automatic
server stop/kill. One command per bedtime: it can arm with zero admissions
while waiting for fresh disk scan; status must say waiting, not "running
successfully" until admitted. If a duration override is later essential,
add a separate typed explicit duration to the native attempt only after
new contracts; do not silently override immutable Stage790 maxSeconds via
a live system property, nor claim one command changes the process deadline.

### Why not a wrapper issuing five ordinary commands?

Current existing benchmark instructions require:
`rtpgen world world`, `rtpgen mode spawn`, `rtpgen radius 192`,
`rtpgen speed 4`, `rtpgen start`, then status.
These are fine for the approved isolated manual benchmark, not an atomic
unattended automation. A wrapper typing each without exact responses
can leave partial configuration or start wrong world/radius after a refused
step. Current Stage613 `selectGeneratorWorld` resolves case-insensitive
folder/provider aliases and fallback getLevelByName; `resolveGeneratorWorld`
allows default world; `startGenerator` rereads per-world config, and memory/
world checks can reject after some selection mutations. `setRadius` resets
plan, `setSpeed` mutates speed, `mode` resets plan, `/rtp reload` reloads
config and resets plan, and `reset` clears counters. These routes must not
silently change an armed bounded job. Future single command should enter
existing native plugin directly, not emulate admin console commands or add
HTTP/control service, reverse shell, credentials, background supervisor or
new host access.

## Proposed exact operator interface contract (review first)

1. Add only a console-only / existing `pnxrtp.admin` authorized command
   branch, explicit 3 args; reject player invocation (including admin),
   malformed/overlong numbers, weird aliases, missing/extra args, non-SPAWN
   mode override, absent/invalid nightly guard OR absent/invalid bounded
   duration, and disallowed radius (32..reviewed cap, never simply10000).
   Verify exact one loaded Level with literal approved folder identity,
   exact current native provider name/dimension0/seed and spawn center chunk,
   no fallback/default/casefold or changed/sanitized alias worldKey. Bind
   actual generation policy/engine/pack identity observed from native
   immutable authority, not a string guess from user config; directory and
   quota root must be approved and canonical. Native Level reference, level
   lifecycle identity, world/provider identity, exact spawn center, immutable
   policy and cap are verified before changing any persistent options.
   If a reliable read-only typed identity accessor is missing, block this
   path pending such interface instead of parsing arbitrary stdout.
2. On native owner/main command path, validate all inputs and actual current
   online count (must be zero), Level not closing/resolved, generator-enabled,
   existing memory and failure/recovery health; require no active attempt,
   no stale pending wrapper/nativeOutstanding, no unresolved probe/retained
   old owner ticket that can later act. Revalidation immediately before commit.
   In particular no accepted work cancellation, no reset to hide pending.
   An invalid request changes none of generator config, level, cursor, timer,
   gate state or counters. Existing disk scanner starts only after generating;
   a valid new attempt may wait on an initial missing disk sample with no
   issuance. Config invalid, wrong policy or known permanent failure reject,
   not arm indefinitely. No synchronous full disk walk/LevelDB scan on
   command/main owner.
3. Commit one immutable in-memory attempt descriptor {explicit attempt token,
   loaded Level/lifetime identity, immutable policy, exact spawn chunk,
   radius, speed4, finite deadline}. Apply only this descriptor after
   validation, then call a refactored common existing start commit path
   with actual verified fields (NOT sequence of mutating setters, and no
   re-reading mutable per-world options after validation). Reset **only the
   planner cursor/probe epoch and attempt counters** while no prior accepted
   work remains; never clear disk state, journal, current saved chunks,
   native generation or semantic caches to pretend faster progress.
   Begin Stage790 monotonic arm once; existing Stage786 reset discards old
   disk evidence; no new native request until fresh evidence and all
   original admission guards pass. No new scheduling thread. Do not write
   ordinary config.properties as proof of durability; persist optional
   reviewed profile/attempt metadata separately only after safe identity and
   atomic persistence are available. Config write failure must not result
   in a half-armed attempt.
4. Descriptor immutable until stop and actual drain/area audit. Bind its
   token/identity to producer and final owner gate, with existing ticket/
   epoch/nativeOutstanding rules. Reject changed Level/provider/world,
   policy, spawn center, deadline or operator state. No blocking filesystem
   scan on final owner. If live descriptor identity can only be observed
   with a fresh async sample, fail closed when unknown/stale; generation
   must not silently switch center. Both admission checks reject online
   players. Join after final owner check is already accepted work; drain
   exactly once, no deadline or logout edge cancellation. Preserve existing
   storage/lighting/ACK/readback and TPS/memory admission semantics and
   exact original speed/cap; user must not be forced to teleport/fly.
5. Freeze mutation while active OR stopped but pending/draining:
   ordinary `mode`, `radius`, `speed`, `world`, `reset`, `/rtp reload`,
   legacy start, or another differently scoped night command refuse with
   a useful status, rather than changing plan, epoch, budget or selecting
   another world. A duplicate exact night command returns status only,
   no automatic resume or deadline rearm. Status available while paused.
   Existing manual pause stops new discretionary admissions; explicit
   ordinary `rtpgen resume` before deadline resumes same bound attempt
   (no rearm, only on original allowed conditions), and never starts a
   stopped night; manual pause not cleared automatically by player exit.
   Online/disk automatic holds can clear only on same armed attempt and
   fresh native proof. New explicit `night` command only after old stopped
   and pending==0, nativeOutstanding==0, no stale outstanding owner/probe,
   actual clean lifecycle. A different radius/profile must not become
   effective while old accepted work exists.
6. Existing `rtpgen stop` closes new issuance and invalidates unused tickets;
   only acknowledge "new requests stopped" after owner gate state invalidated,
   not "world saved" or "server stopped". Pending accepted native completions
   continue under kernel authority. Status distinct stop requested/draining/
   stopped (both actual plugin pending and native owner counters, no
   false zero if unavailable). Manual server `stop` only after appropriate
   drain and verified normal native save/recovery path. No kill/forced
   eviction or deletion to reclaim storage. At expiry new admissions refuse
   via Stage790 monotonic final owner gate; leave server running, even if
   users play after the configured cutoff.
7. Earn a terminal state "all requested targets verified" only by exact
   audited cursor coverage + authoritative per-target persisted DONE
   checks, no outstanding accepted work/errors/holds, and actual required
   durable verification; it is **not** world-wide completion or normal
   client gameplay acceptance. Original marker/counter authority must not
   be replaced or interpreted as physical WAL/ACK proof where absent.
   If proof is incomplete say blocked/waiting/draining, not completed.

### User status: simple without fabricated progress

Proposed `rtpgen status` in nightly mode retains original counters and
adds a short primary view, e.g.:

```
Ночной режим: пауза (игрок онлайн). Осталось 5ч 41м.
Участок: radius=512, центр (chunk 0,0), 3 209 целей.
Подтверждено в текущей проверке: 1 405/3 209; осталось проверить 1 804.
Новых запросов ядру: …; COMPLETE+lighting: …; незавершённых: …/2.
Диск: …/… (оценка дерева, возраст …); резерв …; квота панели … / неизвестна.
```

Illustration, not live metrics. Original `persistedObservations` is labelled
observations, not unique world count; `completedRequests` is runtime
COMPLETE+lighting, not necessarily persisted; `nativeEntries`, wrappers,
deferred and pending are distinct and player/native gameplay can generate
extra targets. Do not derive exact percent from those counters. To expose
"confirmed in this pass" require original unique SpawnCursor disk
enumeration contract, count only exact per-coordinate batch removal after
`StoredChunkCheck.Result.PERSISTED_DONE` for current immutable Level/epoch/
attempt (e.g. increment only successful `spawnBatch.remove(coord)`),
prove no double count, stale probe, re-add or cross-world carryover; add
small bounded per-pass dedup if original uniqueness cannot be proved.
Do not treat runtimeReadySkip or native COMPLETE as durable confirmation.
Compute exact target total from same radius/center and proven integer disk
predicate, not a rough area or dependencies. No expensive disk scan just for
status. On restart new pass counts from zero by actual re-verification even
though prior saved chunks persist; label "already present and rechecked"
where the existing authoritative check supports this, not regenerated.
Unknown count/rate shown as unavailable. Optionally estimate remaining
verification time using deltas of confirmed unique targets only within a
sustained current useful interval, clearly labelled estimate; mixed old
recheck/new generation, safety holds, deadline, native-pressure or no recent
progress -> no ETA. Do not equate observed confirmation rate with actual
new generation/s; only report separate meaningful new-target rate when
independently correlated with exact new native persisted proof and interval.
No guarantee 1/s, no extrapolated overnight result from earlier cloud pilot.

Typed hold/reason status should preserve distinction:
- invalid identity/profile/guard, no fresh disk sample; quota unknown;
- online player; manual pause; deadline elapsed; disk soft threshold/
  physical reserve; memory/TPS/native-pressure; actual native fatal or
  storage error; stop pending or drain. Report original reason before other
  generic caps overwrite it. Existing Stage786/790 reason codes already
  available; no string matching to fabricate new semantics.
- Journal compaction resource pressure typed hold is only **source design**
  `RETRY_PRESSURE_DESIGN.md` archived68382cd0..., NOT implementation.
  Until actual native typed interface exists, honestly show current native
  diagnostic/long pending advisory and unavailable maintenance status;
  do not infer "pressure hold" or "all clear" from absent plugin errors.
  Prior r512 native errors occurred with 0 plugin cancellations and 2
  pending. Preserve true permanent recovery failure, never treat ordinary
  BUSY/pre-I/O admission refusal as corruption or force-cancel.
- Status should distinguish counters sampled now from prior/stale data; if
  restart or identity lost, zero native count is not evidence that old
  accepted work finished.

## Restart and durable authority: no auto-resume in first operator version

For user "progress after restart", the preferred initial behavior is:
same accepted saved-world directory, normal verified native resume startup,
idle plugin, then explicit same `rtpgen night world <radius>` after recovery.
Rebuild planner from actual same spawn center and verified world identity;
ordinary existing persisted LevelDB/raw/ACK authority checks skip already
saved targets, not a cloud sidecar cursor. New attempt is explicit and
new full configured time budget; elapsed prior attempt does not carry across
processes. If exact native identity/world/seed/dimension/center changed,
refuse until operator explicitly chooses new reviewed profile. No automatic
reopening/reset, no blind copying WAL/LevelDB, no deleting old worlds.
Stage791/793 finite same-world cold positive; long actual native r512 and
strict survival still separate pending gates. Restart may repeat *verification*
rather than terrain generation; do not promise lost-work-free for a crash
beyond actual durable accepted authority/correct rollback proof.

If later user explicitly wants original night window to survive server crash
without another command, that is a **separate** durable scheduler integration.
The existing Python PlanStore has explicit UTC deadline and job/attempt
identity, stop-request and sidecar persistence only (bounded schema owner-only
atomic fsync/no-follow, short update lock). It does not own native process
lifetime, cannot infer loaded Level identity, has no durable DONE cursor or
completion state, and its resume only after old stop/expiry is insufficient
without actual prior process termination/recovery. Must use exclusive
verified server lifetime ownership (process start identity not PID alone),
safe orphan/restart handling, actual native revalidation and owner-side
immutable per-attempt monotonic deadline at earliest of configured bound
and persisted authorized wall deadline (never increase on wall jump/restart;
invalid/reversed clock fail closed). Explicit authorization for auto boot/
restart/retry would be a separate decision; no auto arm from sidecar.
If wall authority/lifetime/close proof missing, refuse and require operator
explicit start. Do NOT ship or wire PlanStore to make current UX one-click.
A persisted stop intent isn't proof of actual native close/drain; no ghost
progress and no new service credentials. First version requires no external
supervisor, file polling loop or clock daemon.

## Disk: 25 GB panel quota is not host free space

Keep identical Stage786 explicit canonical whole quota-root metadata scanner
(no-follow, bounded 500k entries/64 depth/10s cooperative, 30s refresh and
sample age <60s); includes old preserved worlds, jars, java, other tests,
WAL/checkpoints, plugin data and logs, not just target test folder.
Default soft20 decimal GB/reserve2 GB -> new request refusal at used>=18 GB
or physical usable<2 GB. This is intentionally conservative for nominal
25GB, not a hard provider quota or proof of enough capacity; no guarantee
about concurrent growth, open-deleted files, mounts, alternate allocation
accounting, or compaction temporary peak. Runtime scan is not an atomic
quota reading; Java FileStore usable may be physical host. Require actual
whole-panel quota scope and usage/remaining independently observed **and**
a measured worst observed/validated compaction+active work margin before
unattended host night. If reliable fresh panel quota observation unavailable,
only explicitly authorized short finite isolated test under conservative
local verified threshold; no unattended readiness claim or credentials in
plugin. Never delete or overwrite old pnx.time, launchers, other worlds,
archives or logs to fit. No automated radius expansion to hit deadline;
set reviewed radius explicitly from actual prior speed/storage observations.

## Minimum next tests (future, not run)

1. Exact Stage790 donor transform/inverse, unchanged original behavior
   when opt-in off; default start/reload and non-night flow unchanged.
   Positive configured guard/valid deadline with exact approved literal
   loaded world and bounded radius -> one atomic commit, exact state
   descriptor; negative console/player/no perm, wrong/ambiguous name,
   fallback/config override, invalid radius/time, missing guard, online,
   different seed/dimension/spawn/engine/policy, invalid/fatal health, no
   durable identity -> zero mutated fields/tickets/plan/deadline. Initial
   missing sample -> armed-awaiting no native; invalid quota config refuses.
2. Duplicate exact command cannot reset cursor/time/resume manual pause;
   different command, radius/mode/speed/world/reset/reload and legacy
   start while active/draining refuse without state change. Stop invalidates
   unused owner tickets; pending/accepted work completes normally; new
   attempt refused until both pending and native outstanding zero and stale
   probe/owner/lifecycle absent. Manual pause followed by automatic online
   logout does not resume; explicit same active resume doesn't rearm.
3. Producer/owner boundary interleave: join after producer check before
   native entry, unknown/stale quota/clock, level/identity change, stop,
   expiry; unused native slot released exactly once, pending retained
   only if genuinely entered. Join after final check -> accepted drain.
   No fake complete/publication, no blocking scan or altered TPS/cap/lighting.
   Real timer hold and online tests on exact candidate source; disk refusal
   boundary with accepted in-flight work needs actual observation, not
   inferred from separate holds. Genuine maintenance/fatal semantics distinct.
4. Cursor coverage proof for approved finite radii, count successful
   PERSISTED_DONE removal once despite repeated batch probe/TTL/cache,
   manual pause, stale probe or old identity. COMPLETE without persisted
   not counted, old saved recheck not called new generation, current
   pass counter reset on restart but physical data unchanged; unique
   totals and ETA withheld when uncertain. Actual status reflects typed
   wait reason rather than generic caps overwriting; maintenance status
   unavailable until authoritative new interface.
5. Same-world graceful save/cold restart and controlled crash/recovery
   with no auto-start; explicit same bound command does exact readback,
   no duplicate ACK/rewrites/false cursor progress, old world unchanged.
   Verify original accepted native raw/ACK, projection, physical checkpoint
   + WAL, LevelDB actual presence and recovery. No claim from record-only
   Stage795. Existing strict full native two-client movement/login gate and
   real Nexuz/mobile check remain mandatory separate. New operator feature
   must not interrupt currently running Stage796 or ship before acceptance.
6. Only after full same-scope native evidence plus explicit real host
   approval and panel whole quota proof: bounded finite no-player host
   test, then accepted saved-area two-player mobile, later controlled
   actual overnight evidence with monitor and stop conditions. Previous
   physical gate RED, no overnight host or 24h timer setting treated as
   eight-hour validated behavior.

This document is design only. No source transform, workflow, artifact,
host, server command, actual timer changes or branch publication.
