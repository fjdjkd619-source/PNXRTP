# PNXRTP standalone PowerNukkitX core worklog

## Source baseline

- Upstream repository: https://github.com/PowerNukkitX/PowerNukkitX
- Upstream branch: `beta`
- Imported upstream commit: `7e92d94b01bd75fe0e8741f73fcaf05b924e8233`
- Imported upstream tree: `6e200290956a8afb9bf30491fb680b3d55555068`
- Destination branch: `pnx-core-standalone`
- This is a source-tree snapshot, not an imported copy of the upstream Git commit history.
- Upstream CI workflow files are retained under `upstream-ci/workflows/` instead of `.github/workflows/`; runtime source files were not intentionally changed during import.

## Changes made

### Pathfinding and movement

- Corrected A* node ordering to use overflow-safe cost comparison.
- Fixed decrease-key handling: nodes are removed from and reinserted into the priority queue after their F score changes.
- Made route tasks finish even when a search fails or throws, and stopped publishing stale routes after unsuccessful searches.
- Serialized access to the mutable route finder and ignored results when the entity's current target no longer matches the searched target.
- Added retry behavior after failed route searches.
- Fixed workstation movement target calculation when a villager is already at or very near its job site, avoiding non-finite movement vectors.

### Villagers and trading

- Restored the villager profession before applying profession-dependent defaults.
- Rebuilt trade offers after profession, trade seed and clothing have been restored from NBT.
- Cleared obsolete recipe IDs when changing professions and prevented unemployed/nitwit villagers from receiving trade offers.
- Corrected persistence and metadata synchronization for trade experience, trade tier and maximum trade tier.
- Fixed the second ingredient count in two-input trade recipes.
- Limited willing-villager pairing to unpaired villagers in the same village and within 16 blocks.
- Fixed the gossip behavior tick counter and stopped work behavior when its workstation is lost.

### Build correction

- Fixed the profession-registry initialization task to use the executor supplied to the registry initialization method.

## Regression tests added

- `SimpleFlatAStarRouteFinderTest`
- `RouteFindingTaskTest`
- `TradeRecipeBuildUtilsTest`
- `EntityVillagerV2RegressionTest`

## Verification

- Build configuration declares Java 25 source/target compatibility and a Java 25 toolchain; use Java 25 for reproducible builds and runtime deployment.
- Earlier successful Actions run: https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46783032601 (source HEAD `1e78a701b46212ff24806203d058aba2c9826a8f`, before the current performance changes).
- Earlier test report: 1,412 tests completed; all passed.
- The first new Java 25 CI attempts exposed that the imported snapshot lacked `gradle-wrapper.jar`; restored the official wrapper binary from upstream (SHA `51cbd2a6f8121b2ce12daf979b128058fb9672ee`). Those attempts failed before Gradle could start; a fresh build is pending with the wrapper restored.
- No live-server/runtime smoke test or BDS parity certification has been performed yet.

## Small-host performance profile (2 vCPU / 4 GiB RAM, two nearby players)

### Findings

- The default server view distance was 8 chunks; this exposes a 17×17 chunk square per player before overlap is considered.
- The default per-player chunk load budget was 32 chunks per tick, allowing large chunk-generation and packet bursts while exploring.
- The automatic async scheduler worker count fell back to at least 4 even on a 2-vCPU host.
- The async task pool used a `SynchronousQueue` with `Integer.MAX_VALUE` maximum threads, allowing concurrent async submissions to create a large number of threads.
- Compute, pathfinding, chunk I/O, level workers and plugin async tasks used separate pools, competing for the same small CPU allocation.

### Implemented changes

- `AsyncPool` has a fixed worker count and a bounded queue (256 tasks per worker, minimum 256). Saturated submissions are rejected explicitly; the scheduler defers scheduled tasks to a later heartbeat rather than running plugin code on the submitting/tick thread.
- Automatic plugin async workers now default to half the detected processors, with a minimum of one.
- Shared-mode compute/pathfinding pools reserve one detected processor for the server tick and network work.
- Automatic chunk I/O worker count now uses half the detected processors, with a minimum of one.
- Automatic level worker count reserves one processor in shared-level mode; explicit level-thread mode retains at least two workers.
- Default view distance reduced from 8 to 6 chunks to reduce the default visible chunk area by about 41%.
- Default maximum chunk loads per player tick reduced from 32 to 12 to smooth generation and network bursts.
- Added `AsyncPoolTest` to verify that a one-worker pool does not exceed its configured concurrency and retains a bounded queue.
- Added `ServerSchedulerBackpressureTest` to verify that a one-shot async task is retained and retried on a later heartbeat when the worker queue is full.
- Kept chunk tick radius at 4 and did not disable mob AI, random block ticks, redstone, or other gameplay systems.

