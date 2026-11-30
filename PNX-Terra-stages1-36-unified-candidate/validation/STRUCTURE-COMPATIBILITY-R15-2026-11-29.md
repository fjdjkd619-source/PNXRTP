# R15 structure coverage and compatibility audit — 2026-11-29

## Pinned inputs

| Component | Pinned source |
|---|---|
| PowerNukkitX | `PowerNukkitX/PowerNukkitX@c57499365737654eca32df008751ef6bca5af142` |
| Terra 6.6.1 | `PolyhedralDev/Terra@016961c19c41c2501737599175937ae40699beb1` |
| Overworld ConfigPack | `PolyhedralDev/TerraOverworldConfig@445848bc9f9f28fab1d760f01f9a552d93944681` |
| Adapter | `PowerNukkitX-Bundle/PNX-Terra@74318b4a1eae95322550f12d5eb8a76d92a93731` |

The current workflow pins the TerraOverworldConfig commit above. It does not check out a separate Origen/Origins plugin artifact or version; `OrigenBoundsCatalog` is the adapter's generated bounds catalog for the `overworld` pack.

**Scope clarification:** the 231-root count below is the pre-fantasy-overlay R4 inventory. The current fantasy overlay adds thirteen distinct feature/structure roots and twelve biome definitions. A fresh post-overlay inventory has not yet been run (by design, while builds/tests are deferred), so do not present 231 as the final post-overlay root count; the exact merged count and block-state deltas remain pending the Stage 50 inventory job.

## Inventory and coverage

The earlier 228-root count belongs to the previous catalog-generation pass. The latest R15 inventory, after applying the current R4 overlay to the pinned ConfigPack, reports **231 unique feature roots**. The current CI inventory is the source of truth for this build.

- 296 TerraScript files.
- 28 YAML structure definitions.
- 342 feature YAML files.
- 231 unique feature roots.
- 0 unmatched feature roots.
- 0 unresolved feature YAML files.
- 0 duplicate TerraScript IDs.
- 44 roots have static interval-proof profiles.
- 187 roots receive finite runtime-bounded profiles.
- 0 inventory roots are assigned the deny-all profile.

All 231 inventory root IDs are emitted into `OrigenBoundsCatalog`. Unknown IDs outside the pinned inventory remain deny-all.

## Runtime-bounded admission policy

The 187 roots without a complete static proof are no longer silently omitted. Each receives a `RUNTIME_BOUNDED_FALLBACK` profile enforced by the shared `PlacementRuntimeGuard` across the root and all nested structure calls:

- Write envelope: ±256 blocks on X, Y and Z relative to the root origin.
- Read envelope: ±257 on X/Z and ±258 on Y.
- Maximum block writes: 2,000,000.
- Maximum block reads: 2,000,000.
- Maximum entity spawns: 128.
- Nested structure calls use the same root guard and are admitted through the explicit wildcard dependency only for these runtime-bounded profiles.

Any out-of-envelope access, unloaded-chunk read, or exhausted operation budget fails the placement transaction. This makes every inventory root eligible to attempt placement without granting an unbounded write/read scope. It is **not** equivalent to a static proof that every structure will successfully place: a structure exceeding these limits is safely rejected at runtime.

## Static block compatibility against pinned PNX

The latest CI inventory reports:

- 489 static block-state literals.
- 0 missing PNX block identifiers.
- 0 unmatched static property variants.
- 12 dynamic block-state expressions, which cannot be fully certified from literals alone.
- 107 scripts with dynamic nested-target behavior; these use the shared runtime guard when their root profile is not statically provable.

The dynamic expressions and runtime behavior remain acceptance items; they are not counted as statically proven.

## Acceptance boundary

The Stage 50 suite checks inventory completeness, generated catalog coverage, the nine R4 fantasy roots' static bounds, PNX block-state matching, and the Java 21 contract suites. The full headless PNX-Terra smoke must still confirm that the pinned Terra runtime loads the ConfigPack and executes the generation pipeline.

A small spawn-area smoke cannot prove that every rare structure was physically placed. Full structure-by-structure placement validation requires deterministic fixture placements or a dedicated world-sampling run, plus save/restart checks for any block entities and cross-chunk structures.
