# Journal failure lifecycle regression proof

Dependency: PR #7 `d4eb0bef` (`JournalCapacityException`, `requiresMaintenance()`).
Private worker only; no Nexuz access or production changes.

## Cause and behaviour

The dependency scheduler retries missing anchors every 250 ms. After population failed,
its session released the requested-anchor lease. Once Core released the failed demand,
the retry reclaimed it and started generation again. A permanent quota never clears itself.

The first typed fixed-capacity failure, or journal failure requiring maintenance after an
uncertain write, now latches this scheduler/runtime. It fails pending barriers, cancels retries,
rejects new work with the first marker/cause, and emits one scheduler error.
Ordinary pre-write heap/free-space I/O and non-journal generation/save failures remain retryable.
No anchor-complete or applied marker is synthesized. Closing/reopening is the recovery boundary.

`PNXServerWorld` delegates completion ordering to `PlacementScopeLifecycle`:
owner thread first, completed no-op second, strict active-scope LIFO third. This removes
secondary “Placement scopes must close LIFO” from repeated abort/commit after cleanup without
accepting a live out-of-order scope or a cross-thread completion.

## Before / after

Same public-API reproduction, old scheduler at `d4eb0bef` and new scheduler:

```text
Before: AssertionError: permanent quota failure kept retrying: before=8 after=35
After:  JournalRetryStormProof: PASS requests=8
```

The quota fixture changes only test event counters, restores them on exit, and never
disables production quotas or fakes completion.

Targeted proof (Java 21, `-Xlint:all -Werror`):

```text
LevelLifecycleHooksTest: PASS
PnxLevelExecutorLifecycleTest: PASS
PnxGenerationJournalRuntimeLifecycleTest: PASS
Stage56JournalFailureLifecycleTest: PASS
PlacementScopeLifecycleTest: PASS
```

Real `PNXServerWorld` and `PnxCrossChunkFinalizer` bindings also compiled against trusted
Core/Terra/adapter artifacts on Java 25 with `-Xlint:all,-processing -Werror`.
The compiler's only terminal output was the JDK warning about Lombok's deprecated Unsafe access.

Worker tests use an isolated mount namespace with a synthetic finite cgroup-v2 fixture:
memory.max=8GiB, memory.current=3GiB. The worker does not expose usable host cgroup accounting.
This is not a live-server or performance claim.

Core's handling of externally repeated generation requests is a separate follow-up commit:
this adapter change stops scheduler-generated retry storms but alone cannot suppress
every Core error emitted for requests from external plugins.

## Full suite limitation at dependency d4eb0bef

The full standalone suite was run with Java 25 and the trusted Core/Terra classpath.
It reached the new lifecycle test and the journal paging tests successfully, but stopped at
the unchanged `PlacementJournalCompactionTest.corruptFirstShard`: its old fixture tried to
walk `world.wal.indexes/targets`, which no longer exists after the dependency's paged target
index change. This failure was handed to the journal owner; this commit does not change
journal/index code or that fixture. Targeted lifecycle tests and real binding compilation pass.

## Core follow-up: permanent failure is scoped to one manager/Level lifetime

`PermanentGenerationException` is an explicit, opt-in Core marker. The adapter's typed
`JournalFailureException` extends it. The actual `ChunkGenerationManager` finds only this
marker in the cause chain; ordinary I/O and old-adapter failures are not globally latched.
The first permanent failure:

- fails outstanding demand futures with the first marker/cause;
- clears pending requests and rejects new demands/view refill/synchronous terrain work;
- lets already-running/suspended task ownership drain, rolling failures back to stable states;
- logs the first Core cause once, counts repeat failures/rejections without new stack traces.

There is no static cross-world latch. A new manager on reopen starts clean.
The additive `Level.haltChunkGeneration` bridge also covers late post-generation
journal-acknowledgement failure, whose exception no longer returns through a generation task.
That bridge is called from the finalizer outside scheduler/runtime monitors.

Compatibility: **old adapter + new Core remains supported** (ordinary failures are retryable).
The new adapter requires the paired Core marker/API; do not deploy it against the old Core.
No DONE/anchor-complete/applied marker is fabricated, and admission guards remain intact.