### Deployment note

These are source defaults. Existing `pnx.yml` values may override them after installation; inspect the generated/current configuration and set the matching keys deliberately. Actual performance improvement must be measured on the target server with two players online; no runtime claim is made until that test is completed.

## Latest CI and overload regression coverage

- Added `.github/workflows/pnx-core-standalone-ci.yml`: pushes to this branch run a clean Java 25 Gradle build and the complete test suite, then publish the runnable server JAR and test/coverage reports as Actions artifacts.
- Expanded `AsyncPoolTest` with a saturation test: it fills the bounded 256-task queue, verifies that overflow is rejected without running on the submitting thread or expanding the queue, and confirms queued tasks still complete.
- Backpressure policy: the pool uses `AbortPolicy`, so saturation never runs overflow work on the submitting thread and never creates emergency threads. `ServerScheduler.runTasks()` catches saturation rejection and moves the original task handler to the next heartbeat, preserving one-shot delivery and retrying repeating tasks without a separate deferred-task queue. A warning is emitted once per task while it remains deferred. Direct users of the executor (including CompletableFuture submissions) receive explicit rejection and must handle it.
- A fresh build on the latest source is pending. No new build/test pass is claimed until the Actions run completes.

## Async saturation follow-up

- Replaced caller-runs with explicit `AbortPolicy` rejection. This prevents plugin work and arbitrary CompletableFuture continuations from executing synchronously on the server tick or another submitter when the pool is saturated.
- `ServerScheduler.runTasks()` now catches rejected submissions, preserves the original `TaskHandler`, and retries it on the next heartbeat. This applies to one-shot and repeating scheduled tasks; shutdown rejection is not retried.
- Added per-task warning suppression while a handler remains deferred, avoiding a log flood during sustained saturation.
- Follow-up scheduler audit found that a repeating task rejected under saturation was being retried every tick rather than at its configured period. Retries now preserve the period; one-shot tasks retry on the next heartbeat. `cancelAllTasks()` also clears pending and deferred-handler bookkeeping so cancelled work is not retained in scheduler queues. Added regression tests for both behaviors.
- Scheduler lifecycle audit: task registration is now serialized with shutdown, and attempts to register work after `close()` fail explicitly with `RejectedExecutionException`. Closing a scheduler clears queued/pending handlers and invokes their cancellation callbacks before waiting for in-flight asynchronous work. `cancelAllTasks()` snapshots and clears internal queues under the lifecycle lock, then invokes user cancellation callbacks outside the lock to avoid running plugin code while holding scheduler lifecycle synchronization. Regression coverage verifies queued-task cancellation and rejection of post-close registration.
- Server shutdown audit found that the server-owned shared `ServerScheduler` pool was cancelled but never closed. Level schedulers borrow this pool, so shutdown now closes it only after all levels have been unloaded, preventing premature shutdown while a level still depends on it and releasing the shared worker threads before the remaining server executors are torn down.
- Plugin-wide cancellation now atomically removes each matching handler from `taskMap` and clears its deferred-saturation marker before invoking `onCancel()`. This avoids retaining far-future cancelled plugin tasks in the registration map and prevents a later heartbeat from being the only cleanup point. The legacy behavior that also cancels plugin-less tasks from this API is preserved. A regression test verifies that plugin cancellation immediately removes the task registration and invokes the cancellation callback once.
- Additional task-handler audit: asynchronous `Task` callbacks were bypassing `TaskHandler.run(currentTick)`, so their `onRun(int)` could observe a stale tick value. Async scheduled dispatch now runs through the handler and preserves the scheduled tick. Cancellation is now visible across threads and synchronized so concurrent cancellation invokes `onCancel()` at most once; the cancelled state is set before invoking the callback. `cancelTask(int)` now removes the handler atomically instead of racing between `containsKey` and `remove`. Added regression tests for tick metadata and concurrent direct/scheduler cancellation.
- Added regression coverage proving that a saturated pool rejects overflow without running it on the submitter and that the scheduler later executes a deferred one-shot task on a worker thread.
- Added a direct `ServerScheduler.supplyAsync()` saturation regression test: executor rejection is surfaced to the caller and the scheduler's in-flight counter is returned to zero, avoiding a shutdown/drain wait leak.
- Direct executor clients that bypass `ServerScheduler` must handle `RejectedExecutionException`; they are not silently run or discarded. This is intentional explicit backpressure.
- Verification status for this follow-up: source and test files are committed, but the latest HEAD has no reported commit status checks available through the repository integration. Do not treat the new regression tests or full build as passed until a Java 25 Actions run reports success.

