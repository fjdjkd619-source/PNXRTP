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

The Core overlay patch passes `git apply --check` against the branch's unmodified Core
sources; install/copy lists and the replayed JUnit wrapper include the new marker/test.
Full pinned-source CI replay and paired deployable artifacts are owned by the integrator.
No Nexuz, production world or other worker was accessed in this run.
