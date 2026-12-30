# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## Versioning

This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

### Before You Update

Modifications made to Terra config packs may introduce changes in world generation.
Updating an installed config pack is regarded as a modification, and may produce
chunk borders between existing chunks and new chunks generated after updating a pack.

In this pack, version numbers are increased according to the degree of generation
changes from the previous version as follows:

#### MAJOR Version (X.-.-)

*Changes that significantly modify generation such that chunk borders in all areas
are guaranteed between versions.*

Examples of this include a complete rewrite of the pack, and or significant
modifications to biome distribution.

#### MINOR Version (-.X.-)

*Changes that modify generation such that localized areas produce chunk borders.*

For example, any modification in biome distribution warrants an increase in the
MINOR version. This includes things like biome additions, as a new biome may
generate in an area where it previously did not (resulting in a chunk border).

#### PATCH Version (-.-.X)

*Changes that produce no significant chunk borders.*

---

## [Unreleased]
### Added
- Added 15 rare fantasy biome configs and registered them in the climate and cave biome distribution pipelines.
- Added catalog generation, static reference validation, and TerraScript performance-audit tools with machine-readable reports.
- Added R16 catalog and engine/adapter gap documentation.

### Changed
- Removed identical repeated block-placement loops from four redesigned fantasy structure scripts (castle keep, village, ancient city, dragon roost) without changing their resulting block states.


### Changed


### Removed


### Fixed


<!--
DO NOT MODIFY TEXT BELOW, CI automatically manages new version sections for each
new release. Add any new change logs to the [Unreleased] section above instead.
-->

## [v1.5.2]
### Fixed
- Fixed creaking heart block ID on 1.21.5

## [v1.5.1]

### Added

- Added Spring to Life features
- Added Pale Garden
- Added Mob Rooms

### Changed

- Improved Shrub Beach

## [v1.3.4]

### Fixed

- Translated minecraft:grass to minecraft:short_grass.

## [v1.3.3]

### Fixed

- Fixed pink petal structure generating broken block IDs.

## [v1.3.2]

### Added

- Cherry tree features.
- Pink petal features.

### Changed

- Sakura Mountains now use Cherry tree features instead of Dark Oak.
- Sakura Mountains generate pink petal patches.

## [v1.3.1]

### Added

- Re-added biome blending, which was previously removed by accident, resulting in blocky biome transitions (notably
  around beaches).

## [v1.3.0]

### Added

- Added Shrub Beaches.
- Added Xerophytic Forests.
- Added Iceberg Oceans.
- Added wheat crops to Prairies.
- Added iceberg feature.

### Changed

- Sakura Mountains now contain features from Dark Oak Forests.
- Evergreen Overhangs now generate as an Evergreen variant.
- Dry Rocky Bumpy Mountains now uses it's own grass and foliage color.

### Fixed

- Evergreen biomes generating adjacent to Savanna biomes.
- Prairies and Oak Savannas using incorrect biome colors.

## [v1.2.0]

### Added

- Added Mangrove Swamps.
- Added Dripstone Caves.
- Added Lush Caves.
- Added rare Great Azalea trees.
- Added Deep Dark.
- Added rare giant copper and iron ore veins.
- Added Dark Forests.
- Added texturing to slanted stone areas.

### Changed

- Adjusted the generation of river border biomes (Marshes, Swamps).
- Placed packed mud in many existing arid palettes.
- Placed mud in bamboo jungles, swamps, and river palettes.
- Changed cave generation to include rare giant caverns.

### Fixed