## Isolation

- The existing generator project and its `main` branch were not modified.
- All PowerNukkitX source changes in this worklog are confined to `pnx-core-standalone`.
- Scheduler completion semantics audit found that `runTasks()` called `TaskHandler.cancel()` when a one-shot task completed normally, which incorrectly invoked `Task.onCancel()` after successful execution. Natural completion now removes the registration without invoking cancellation callbacks; regression tests cover both synchronous and asynchronous one-shot `Task` execution.


## Tick-counter rollover follow-up

- Fixed normal heartbeat catch-up so it advances and processes each individual tick instead of repeatedly targeting only the final tick.
- Replaced the signed-order loop termination with an equality-terminated iteration guarded against a no-op heartbeat. This preserves task execution when the signed 32-bit tick counter wraps from `Integer.MAX_VALUE` to `Integer.MIN_VALUE`.
- Added a regression test with three delayed tasks due on consecutive ticks across the rollover boundary, exercising the normal catch-up path with multiple timing-queue entries.
- The change and test are committed; Java 25 CI has not yet been confirmed for this HEAD.


## CI workflow consolidation

- Found two push-triggered Java 25 workflows running the same full Gradle build for every commit on `pnx-core-standalone`, with separate concurrency groups. This duplicated CI load and could make the branch wait for two identical builds.
- Consolidated validation into `.github/workflows/pnx-core-standalone-ci.yml`, retaining push and manual dispatch and adding pull-request validation against this branch.
- Removed the redundant `.github/workflows/pnx-core-ci.yml`. The retained workflow verifies the wrapper, runs `clean build`, uploads the server JAR, and preserves test/coverage reports.
- The consolidated workflow must complete successfully on the resulting HEAD before the build or test status is marked passed.


## Follow-up finding: level provider versus asynchronous chunk I/O

- Audited `Level.getChunkAsync(int, int, boolean)` and the level unload path.
- Chunk reads are submitted to the server-wide `chunkIoExecutor`. The non-creating path is deduplicated in `pendingChunkLoads`; the `create=true` path uses `CompletableFuture.supplyAsync` directly and is not represented in that map.
- `Level.remove()` currently waits for the level scheduler's tracked asynchronous tasks before closing the provider, but it does not wait for outstanding chunk-I/O operations. A chunk-I/O worker can therefore still be inside `loadChunkOffThread()` / provider access while unload closes the provider.
- The chunk-I/O executor is also configured with an unbounded `LinkedBlockingQueue`; this remains a possible queue-growth risk during sustained exploration.
- No speculative executor or lifecycle change was made in this audit pass. A safe correction needs to track both creating and non-creating chunk-I/O submissions, stop accepting new work once the level enters closing, and drain or safely defer provider closure before autosave/close. The creating path and save-helper submissions must remain covered.
- Status: confirmed source-level lifecycle risk; fix and regression coverage pending. No runtime failure has been claimed.


## Chunk I/O provider-lifecycle correction

- Added package-private `ChunkIoTaskTracker` with an atomic submission gate, in-flight accounting, rejection rollback, and timed drain support.
- Routed both `getChunkAsync(..., create=true)` and the deduplicated non-creating path through the tracker. Both paths now complete their returned futures exceptionally if the level is closing or the shared executor rejects the submission.
- `Level.close()` and `Level.remove()` stop new chunk-I/O submissions before teardown. The remove path closes the scheduler, waits for scheduler work and then waits up to 30 seconds for tracked chunk-I/O operations before autosave/provider closure.
- If either drain does not complete, the provider is deliberately left open and a specific error is logged rather than closing storage underneath a worker. Autosave now happens only after both relevant asynchronous-work drains.
- Added `ChunkIoTaskTrackerTest` covering drain, close-gate rejection, executor rejection accounting, and waiter notification.
- The unbounded shared executor queue is not changed in this patch: bounded-queue backpressure requires a separate audit of every executor consumer and their retry/error semantics.
- Status: implementation and regression tests committed; Java 25 CI for the resulting HEAD is pending. This is source-level lifecycle hardening, not runtime verification.


## Standalone core verification and villager NBT compatibility