### Core proof

```text
PermanentGenerationFailureTest: PASS
BoundedGenerationDemandTest: PASS
PnxGenerationJournalRuntime Java 21 contract compile: PASS
```

The real manager regression drives two suspended tasks, injects a permanent wrapped
failure, checks both futures fail, then completes the second task successfully and verifies
it cannot publish completion. It rejects 500 further requests and 500 views with no rerun,
retains the first cause, counts at least 1000 repeats, and releases all ownership.
It also checks a neighbouring manager, a new manager on the same Level object, the explicit
late-persistence Level bridge, close/drain, and successful retry after ordinary pre-WAL I/O.
The output contains exactly two permanent error lines for two explicitly failed fixtures,
not 1000 repeated stack traces.

Actual Core `Level`, manager and marker compiled against the trusted Core artifact on
Java 25. Existing, unchanged `Level` warnings required excluding `deprecation`, `rawtypes`,
`lossy-conversions`, and `this-escape` (plus annotation-processor lint) from `-Xlint:all -Werror`.
The new manager/marker tests independently compile with all lint except processor lint.
Actual adapter/world/runtime/finalizer bindings compile with all lint except processor and
existing removal warnings from legacy `ChunkState` calls. These exclusions do not edit source.

The first Core overlay patch passed only against the branch's unmodified Core sources;
that was insufficient: the actual pinned pipeline has important source differences.
The final corrected patch and actual relevant-file replay proof are described below.
Install/copy lists and the replayed JUnit wrapper include the new marker/test.
Full all-files pinned-source CI replay and paired deployable artifacts are owned by the integrator.
No Nexuz, production world or other worker was accessed in this run.

## Final combined source proof

- Full standalone suite after dependency `e5979a5b`: **exit 0, 61 PASS lines**.
  This resolves the earlier corruption-fixture failure described above.
- Java 21 runtime contracts: all three PASS.
- Real native-binding `PNXServerWorldScopeProof`: **PASS**. This invokes the real private
  `scopeFor` via a test-only reflected transaction, verifies a completed nested child can
  be aborted/committed/closed while its parent or a fresh root is active, rejects live
  out-of-order and wrong-thread completion, and injects real typed WAL event quota into a
  root commit. Cleanup keeps the original cause with **zero suppressed exceptions**,
  releases the thread-local root guard, and never publishes the rejected placement or DONE.
- Same real world proof against the old class at dependency `d4eb0bef` fails as expected:

```text
IllegalStateException: Placement scopes must close LIFO
  at PNXServerWorld$1.ensureOwner
  at PNXServerWorld$1.abort
  at PNXServerWorldScopeProof.main  # completed child while parent is active
```

### Correct pinned Core replay

Replayed only the two relevant files (`Level`, `ChunkGenerationManager`) from pinned
`94366754702c88cdeea4a2f6316a6785c1099251` through the actual standalone patch order:
11, 51, 52, 53, 53b, 53d, 53e, 46, 47, 56, 53f, then corrected 64.
The root-only version of patch64 did not apply. It was regenerated as a semantic-only
diff against the actual replayed files, **not** by copying the root over them.
In particular it preserves the pinned pipeline's server-stop refill guards, the
three-argument request overload and enum-keyed state-future map.

The existing Stage48 `LevelLifecycleHooks.fire(this)` injection was then applied exactly
as the script does after patch64. Both actual final-pair main regressions pass:

```text
PermanentGenerationFailureTest: PASS
BoundedGenerationDemandTest: PASS
```

Post64 script audit: the rest of Stage48 changes Core `Server`/`Player` and installs
the Level close bridge; Stage55's remaining patches target Terra only. No further change
to the manager or Level was omitted from the two-file export.

The integrator received actual before/after sources, corrected patch, and raw proof logs
in `history-fix/core-replayed/` on the shared workspace. These sources preserve regional
surface and stop-refill changes absent from the branch root. Root files are not a safe
whole-class overlay substitute. This is relevant-file replay, **not** a full all-repository
Gradle build or proof that every baseline artifact class matches all replayed sources.
The paired deployable artifact build and SHA256 evidence remain the integrator's step.
