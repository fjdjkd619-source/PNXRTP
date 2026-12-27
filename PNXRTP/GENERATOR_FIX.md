# rtpgen 1.5.2: COMPLETE requests and bounded queue

Base: `pnxrtp-1.5.1-chunkguard-fix` / `4d9dc6076c0ed280ddc5cfa45b964ee7e959d8ab`.

## Correctness changes

- Every target receives `Level.requestChunkGenerationToState(x,z,COMPLETE)`. This promotes
  dependency/terrain-only work instead of skipping it. In the pinned runtime, explicit
  COMPLETE drives the headless neighbourhood (`force=true` inside Level).
- `isChunkGenerating` and queue disappearance are no longer used as completion evidence.
  Only a successful, non-null COMPLETE future updates the completed count/index.
- A saved LevelDB VERSION record is only an existence record, not a COMPLETE guarantee.
  Saved coordinates are also verified through the COMPLETE future.
- `generator.max-pending=1` by default; accepted range 1–8. Capacity is checked before
  advancing the cursor and again before calling the core. The limit bounds plugin-owned
  COMPLETE demands, **not** the core's dependency fanout.
- Radius exhaustion waits for every owned future before stopping or rotating named regions.
  The spiral checks its bound before advancing: no extra square ring or missing last corner.
- Futures are polled on the scheduler thread. No async callback mutates plugin/world state.
  Synchronous exceptions, exceptional futures, cancellation and absent results stop safely;
  the failed coordinate is checkpointed for a later manual start, not marked complete.
- Saved progress rewinds to the earliest pending coordinate. Legacy progress has no reliable
  completion evidence: it is replayed from the current region origin once on upgrade.
  Legacy observation counters are reset too. `complete-future-v1` marks the new format;
  the previous eleven lines stay compatible.
- `/rtpgen stop` stops new submissions, not core work. World/region/radius changes and reset
  wait for existing requests; these commands poll completed futures even while stopped.

## Build and tests

No new libraries/test dependencies.

```sh
bash PNXRTP/test-generator.sh
cd PNXRTP && mvn -B -ntp clean package
```

The script compiles the real queue/cursor with `javac --release 21 -Xlint:all -Werror`,
runs executable Java regressions, then seven Python source-integration contracts.
Cases include exact circle/square coverage, radius 100 (120/225 targets), dependency-only
requests, a delayed final future, hard capacity and duplicate suppression, asynchronous/
synchronous failure, cancellation, null results, out-of-order completion and restart checkpoint.

CI builds against the **actual** deployed core artifact, not the incompatible public 3.0.6
release: run `52140570974`, artifact `nexuz-fresh-artifacts`, `pnx/powernukkitx.jar`,
SHA-256 `dab6d7f9f9c7bc152c298a6706bb013d9cf623110bf67b510da108bacc4529cf`.
JDK 25 reads its class files; the plugin still targets Java 21. CI fails closed if this exact
artifact expires or its checksum differs; do not silently substitute a different API.

## Runtime acceptance still required

The jar has not been deployed by this fix task. Nexuz and other agents' stands are untouched.
These regressions prove queue/traversal logic, not Terra terrain, Bedrock rendering,
performance, dependency fanout, or durable LevelDB storage.

On an isolated authorized runtime matching the pinned core:

1. Back up plugin jar and plugin data; install only `PNXRTP-1.5.2.jar`.
2. Select a test world, circle radius 100, speed 1, max-pending 1; start generation.
3. Confirm the upgrade replay warning for old progress. Verify all 120 target coordinates
   reach COMPLETE, not just the first ~10 requests; pending must stay at or below 1.
4. Delay the last request: no radius-finished message or region rotation until it succeeds.
5. Stop mid-request, restart, resume: the pending checkpoint must be revisited.
6. Independently prove saving: at least five target chunks read back and compared after
   server shutdown/restart. COMPLETE future success is **not** a durable-save proof.
7. Check actual Bedrock terrain/structures/biomes separately; unit tests do not replace it.