- Commit `f491f62db8ef9f1f166f5aa801d016d6330d3d9c` corrected the checked-exception declaration in `ChunkIoTaskTrackerTest`.
- Java 25 workflow run `46855873680` completed successfully: clean build, full Gradle regression suite, runnable server JAR upload, and test/coverage report upload all succeeded. This verifies build and automated tests only; it is not a live Bedrock runtime certification.
- The resulting runnable server JAR artifact is published as `powernukkitx-standalone-java25`; test and coverage reports are published as `pnx-core-test-reports`.
- A villager persistence mismatch was found: `saveNBT()` writes the legacy `isTrade` flag while `initEntity()` previously restored only `canTrade`. Old saves with `isTrade=false` could therefore fall back to the employed-profession default and incorrectly enable trading.
- Fixed loading to prefer `canTrade` when present and otherwise restore `isTrade`; added a regression test that removes the newer key and verifies the legacy false value survives loading.
- Commits `3083d325bd77fe3a91b0b8391a2a455d934c36c7` and `bd14435ceed87bb0a692d5a7ac278a546ae4c03d` contain the implementation and regression test. CI for this new HEAD is pending.
- Chunk I/O remains intentionally on an unbounded queue pending a complete consumer/retry audit. The storage-lifecycle tracker is verified by the successful CI above, but queue-growth protection is not implemented.


## Route-search exception regression coverage

- The successful Java 25 report artifact contains 1,430 tests, with 0 failures and 0 skipped.
- The report confirms the route task's existing success/failure tests, the A* decrease-key regression, the legacy villager `isTrade` compatibility test, and all four `ChunkIoTaskTrackerTest` cases passed.
- A focused gap remained: `RouteFindingTask.compute()` marks the task finished in a `finally` block when the route finder throws, but no test directly exercised that exceptional path.
- Added `thrownSearchFinishesTaskWithoutPublishingAStaleRoute()`, using a route finder that throws a controlled `IllegalStateException`. The test verifies the exception remains visible to the task runner, `getFinished()` becomes true, success remains false, and the finish callback is not invoked.
- The change is committed on `pnx-core-standalone`; Java 25 CI for the new HEAD must pass before this additional test is marked verified.
- Chunk I/O queue bounding remains deferred. The audit confirms the shared executor is also used by chunk serialization helpers, so a safe limit must preserve save progress and asynchronous read rejection semantics rather than applying a generic caller-runs policy.


## Farmer crop-target geometry guard

- The farmer crop executor normalized its horizontal approach vector with `1 - 1 / length` without guarding a zero-length vector. When a mature crop and villager share X/Z but differ vertically, this can produce non-finite target coordinates.
- Extracted the crop-target calculation into a package-private helper. For horizontal distances at or below one block, it targets the crop position directly; for larger distances, it retains the existing one-block horizontal approach. This preserves vertical targeting without dividing by zero.
- Added `WorkExecutorTest` coverage for vertically separated, horizontally coincident positions and for the normal one-block approach at larger horizontal distances.
- This is a source-derived numerical defect and a unit-tested correction candidate; runtime reproduction with a live villager has not been performed.
- The route-search exception regression and farmer geometry tests are both on the active standalone branch. CI must complete successfully on the latest HEAD before either is marked build-verified.


## Villager willingness food-consumption correction

- The willingness evaluator requires 12 food points, and `EntityVillagerV2.getFoodPoints()` defines the contributing items as bread (4 points each), carrots, potatoes and beetroot (1 point each).
- The previous `WillingnessExecutor` removed every `ItemFood` stack in the villager inventory after the 12-point threshold was met. This could consume far more food than required and also discard food types that do not contribute to the villager's food-point calculation.
- Changed the executor to consume only enough supported food items to satisfy 12 points, preserving remaining stack counts and unrelated food items.
- Added a regression test with ten bread and twenty carrots. It verifies that only three bread are consumed, all carrots remain, and the villager retains the excess food points.
- This is covered by a new automated regression test; the latest Java 25 CI run must pass before the change is marked build-verified. No Bedrock runtime verification is claimed.


## Verification results for standalone core HEAD 31311930

- GitHub Actions run `46862649344` completed successfully on commit `31311930fab1529f00248d4d407c84d66bde117b` using Java 25.
- `./gradlew clean build --no-daemon --stacktrace` passed; the runnable server JAR and test/coverage report artifacts were uploaded successfully.
- The Gradle HTML report records 1,434 tests, 0 failures and 0 skipped.
- Targeted report inspection confirms: `RouteFindingTaskTest` 3/3 passed (including thrown-search path); `WorkExecutorTest` 2/2 passed; `EntityVillagerV2RegressionTest` 5/5 passed (including bounded willingness food consumption and legacy `isTrade` restoration).
- This is BUILD PASSED and TESTS PASSED for the recorded commit. It is not a Bedrock live-server runtime verification or certification.
- Artifact names: `powernukkitx-standalone-java25` and `pnx-core-test-reports`; both are retained until 2026-12-16.


## Chunk I/O bounded-queue backpressure

