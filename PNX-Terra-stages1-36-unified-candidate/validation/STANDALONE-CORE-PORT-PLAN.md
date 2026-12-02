# Standalone PNX → Terra integration port plan

Date: 2026-12-02
Target branch: `pnx-terra-standalone-integration`
Standalone base: `94366754702c88cdeea4a2f6316a6785c1099251`
R16 source: `b2a0b05aba07e1a467d41e6ab6782edcef14bbc0`

## Rules

- Keep `R16` and `pnx-core-standalone` unchanged.
- The standalone PNX implementation is the base. Do not replace it with old R16-era PNX files.
- Port required behavior, not old source snapshots. Reconcile each feature with the current architecture and add regression coverage.
- No production server launch, world opening, deployment, or artifact installation during this phase.
- Stage 49 remains frozen in content scope: compatibility/optimization only; no new structures, biomes, or roots.

## Architecture finding

The standalone core has moved beyond the PNX 3.0.6 API surface targeted by the R16 patch series. In particular, chunk generation is now coordinated by:

- `ChunkGenerationManager`
- `ChunkGenerationTask`
- `ChunkGenerationState`
- `ChunkGenerationDependency`

The generation manager owns bounded in-flight scheduling, generation demands, state transitions, and dependency driving. The old Stage 7/18 patches target the previous `Level.chunkGenerationQueue` and old `Generator.asyncGenerate` pipeline. They must not be copied mechanically. The port should expose the required intermediate-stage request through the new manager/task model, retaining its queue ownership and dependency semantics.

## Required Core capabilities to port/adapt

| Capability from R16 | Standalone status | Port direction |
|---|---|---|
| Async generation-stage completion/failure contract | Old API shape absent | Extend current generator task/stage execution with explicit completion/failure propagation |
| Request chunk through an intermediate generation stage | Old `Level.generateChunkToStage` absent | Add state-targeted request to `ChunkGenerationManager`, backed by current task/state model |
| Durable chunk write before journal acknowledgement | R16 adds `LevelDBStorage.writeChunkDurable` | Add sync LevelDB write boundary and test ordering against journal acknowledgement |
| BlockEntity spawner Delay persistence | Standalone already reads/writes `TAG_DELAY` | Verify current serialization; do not reapply old patch blindly |
| Deferred entity construction/rollback/activation | Old R16 entity hooks absent | Adapt to current Entity + Chunk ownership and Level scheduler; preserve UUID replay and no-tick-before-save |
| Generation-state entity queries | Old R16 accessors absent | Add minimal package/public API only if adapter needs it |
| Layer-aware BlockManager read | R16 patch absent on standalone | Check existing layer support and add only if missing |
| Physics execution hook | R16 patch adds old PNX-level adapter class | Integrate with current physics/tick pipeline; retain fail-closed behavior until validated |
| Level close lifecycle hook | R16 Stage 48 uses old Level.close hook | Integrate with current Level/provider shutdown sequence |

## Confirmed observations

- The standalone `Level` owns a `ChunkGenerationManager`; the old R16 `chunkGenerationQueue` implementation is not present.
- The standalone `Generator` exposes named stages through `runGenerationTask(IChunk, ChunkGenerationTask)`.
- The standalone `ChunkGenerationManager` has state-based task scheduling and neighbour dependency handling.
- Standalone `BlockEntityMobSpawner` already reads `TAG_DELAY` from NBT with a default and its current serializer must be checked before modifying.
- Standalone `LevelDBStorage` is the authoritative LevelDB persistence boundary.
- The standalone entity implementation and chunk entity ownership are materially different from the R16-era source targeted by Stage 35/36 patches.

## Port order

1. **Compatibility inventory:** map every R16 adapter call to a current standalone API or a required Core addition.
2. **Generation lifecycle:** implement intermediate-state requests through `ChunkGenerationManager`; add single-chunk and neighbour-dependency regression tests.
3. **Durable storage:** add an explicit synchronous write method and test write-before-WAL-ack ordering.
4. **Block entities:** verify existing spawner persistence, then port transactional detached BlockEntity capture/finalization.
5. **Entities:** implement deferred construction, chunk save-set registration, post-save activation, rollback and UUID idempotency.
6. **Physics and block layers:** adapt only after generation/entity contracts compile.
7. **Adapter integration:** port the R16 adapter overlay against the new APIs, then compile Terra + PNX-Terra + candidate plugin.
8. **Validation:** Java/Gradle build, unit/regression suites, API contract tests, JAR inspection. No live server tests in this phase.

## Acceptance gates

- `CORE_PATCH_COMPATIBILITY`: all required core behavior implemented against standalone source.
- `CORE_BUILD_PASSED`: full standalone Gradle build passes on the selected toolchain.
- `CORE_TESTS_PASSED`: required regressions pass.
- `ADAPTER_COMPILE_PASSED`: Terra adapter compiles against the candidate Core.
- `INTEGRATION_PACKAGE_PASSED`: candidate artifacts package and API/linkage checks pass.
- Runtime verification and certification are explicitly out of scope until the user separately authorizes a server test.

No gate is considered passed merely because a patch parses or a source file exists.
