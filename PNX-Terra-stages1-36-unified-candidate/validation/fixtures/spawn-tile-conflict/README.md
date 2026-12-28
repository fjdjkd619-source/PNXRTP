# Spawn actor conflict: native trace and generation-only candidate

## Recorded failure and limits

The first native bounds-enabled run stopped before target finalization:
`Existing tile incompatible with winning base at 32,68,41`. Another failure was
at `-32,69,47`. The actual in-memory actor class/NBT was not captured and did
not survive the clean stop. Do not call a reconstructed journal payload its
actual runtime NBT.

The saved primary stream contained 445,553 CRC-valid frames, no checkpoint.
The selected records in `closed-primary-point-records.tsv` establish:

| Record | Root | Point | Committed state / intent |
|---|---|---|---|
| 2395 / `2cc2e5ed…` | AZALEA_TREE_MIX / azalea_tree_procedural, anchor 2,2 | 32,68,41 | bee_nest + Beehive payload, 2 bees |
| 876 / `5c7ca789…` | same feature, anchor −2,2 | −32,69,47 | bee_nest + Beehive payload, 2 bees |
| 8338 / `0f32c6a1…` | FANTASY_SPAWN_VILLAGE, anchor 0,0 | both points | AIR, winning base; no winning actor |

The official `PlacementProjection.resolve/resolveBlockEntities` reproduces
those winners. Coupled losing actor intents are correctly excluded: the
arbitrator is not the place to delete actors or relax preflight.

## Source cause reproduced separately

At the end of all feature stages, `PNXServerWorld.apply` passed anchor-local
non-bed holders into `BlockManager.applySubChunkUpdate`. That native method
calls `holder.getOrCreateBlockEntity()` **before cross-anchor winner selection**.
Only beds were deferred. A losing bee nest could therefore create a live actor
that the later correct AIR projection refuses to overwrite.

The candidate changes generation staging, not arbitration or tile deletion:

* Defer **all** journaled layer-zero holders, not only beds, until the winning
  base and actor intents are applied together.
* Also defer an early inert write if an actor already occupies that cell.
  `BlockManager` must not close/invalidate that foreign actor before preflight.
  Only pending cache entries are removed; no live block/actor/NBT is mutated.
* Capture default intents for anchor-local non-bed holders as well as other
  holders. Existing explicit authored payloads take precedence unchanged.
  The previous native default factory also started from an empty compound;
  its constructor remains responsible for native defaults.
* Keep base/actor winner selection, foreign-tile rejection, quotas, heap
  admission, guards, strict placement-scope lifecycle and witnesses unchanged.
* Add bounded diagnostic fields to the existing refusal: tile class/type,
  durable intent hash, current/winning base and winning placement identity.
  No arbitrary NBT text is logged.

Actual native actor identity still needs a fresh diagnostic control. These
committed records plus native-class regressions are not claimed as that capture.

## Reproduce the candidate

This branch is layered on PR #7 source `10f5624d` to preserve strict scopes and
contains the two audited profiles from PR #8. Neither dependency branch was
modified. Do not replace `PNXServerWorld` with a pre-strict-scope class.

Use JDK 25, compiling the adapter for Java 21 with `-g -parameters`.
The builder pins the **unmodified GREEN CI run 52201134071** artifacts:

* adapter: `9540bb4567c61ae1346a189da3b9aae953f79c6367cb0d0cc71739ea10ac90ff`
* core: `223f6ecbc18aec985d68cc7f2768dcb26fa3d1f41cb1b23ca18f589cc8c430c8`

```sh
export LOMBOK_JAR=/absolute/path/to/lombok-1.18.42.jar
bash validation/build-spawn-tile-overlay.sh \
  /absolute/path/to/CI-adapter.jar /absolute/path/to/CI-core.jar /tmp/spawn-tile
```

It produces an eight-class ZIP: the complete six-class `PNXServerWorld` nest,
`PnxChunkHandle.class` diagnostics and `OrigenBoundsCatalog.class` profiles.
No core, journal, heap guard or scope-lifecycle class is replaced. It also
produces a one-class diagnostic-only ZIP. The latter does **not** fix generation
and does not include the required bounds profile.

`provenance.json` records exact input/output class digests, compiler flags, source
HEAD/dirty state and two-profile catalog delta. Public APIs and the world-adapter
nest shape are compared; 371 other bounds profiles and fallback/reach stay equal.
The builder does not touch any runtime JAR or world.

## Regression proof

Executable validation sources:

* `ProjectionConflictDiagnosticsTest`: real native class/codec with an inert
  chunk double. Refusal precedes all writes; foreign NBT and actor stay intact.
  The base fails for missing diagnostic fields, not for accepting a mutation.
* `NativeAnchorTileStagingProof`: old base fails on a non-bed holder reaching
  early native application; candidate defers holders, preserves independent
  layers, protects a pre-existing foreign actor and preserves explicit NBT.
* `SpawnBeeNestConflictTraceTest`: reads the actual selected committed records,
  verifies their placement identities/NBT and unchanged AIR/no-actor winners;
  neither losing native nest reaches early holder creation.
* Existing `NativeStagedTileWitness`, `BlockEntityProjectionOwnershipTest`,
  `SpawnVillageBoundsProfileTest`, `PlacementScopeLifecycleTest` and
  **actual** `PNXServerWorldScopeProof` were repeated against the applied
  CI-v3 candidate JAR.

The eight packaged proofs use Java 25. `PNXServerWorldScopeProof` additionally
uses Mockito 5.20.0, byte-buddy/agent 1.17.7 and Objenesis 3.3.
Functional journal tests ran in an isolated mount namespace with a finite
synthetic cgroup fixture (8 GiB maximum / 3 GiB current); the production
`JournalHeapBudget` class was not changed. This is functional testing, not
real memory/performance acceptance.

## Fresh bench acceptance, owned by the bench operator

Keep failed worlds as negative controls. Do not delete foreign actors or their
NBT, change witness expectations, weaken any guard or deploy to Nexuz.

1. On a fresh isolated world using the same seed and pack, the diagnostic-only
   control can capture actual actor identity at the original failure while
   preserving the old refusal and old generation behavior.
2. Apply the candidate to another fresh world based on the pinned CI pair,
   preserving the bench-specific environment adapter. Verify the exact
   eight-entry delta and unchanged core/heap/journal entries.
3. Require 14 stages, 49 requested COMPLETE/DONE targets, correct finalization,
   all 1,092 unchanged witnesses and no tile/bounds/budget/admission failures.
4. Save/stop/restart/reload, compare canonical data and inspect the actual map.
   Only a real Bedrock client can establish in-game acceptance.
