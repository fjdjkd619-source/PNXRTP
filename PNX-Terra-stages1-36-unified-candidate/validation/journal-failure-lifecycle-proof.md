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