- Java 25 CI run `46863404923` completed successfully on the preceding documentation-only HEAD `eda08e69d06c84f22997c81a3429385615d047cf`; clean build, regression suite and artifact uploads all succeeded. This validates that HEAD only, not the queue changes below.
- Replaced the shared chunk I/O executor's unbounded `LinkedBlockingQueue` with an `ArrayBlockingQueue`.
- Queue capacity is bounded to 64 queued operations per worker, with a minimum of 64 and maximum of 4096. This scales with the configured chunk I/O worker count while enforcing a hard upper bound.
- Kept the executor's explicit abort rejection policy. Chunk-load submissions already convert executor rejection into exceptional completion of their returned futures; the tracker rolls back its in-flight count on rejection. No caller-runs policy is used, so storage reads cannot unexpectedly execute on the submitting game thread.
- LevelDB serialization helpers share this executor, but `serializeWithHelpers` already handles helper rejection by stopping further helper submissions and completing serialization on its calling worker. This preserves save completion under queue saturation.
- Added tests for queue-capacity scaling/limits and for bounded-executor overflow rejection, proving overflow work is not run on the submitter and tracker accounting is rolled back.
- Verification status for this change: implementation and regression tests committed; Java 25 CI on the resulting HEAD is pending. No Bedrock live-server runtime verification is claimed.


## Verification: bounded chunk I/O queue

- GitHub Actions run `46864942741` completed successfully on commit `166867f76870bb4e231ef9e00d3496e8f95ef0e9` using Java 25.
- `./gradlew clean build --no-daemon --stacktrace` passed and both the runnable server JAR and test/coverage report artifacts were uploaded.
- The HTML test report records 1,437 tests, 0 failures and 0 skipped (1m28.72s).
- Targeted results: `ChunkIoExecutorConfigurationTest` 2/2 passed; `ChunkIoTaskTrackerTest` 5/5 passed, including bounded-queue overflow rejection without caller-thread execution and in-flight accounting rollback.
- This is BUILD PASSED and TESTS PASSED for the recorded commit. It is not a Bedrock live-server runtime verification or certification.
- The subsequent worklog-only commit is not yet CI-verified.


## Villager bed-ticket coordinate correction

- The villager stores its occupied bed as the foot block, while the village POI registry canonicalizes HOME tickets to the head/pillow block.
- The normal claim and restore paths already used `getBedPoiPosition()`, but `EntityVillagerV2.close()` released the raw stored foot coordinate. That could leave the HOME POI owner count elevated when a villager was removed, preventing later villagers from claiming the bed.
- Updated close cleanup to release the canonical POI coordinate and made the coordinate helper package-visible for regression testing.
- Added a test proving both a foot-part reference and a head-part reference resolve to the same canonical HOME POI coordinate.
- Java 25 CI for this change is pending. No Bedrock live-server runtime verification is claimed.


## Verification: villager bed-ticket coordinate correction

- GitHub Actions run `46865896246` completed successfully on commit `2dab8622a8159b1f3caaa5affeca2f57a75c4b9c` using Java 25.
- `./gradlew clean build --no-daemon --stacktrace` passed; runnable server JAR and test/coverage reports uploaded successfully.
- The HTML report records 1,438 tests, 0 failures and 0 skipped.
- `EntityVillagerV2RegressionTest` passed 6/6, including the new canonical HOME POI coordinate regression; `ChunkIoExecutorConfigurationTest` passed 2/2; `ChunkIoTaskTrackerTest` passed 5/5.
- This is BUILD PASSED and TESTS PASSED for the recorded commit. It is not a Bedrock live-server runtime verification or certification.
- The subsequent worklog-only commit is not yet CI-verified.


## Villager food-sharing correctness

- Audited the food-sharing path used by `GossipExecutor` against the villager's food-point model.
- `shouldShareFood()` counted bread, carrots, beetroot and farmer wheat but omitted potatoes, even though potatoes contribute to the villager's food points. Added potatoes to the same 24-item sharing threshold as carrots and beetroot.
- `GossipExecutor` previously split every occupied inventory stack once a food-sharing condition was met, which could also transfer non-food inventory. It now shares only bread, carrots, potatoes, beetroot and wheat.
- Farmer wheat was previously reduced by half but the dropped stack was still wheat and was reduced by a factor of three. It is now converted into bread at three wheat per bread, and the donor only loses the exact wheat consumed by whole-bread conversions; leftover wheat remains in inventory.
- Added regression tests for the potato threshold, wheat-to-bread conversion, preservation of unconverted wheat, and exclusion of non-food items.
- Java 25 CI for this change is pending. No Bedrock live-server runtime verification is claimed.
