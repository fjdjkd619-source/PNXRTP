# Stage 2 — Standalone Core / Terra 6.6.1 API compatibility

Status: IN PROGRESS  
Working branch: `pnx-terra-standalone-integration`  
Stage 1 acceptance: COMPLETE  
Scope: reconcile the pinned Terra 6.6.1 adapter with the standalone Core baseline and the current transactional generation contracts.

## Frozen inputs

- Standalone Core baseline: `94366754702c88cdeea4a2f6316a6785c1099251`.
- Terra 6.6.1 source: `PolyhedralDev/Terra@016961c19c41c2501737599175937ae40699beb1`.
- Pinned upstream PNX-Terra adapter: `PowerNukkitX-Bundle/PNX-Terra@74318b4a1eae95322550f12d5eb8a76d92a93731`.
- Stage 1 audit: `validation/STAGE1-AUDIT-2026-12-02.md`.
- Initial integration CI: run `46935022196`, HEAD `c88597059902a6896825adb7cb734fac59799e2c`.

## Stage 2 rules

- Do not modify `R16` or `pnx-core-standalone`.
- Do not copy upstream adapter behavior blindly where it bypasses durable placement, registry validation, or exact block/item semantics.
- Do not create live PNX entities during Terra generation. Route all entity creation through the placement journal and deferred activation path.
- Do not silently substitute AIR, biome ID 1, or default item values for unknown mappings.
- Keep item, biome, block, entity, chunk, and BlockEntity conversion registry-backed and fail-closed when exact compatibility cannot be established.
- Add contract/regression tests for every changed boundary.
- Distinguish source implementation, compilation, tests, and runtime verification.

## Initial compile blockers

The current integration CI has five compiler errors:
- `PNXPlatform` — two references from `TerraGenerator`.
- `PNXBlockType` — used by `PNXBlockStateDelegate`.
- `PNXEntity` — used by `PNXProtoWorld.spawnEntity`.
- `PNXItemStack` — used by `PNXStagedInventory`.

The pinned upstream adapter contains these classes plus the platform/bootstrap and item/biome delegate dependencies. The candidate must selectively port and adapt the required source contracts.

## Implementation sequence

1. Correct `PNXProtoWorld.spawnEntity` to delegate to `PNXServerWorld.spawnEntity`, preserving the staged journal intent and deferred activation. Do not introduce the old live-entity wrapper.
2. Implement the block-type delegate using registered default states and correct water classification.
3. Implement item, item-meta, damageability, and enchantment delegates using PNX item/enchantment registries. Reject unknown identifiers; do not mark every item damageable.
4. Implement a strict Terra platform-biome delegate and platform biome loader. Unknown biome names must fail rather than map to ID 1.
5. Add the Terra platform and plugin bootstrap, and verify generator registration before world loading. Packaging/resource inclusion is tracked separately for later stages.
6. Reconcile block-state fallback behavior and add tests for exact property/default-state handling.
7. Compile the integration source set, run the Core regression suite and adapter contract tests, then repeat until clean.

## Initial findings

- `PNXServerWorld.spawnEntity` already creates `PNXStagedEntityDelegate`, records it in the active placement transaction, and converts it to a durable `EntitySpawnIntent` before journal commit. This is the correct path for `PNXProtoWorld` to use.
- The current `PNXProtoWorld.spawnEntity` instead calls ordinary `Entity.createEntity` and constructs a missing live `PNXEntity` wrapper. This bypasses the existing transactional contract.
- Terra's `ItemStack.isDamageable()` checks whether `getItemMeta()` implements `Damageable`. The upstream adapter incorrectly marks every item stack damageable; the port must expose damageability conditionally based on the PNX item's durability definition.
- PNX item registry lookup `Registries.ITEM.get(id, meta, count, tags)` returns null for an unregistered identifier, while `Item.get(id)` may fall back to AIR. The Terra item handle must use the registry lookup and reject null.
- The old upstream biome parser silently falls back to numeric biome ID 1. This behavior is prohibited; the platform biome loader must reject missing mappings.
- The old upstream block-type water test checks only `BlockFlowingWater`; the port must classify both registered PNX water identifiers correctly.

## Acceptance gates

- All Terra adapter sources compile against the standalone Core without placeholder shims masking missing implementation.
- Entity creation from ProtoWorld and ServerWorld uses the same durable journal path.
- Item, enchantment, biome, and block-type delegates have registry-backed behavior and negative tests for unknown IDs.
- The Terra platform bootstrap compiles and registers `terra` before world loading.
- No known API incompatibility from the Stage 1 matrix remains unresolved.
- The full required integration CI and tests pass on the final Stage 2 HEAD.

No runtime certification is claimed by this stage report.


## Implementation progress — first compatibility pass

Implemented in the working branch (source-level changes; compile/test status not yet claimed):

- Added `PNXPlatform` and `TerraPlugin` bootstrap sources. The platform registers `terra` before world loading and loads biome handles only through an exact PNX biome mapping; the old fallback to biome ID 1 is removed.
- Added `PNXBiomeDelegate` and extended `PNXAdapter` with item and biome conversions.
- Added `PNXBlockType`, classifying both still and flowing PNX water by their registered identifiers.
- Added PNX item, item-meta, damageable-meta, item-stack, item-type and enchantment delegates. Item creation rejects unknown IDs instead of wrapping AIR; damageability is conditional on positive registered durability; metadata operations preserve non-enchantment NBT while replacing enchantments.
- Replaced the old live entity creation in `PNXProtoWorld.spawnEntity` with delegation to `PNXServerWorld.spawnEntity`. This reuses the existing placement-local staged entity, WAL intent, and post-durable-commit activation route. No `PNXEntity` live wrapper was added.
- Reworked `PNXWorldHandle` block resolution to validate identifiers and supplied properties against registered PNX block schemas, start from the PNX default state, apply typed property values, and throw on unknown/incompatible states instead of silently substituting AIR.
- Added schema-checked aliases for Terra liquid `level` to PNX `liquid_depth`, snow `layers` to PNX `height`, and Terra `axis` to PNX `pillar_axis` only when the target schema exposes the expected values.
- Reworked entity-type lookup to reject identifiers absent from `Registries.ENTITY`.
- Extended the standalone Terra static-contract validator and added the durable entity-spawn contract regression script to compatibility CI.

### Remaining Stage 2 work

1. Obtain a fresh compile result for the current source changes and correct every compiler error.
2. Add/execute adapter-level tests for item stack/meta round-trips, enchantment registry lookup, damageable/non-damageable items, biome mappings, block default-state/property aliases, and unknown identifier rejection.
3. Audit all ConfigPack block-state/property variants against the new strict resolver; add only verified semantic aliases and tests.
4. Verify platform bootstrap compilation and registration against the actual plugin lifecycle; plugin descriptor/resource packaging remains a later integration/packaging stage.
5. Re-run the full Core and adapter contract suite after each fix. No build, test, or runtime pass is claimed yet.
