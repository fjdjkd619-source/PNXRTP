# R15 structure coverage and compatibility audit — 2026-11-29

## Pinned inputs

| Component | Pinned source |
|---|---|
| PowerNukkitX | `PowerNukkitX/PowerNukkitX@c57499365737654eca32df008751ef6bca5af142` |
| Terra 6.6.1 | `PolyhedralDev/Terra@016961c19c41c2501737599175937ae40699beb1` |
| Overworld ConfigPack | `PolyhedralDev/TerraOverworldConfig@445848bc9f9f28fab1d760f01f9a552d93944681` |
| PNX-Terra adapter | `PowerNukkitX-Bundle/PNX-Terra@74318b4a1eae95322550f12d5eb8a76d92a93731` |
| Java | 21 |

There is no separate Origins/Origen plugin dependency or plugin version in this build. `OrigenBoundsCatalog` is the adapter's generated placement-bounds catalog for the pinned `overworld` ConfigPack; its effective version is the generated catalog at this repository commit.

## Inventory and profile coverage

The earlier 228-root count belongs to a previous inventory pass. After applying the R4 fantasy overlay to the pinned ConfigPack, the latest R15 CI inventory reports **231 unique feature roots**. The CI inventory is the source of truth for this candidate.

- 296 TerraScript files.
- 28 YAML structure definitions.
- 342 feature YAML files.
- 341 feature-to-structure references.
- 231 unique feature roots.
- 0 unmatched feature roots.
- 0 unresolved feature YAML files.
- 0 duplicate TerraScript IDs.
- 118 statically bounded profiles.
- 113 finite runtime-bounded profiles.
- 0 enabled roots assigned the deny-all profile.

All 231 inventory root IDs are emitted into `OrigenBoundsCatalog`. Unknown IDs outside the pinned inventory remain deny-all. The Stage 50 run on branch `r15-structure-coverage` completed successfully, including 10 focused TerraScript analyzer tests and the Java 21 core/adapter contract suites.

## Static analysis added

The bounds analyzer now handles numeric TerraScript variables and reassignment intervals, nested constant string targets, interval-valued random loop bounds, and the pinned language's `pow`, `pow2`, `sqrt`, `ceil`, `floor`, `sin`, `cos`, `round`, `abs`, modulo, and origin-coordinate functions.

It also accounts for block read-before-write behavior, loot block-entity reads/updates, entity spawn coordinates, and read-only nested helper scripts. It fails closed to a runtime-bounded profile for `while` loops, loop-carried mutations, unbounded sampler expressions, unresolved script targets, or missing script sources; those are not falsely labeled as static proofs.

Twenty-four concrete ORE YAML roots receive static envelopes derived from the pinned Terra 6.6.1 `VanillaOre` implementation, including inherited size/replace data, candidate loop bounds, six-neighbor exposure reads, and operation budgets.

## Runtime-bounded admission policy

The 113 roots without a complete static proof receive `RUNTIME_BOUNDED_FALLBACK` profiles enforced by the shared `PlacementRuntimeGuard` across the root and nested structure calls:

- Write envelope: ±256 blocks on X, Y and Z relative to the root origin.
- Read envelope: ±257 on X/Z and ±258 on Y.
- Maximum block writes: 2,000,000.
- Maximum block reads: 2,000,000.
- Maximum entity spawns: 128.
- Nested calls share the root guard; wildcard dependency is permitted only for these explicitly runtime-bounded profiles.

Any out-of-envelope access, unloaded-chunk read, or exhausted operation budget aborts the placement transaction. This makes every inventory root eligible to attempt placement without granting unbounded access. It is **not** equivalent to a static proof or a guarantee that every structure will successfully place: structures exceeding the limits are safely rejected at runtime.

## PNX block compatibility and Sponge schematics

The latest pinned PNX audit reports:

- 489 static block-state literals.
- 0 missing PNX block identifiers.
- 0 unmatched static property variants.
- 12 dynamic block-state expressions that cannot be certified from literals alone.
- 107 scripts contain dynamic nested-target behavior; unresolved targets stay behind runtime bounds.

A compatibility overlay now strips Sponge block-entity SNBT from palette keys before passing the block-state identifier/properties to PNX. This prevents keys such as a chest or suspicious-sand state with an appended `LootTable` compound from failing block mapping and falling back to AIR. The sanitizer has dedicated Java tests and is installed into the pinned adapter by `apply-stages1-48.sh`.

**Known limitation:** Terra 6.6.1's Sponge structure representation carries block states but not the palette's block-entity NBT payload through to placement. The sanitizer therefore preserves the block ID/state, but does not restore a schematic chest/suspicious-block LootTable payload. This is separate from the TerraScript `loot(...)` path, which is handled by the adapter's block-entity journal.

## ConfigPack migration fix

The R4 floating-island feature now references the migrated `floating-island-max-y` meta key directly. The previous `top-y - 24` token was parsed by Terra 6.6.1 as a literal missing meta key and prevented ConfigPack loading.

## Acceptance boundary

Stage 50 validates inventory completeness, catalog coverage, static bounds for the nine R4 fantasy roots, PNX block-state matching, the bounds analyzer tests, the SNBT sanitizer tests, and Java 21 core/adapter contracts.

A headless runtime smoke is still required to prove that the pinned PNX/Terra runtime loads the ConfigPack without block-mapping errors and actually attaches Terra to the default world. A small spawn-area smoke cannot prove that every rare structure was physically placed. Full structure-by-structure placement validation requires deterministic fixture placements or a dedicated world-sampling run, plus save/restart checks for block entities and cross-chunk structures.