- Snow not generating on trees in polar biomes.
- Trees not generating in Snowy Meadow biome.
- Changed caldera center vanilla biome. (https://github.com/PolyhedralDev/TerraOverworldConfig/issues/97)
- Fixed ore features being overwritten, resulting in some biomes not generating any ores.
- Fixed some palettes missing samplers, resulting in some blocks not generating correctly.

## [1.1.1]

<!-- Needs changelog -->

## [1.1.0]

### Added

- Added Arid Highlands biomes (by @ Eris#0075).
- Added Eucalyptus trees and forests biome.
- Added Sakura biomes.
- Added Palm Forest biome.
- Added new boulder type.
- Added small/big dripleaf features to many jungle-like biomes.

### Changed

- Replaced Warm Hills biomes and variants with Chaparrals.
- Improved Highlands biomes (by @ Eris#0075).
- Improved Autumnal forest density and biome colors.
- Updated Evergreen tree types.
- Evergreen Forests now inherit from Rainforests.
- Amethyst crystals now generate in geodes.

## [1.0.1]

### Fixed

- Fixed Geodes generating in weird places (oceans, mid air, etc).

## [1.0.0]

### Added

- Everything

[Unreleased]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.5.2...HEAD
[v1.5.2]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.5.1...v1.5.2
[v1.5.1]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.5.0...v1.5.1

[v1.3.4]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.3.3...v1.3.4

[v1.3.3]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.3.2...v1.3.3

[v1.3.2]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.3.1...v1.3.2

[v1.3.1]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.3.0...v1.3.1

[v1.3.0]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.2.0...v1.3.0

[v1.2.0]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.1.1...v1.2.0

[1.1.1]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.1.0...v1.1.1

[1.1.0]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.0.1...v1.1.0

[1.0.1]: https://github.com/PolyhedralDev/TerraOverworldConfig/compare/v1.0.0...v1.0.1

[1.0.0]: https://github.com/PolyhedralDev/TerraOverworldConfig/releases/tag/v1.0.0

## Archive redesign iteration
Replaced rune library with cruciform archive, transept workshops, accessible galleries, buttresses, lancet windows and rear observatory. Static YAML and delimiter checks only; Terra runtime and visual acceptance pending.

## Iteration 3
Replaced all three island terrain scripts: asymmetric meadow crag, ridge-and-tarn island, and twin-mass alpine valley. Distinct surface zoning and vegetation. Runtime water containment and terrain collision remain unverified.

## Iteration 6
Replaced village slab and repeated houses with differentiated inn, smithy, store, homes, market, well, gardens and shrine. Static checks only; terrain fit, block compatibility and runtime acceptance pending.

- Iteration 7: ancient city rebuilt with perimeter fortifications, distinct districts, cathedral, market and local foundations. Runtime acceptance pending.

## Iteration 9 — TerraScript guardrails and cheap predicates

- Replaced 68 direct `getBlock(... ) ==/!= "minecraft:air"` comparisons with the TerraScript `check(... ) ==/!= "AIR"` predicate in 29 scripts. Comparisons against specific material IDs remain `getBlock()` calls because `check()` does not preserve material identity.
- Added a finite downward terrain-scan guard (`yTranslate > -32`) plus explicit `fail` when no supporting land is found in 16 fallen-tree procedural scripts. This prevents a malformed/off-ground placement from descending indefinitely; valid scans still stop at the first LAND hit.
- No new structures or biomes are counted as accepted. Runtime compilation and generation remain unverified.

## Iteration 11 — architecture and biome climate tranche

- Added six distinct TerraScript architecture roots: high-pass monastery, ashen sky observatory, aspen moot hall, wraithbone ossuary, Glasswind wayhouse and tide-chart house.
- Added six feature configs with unique per-tranche PADDED_GRID salts and registered them in six matching regional biome profiles (two structures each span two related biomes).
- Authored 3,707 unique final block placements across the six new roots; duplicate-coordinate writes were removed while retaining the final intended block at each coordinate.
- Added explicit temperature, downfall/precipitation and atmosphere palette attributes to 12 previously underspecified rare-fantasy biome profiles. All 30 designated rare-fantasy profiles now pass the explicit climate-field audit and have distinct parent/palette/feature signatures.
- Added iteration-specific structure geometry and biome-profile audit tools/reports; extended the machine-readable catalog to include climate fields.
- Static YAML/reference/delimiter checks pass. A full 160-file fantasy-root fingerprint scan found no exact-source or identical normalized literal-placement duplicates. No TerraScript compiler, target PNX block registry, runtime world generation, visual acceptance or performance profiling was available. Fully accepted structures: 0/150; fully accepted biomes: 0/60.

## Iteration 12
- Added explicit climate and visual attribute profiles to 30 ordinary land/river biomes; see `reports/iteration12-ordinary-biome-climate.json`.
- Values are conservative authoring defaults inferred from declared biome/environment classification and remain runtime/visual-unverified.

## Iteration 13 — ordinary biome passports
- Added a reproducible passport builder for the 30 ordinary biome profiles changed in Iteration 12.
- Generated `docs/R16_ORDINARY_BIOME_PASSPORTS.md` and `reports/iteration13-ordinary-biome-passports.json`, documenting source path, biome class, vanilla mapping, declared inheritance, tags, local palette/slant data, explicit climate/visual attributes, and local feature groups.
- Audit coverage: 30 profiles (26 land, 4 river), 519 locally declared feature references, 30/30 with explicit temperature/downfall/precipitation fields, no missing source profiles and no audit errors.
- The passports intentionally preserve local declarations; they do not flatten Terra inheritance or claim runtime, visual, seasonal, or feature-spawn acceptance. Accepted biomes remain 0/60 and accepted structures remain 0/150.

## Iteration 14 — underground biome passports
- Added a source-grounded passport generator for all 18 YAML profiles under `biomes/cave/`.
- Added `docs/R16_UNDERGROUND_BIOME_PASSPORTS.md` and `reports/iteration14-underground-biome-passports.json`.
- Recorded each profile's inheritance, vanilla anchor, palette entries, local feature groups, explicit climate coverage, and audit limitations. Missing local climate fields are not treated as missing inherited runtime values.
- Rebuilt the R16 catalog and ran the full static validator: 1,046 YAML parsed, 0 YAML errors, 0 missing biome-feature/palette/feature-structure/nested-structure references, 0 delimiter errors, 0 hard errors.
- Existing warning remains: 201 TerraScript `getBlock()` calls require targeted performance review. Runtime and visual acceptance remain unverified.


## Iteration 15 — underground feature-chain audit
- Added a reproducible audit tracing every explicit local cave-biome feature reference to its feature YAML and any declared structure targets.
- Results: 18 cave profiles, 157 local feature refs, 0 missing feature IDs, 109 referenced feature configs with structure targets, 88 structure-target references, 0 unknown structure targets; 14 profiles declare local structures stages.
- Added `docs/R16_UNDERGROUND_FEATURE_CHAIN_AUDIT.md` and `reports/iteration15-underground-feature-chains.json`.
- Full static validation: 1,046 YAML parsed, 0 parse errors, 0 missing references, 0 delimiter errors, 0 hard errors; 201 `getBlock()` warning remains.
- Static reference integrity does not prove placement correctness or runtime/visual generation. Acceptance remains 0/150 structures and 0/60 biomes.


## Iteration 16 — Fantasy cave geology palettes
- Added dedicated crystal-cavern and abyssal-stone upper/deepslate palette pairs.
- Bound FANTASY_CRYSTAL_CAVES and FANTASY_DEEPSLATE_ABYSS to their own palette IDs instead of the shared ANCIENT_CAVES pair.
- Added a static palette-binding/material inventory report and documentation.
- Validation: 1,050 YAML parsed; 0 parse errors; 0 missing biome-palette refs; 0 hard errors. Runtime and visual behavior remain unverified.

## Iteration 17 — Fantasy cave geology palette tranche
- Added dedicated upper/deepslate geological palette pairs for FANTASY_MOSS_GROTTO, LUMEN_MYCOGLEN, and ROOTWOUND_HOLLOW.
- Replaced their generic palette bindings with six uniquely registered biome-specific palette IDs.
- Added `docs/R16_ITERATION17_FANTASY_CAVE_PALETTES.md` and `reports/iteration17-fantasy-cave-palettes.json`.
- Static validation: 1,056 YAML parsed, 0 parse errors, 0 missing references, 0 hard errors; one existing performance warning (201 `getBlock()` calls).
- Runtime and visual behavior remain unverified; acceptance counters unchanged.

## Iteration 18 — underground hydrology audit
- Added a reproducible source-level audit of explicit water/lava/ice/drip feature references across all 18 cave biome profiles.
- Documented six cave profiles without explicit local liquid/cryogenic feature references and identified existing orphan underground water/lava feature candidates for later design review.
- Deliberately did not attach unverified feature IDs to biome stages; no runtime behavior is claimed.
- Added JSON audit and full static-validation reports. Static validation: 1,056 YAML parsed, 0 hard errors; existing `getBlock()` warning remains (201 calls).

## Iteration 19 — underground liquid placement audit
- Added `tools/audit_underground_liquid_placement.py` to inspect five existing underground water/lava feature configs, distributor geometry, height expressions, target source files, and distributor-salt collisions.
- Added `docs/R16_UNDERGROUND_LIQUID_PLACEMENT_AUDIT.md` and `reports/iteration19-underground-liquid-placement.json`.
- Confirmed lake features use PADDED_GRID 33/87 with `deepslate-top + 5` to `ocean-level - 20`; stream features use PADDED_GRID 23/47 with `bottom-y + 14` to `ocean-level - 20`. Volcano water inherits VOLCANO_FLUID and its sampler-based locator.
- Found a distributor-salt collision: UNDERGROUND_LAVA_LAKES and SPARSE_HORNITOS both use salt 5368. Impact is unknown; no speculative salt change or biome attachment was made.
- Rebuilt catalog and ran static validation: 1,056 YAML parsed, 0 hard errors, 0 missing references, 1 existing warning (201 TerraScript getBlock() calls).
- Runtime placement, fluid behavior, stage compatibility, chunk seams, and visual output remain unverified. Acceptance remains 0/150 structures and 0/60 biomes.

## Iteration 20 — underground liquid geometry and workload audit
- Added `tools/audit_underground_liquid_geometry.py` to statically bound the geometry and nested-loop workload of the four existing underground liquid TESF structures (water/lava lakes and streams).
- Added `docs/R16_UNDERGROUND_LIQUID_GEOMETRY_AUDIT.md` and `reports/iteration20-underground-liquid-geometry.json`.
- Conservative source-derived bounds: lake horizontal half-extents up to 8.49 blocks (water) and 10.97 blocks (lava); stream horizontal half-extent up to 18.99 blocks. Stream scripts have a conservative inner-loop bound of 103,173 iterations and up to 309,519 simplex sampler calls per placement under the stated parameter bounds; these are static upper estimates, not measured execution counts.
- Identified underground water/lava streams as priority profiling targets. No geometry, feature bindings, salts, or biome registrations were changed.
- Rebuilt catalog and ran full static validation: 1,056 YAML parsed, 0 hard errors, 0 missing references, 0 delimiter errors; existing warning remains at 201 TerraScript `getBlock()` calls.
- No TerraScript runtime, performance profiler, fluid simulation, chunk scheduler, or visual test was available. Acceptance remains 0/150 structures and 0/60 biomes.

## Iteration 21 — underground liquid distance-expression caching
- Optimized four underground liquid TESF scripts by evaluating their identical warped-distance expression once per voxel and reusing it for the shell/liquid/air threshold checks.
- This reduces distance-expression evaluations from three to one and its `pow()` calls from nine to three per voxel (66.7% fewer distance-related `pow()` calls); simplex sampler calls and all geometry/placement parameters remain unchanged.
- Added a reproducible audit, documentation, and machine-readable report.
- Static validation: 1,056 YAML parsed, 0 hard errors, 0 missing references; the existing 201-`getBlock()` warning remains. Runtime performance and visual equivalence are not yet verified.

Iteration 22 — guarded block-read cache in underground lava stream:
- In `structures/geological/underground_lava_stream.tesf`, replaced two `getBlock()` reads at identical coordinates in the rock-replacement guard with one local `existingBlock` read reused for lava and magma-block exclusions.
- Preserved the outer `check(...) != "AIR"` guard, both excluded block IDs, and all geometry, fluid writes, loop bounds, random parameters, sampler calls, feature bindings, salts, and biome registrations.
- Dedicated source audit: 1 guarded read replaces 2; 50% fewer `getBlock()` calls in this branch; all five audit assertions passed.
- Full static validation: 1,056 YAML parsed; 0 parse errors; 0 missing references; 0 delimiter errors; 0 hard errors. Global `getBlock()` count decreased 201 → 200; one existing warning remains.
- TerraScript runtime compile, profiler, fluid simulation, chunk-seam, and visual validation NOT RUN. Accepted structures remain 0/150; accepted biomes remain 0/60.

## Iteration 23 — underground water stream guarded block read
- Restructured the rock-replacement guard in `structures/geological/underground_water_stream.tesf` to store the single guarded block read in `existingBlock` and then apply the existing water exclusion.
- Preserved AIR guard, water exclusion, water placement, geometry, loop bounds, random parameters, sampler calls, feature links, salts, and biome registrations.
- This branch already used one `getBlock()` call; the change is structural consistency, not a reduction in call count or a measured performance optimization.
- Added a dedicated audit, documentation, and machine-readable report. Rebuilt catalog and passed full static validation: 1,056 YAML parsed, 0 hard errors, 0 missing references, 0 delimiter errors; existing 200-call `getBlock()` warning remains.
- Runtime compile, profiling, fluid simulation, chunk-seam, and visual validation remain pending.
