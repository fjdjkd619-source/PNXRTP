# R15 fantasy structure static audit — 2026-11-30

## Scope and pinned input

This audit covers the thirteen fantasy TerraScript structure files currently listed by
`content-pack/fantasy/manifest.json`. PNX block-state keys were read from the exact
PowerNukkitX source revision:

- `PowerNukkitX/PowerNukkitX@c57499365737654eca32df008751ef6bca5af142`
- Registry: `src/main/resources/mappings/blocks.json`

This is a source-level audit only. It does not certify TerraScript parsing, Terra runtime
placement, terrain fit, chunk-boundary behavior, block-entity persistence, or PNX runtime
execution.

## Aggregate results

| Measure | Result |
|---|---:|
| Fantasy structure scripts inspected | 13 |
| Literal `block(x,y,z,id)` calls | 29,086 |
| Calls with non-literal coordinates or block IDs | 0 |
| Unique literal block-state strings | 64 |
| Exact state-key matches in pinned PNX registry | 34 |
| Subset-compatible states (PNX supplies omitted defaults) | 30 |
| Unmatched block-state strings | 0 |
| Unique block identifiers absent from pinned PNX registry | 0 |

The subset-compatible result means every explicitly requested property/value pair was
present in at least one state key for the same PNX block identifier. It is not a substitute
for runtime property application. The adapter remains fail-closed when Terra requests a
property that the PNX Java block type does not expose.

## Per-structure literal placement envelopes

Bounds below are local script coordinates, inclusive. They are derived from literal
coordinates in `block(...)` calls only. The village and ancient-city entries include four three-block-wide gravel approach roads extending beyond their settlement perimeters.

| Structure | Block calls | X | Y | Z |
|---|---:|---:|---:|---:|
| fantasy_ancient_city | 3,012 | -32..32 | 0..15 | -32..32 |
| fantasy_ancient_sanctuary | 1,587 | -10..10 | -3..13 | -10..10 |
| fantasy_castle_keep | 4,984 | -16..16 | 0..14 | -16..16 |
| fantasy_crystal_cluster | 1,183 | -7..7 | -7..7 | -7..7 |
| fantasy_floating_island | 6,581 | -17..17 | -23..9 | -17..17 |
| fantasy_homestead | 591 | -8..8 | 0..7 | -8..8 |
| fantasy_lake | 241 | -7..7 | -2..1 | -8..8 |
| fantasy_ruined_watchtower | 1,065 | -5..5 | 0..20 | -5..5 |
| fantasy_underground_crypt | 2,288 | -18..18 | -6..2 | -8..8 |
| fantasy_underground_hall | 2,068 | -12..12 | -5..5 | -8..8 |
| fantasy_underground_catacombs | 2,401 | -14..14 | -7..0 | -9..9 |
| fantasy_village | 1,591 | -30..30 | 0..6 | -30..30 |
| fantasy_water_bridge | 1,490 | -18..18 | -8..2 | -4..4 |

## Corrected PNX chain-state compatibility

The pinned PNX `BlockIronChain` Java type exposes `PILLAR_AXIS` through its
`BlockProperties`; the Terra adapter resolves and applies only properties exposed by the
PNX block type. The structure scripts therefore use
`minecraft:iron_chain[axis=y]`, not an explicit `waterlogged=false` property.

The pinned Bedrock mapping registry contains iron-chain states with both waterlogging
values and the Y axis, while the PNX Java block type exposes only the pillar-axis property.
The scripts therefore leave waterlogging at the PNX block default rather than asking the
adapter to set an unsupported Terra property. The exact runtime/default-state serialization
still requires the deferred PNX runtime smoke. This correction was applied to all three
catacomb chains and all four watchtower chains.

## Acceptance boundary

- Static block identifiers and property subsets: no unmatched cases in this audit.
- Literal coordinate envelopes: measured, not yet reconciled against a regenerated
  post-overlay `OrigenBoundsCatalog`.
- TerraScript load/parse and actual structure placement: not tested.
- Build, Stage 50 acceptance, regression tests, and live runtime smoke: intentionally
  deferred until the content-completion threshold is reached.


## Ancient-city regional connections

The ancient-city script now adds four continuous three-block-wide gravel approach roads from the city edge to local coordinate ±32. Stage 50 independently checks all 216 required road cells and the expanded literal bounds. These are local structure approaches, not a world-scale road graph; connection between separate settlements remains future work. The updated aggregate is 29,099 literal block placements across thirteen scripts. No TerraScript parser or runtime placement test has been run.

## Underground catacomb chamber connectivity

The three-chamber catacomb geometry contains two three-block-wide doorways at local X = -5 and X = +5. A static coordinate audit confirmed that each doorway is unobstructed across Z = -1..1 and Y = -1..-6 (18 air-space cells per doorway). Stage 50 now fails if any explicit block placement occupies either doorway volume. This verifies the authored structure's internal chamber connections only; it does not prove that the structure is placed in a suitable cave or that TerraScript executes the placements correctly.

The acceptance check also requires the solid partition wall segments around each doorway: 96 occupied cells per partition (six vertical layers across the sixteen non-doorway Z positions). This ensures the open connectors are intentional doorways through actual chamber dividers, rather than merely empty coordinates in an otherwise absent wall.

## Duplicate-coordinate and overwrite audit

The scripts were additionally grouped by local `(x,y,z)` coordinate. Most structures have no repeated coordinate writes. Four scripts contain intentional overlays: cracked masonry over the ancient-city perimeter, dirt/reeds at lake edges, decorative blocks and chain details in catacombs, and village roads/house details layered over base geometry. The approved profiles are now checked by Stage 50 so an accidental new overlap or removal of an expected overlay cannot pass silently.

| Structure | Block calls | Unique coordinates | Repeated coordinates | Conflicting IDs | Identical repeated writes |
|---|---:|---:|---:|---:|---:|
| fantasy_ancient_city | 3,012 | 2,683 | 313 | 313 | 0 |
| fantasy_lake | 241 | 233 | 8 | 8 | 0 |
| fantasy_underground_catacombs | 2,401 | 2,357 | 42 | 12 | 30 |
| fantasy_village | 1,591 | 1,417 | 174 | 165 | 9 |
| Other nine structures | 21,841 | 21,841 | 0 | 0 | 0 |
| **All thirteen structures** | **29,086** | **28,531** | **537** | **498** | **39** |

Repeated writes are not automatically errors: the listed overlays are deliberate construction layers, and the final block at a coordinate depends on TerraScript execution order. This audit records and locks the current profile; it does not certify the adapter's runtime write ordering.

## Final-write road surface acceptance

A final-write-order audit confirms that all 216 ancient-city approach-road coordinates and all 132 village approach-road coordinates retain `minecraft:gravel` as their last literal block write. Stage 50 now checks both the presence of the gravel placement and the final block ID at every required road coordinate. This protects the visible road surface against later script additions accidentally replacing it.

## Underground crypt chamber connectivity

The crypt has a central burial hall and two side chambers. Its two side connectors are explicitly carved as three-wide, two-block-high openings at x=-10 and x=10 (y=-3..-2, z=-1..1), with deepslate-brick lintels at y=-1. Stage 50 now verifies the final block at all 12 connector cells and all six lintel cells, so later decorative edits cannot silently seal either passage.

## Four-direction cave access and locator gating

The three underground structures now have a four-direction cross-shaped corridor network. Catacombs use a 3×3 passage cross spanning X=±14 and Z=±9 at Y=-5..-3 (405 air cells); halls use X=±12 and Z=±8 at Y=-3..-1 (351 air cells); crypts use X=±18 and Z=±8 at Y=-3..-2 (306 air cells). The crypt passage remains two blocks high so its internal deepslate-brick lintels above the side-chamber connectors remain intact. Each structure has four cardinal 3-wide portals.

Each feature adds Terra's `ADJACENT_PATTERN` locator with `MATCH_AIR` over the matching vertical clearance. The locator accepts a placement only when at least one of the four adjacent cardinal columns contains the required natural cave air, and the carved corridor continues from that column to the structure perimeter. Stage 50 checks the complete final-air corridor volume and the adjacent-locator type and offset range. This is a source/configuration-level guarantee; Terra 6.6.1 parsing and actual world cave connectivity still require runtime smoke.

Terra 6.6.1 API verification: the pinned `016961c19c41c2501737599175937ae40699beb1` source registers `ADJACENT_PATTERN` and `MATCH_AIR`; its `match-all=false` path accepts any one of the four cardinal neighboring columns. The pinned `RangeLoader` accepts `{min,max}` maps, and `MatchPattern` treats the maximum as exclusive, so the authored offsets cover exactly the intended three or two vertical air blocks. This confirms the locator syntax against the exact Terra revision used by the build workflow; actual config-pack load and world placement remain untested.


## Surface structure footing suitability

Seven surface structure roots now intersect their existing `SURFACE` locator with Terra 6.6.1 `ADJACENT_PATTERN` using `match-all: true` and `MATCH_SOLID offset: -1`: villages, castle keeps, homesteads, ancient cities, ancient sanctuaries, ruined watchtowers and lakes. Because `SurfaceLocator` returns the air block immediately above the surface, the adjacent pattern checks that the four cardinal neighboring columns have solid ground at the same surface elevation. This rejects isolated support columns and many abrupt edge placements before a structure is selected. It is a local four-neighbor footing guard, not a proof that the entire structure footprint is level or that the terrain can support every block in a large castle/city. Stage 50 checks the locator intersection, exact pattern, `match-all` flag and shared search range. The pinned Terra source implements `ADJACENT_PATTERN` with all-four matching when `match-all` is true. Runtime placement frequency and terrain fit still need testing.

## Schematic-root read bounds

The bounds generator previously emitted a complete write envelope but an empty read envelope for Sponge schematic roots. A schematic used as a feature root could therefore fail catalog rendering, and a schematic nested under a TerraScript root could contribute no read bounds. The analyzer now derives a conservative read envelope around the rotated write AABB (one block horizontally, two vertically) and uses the schematic volume as the upper bound for both staged writes and reads. Catalog generation additionally rejects any root with incomplete read or write bounds before emitting Java. A focused regression test covers offset/rotation-ready schematic bounds and the generated read halo; it has been added but not executed yet.

## Static bounds profile read-envelope acceptance

The Stage 50 acceptance gate now parses all 15 numeric profile fields for each of the 13 custom fantasy structure roots: six write-bound coordinates, six read-bound coordinates, and write/read/entity budgets. It rejects missing or malformed read envelopes, any read envelope that fails to enclose the full write envelope, non-positive write/read budgets, negative entity budgets, or budgets above the runtime guard caps (2,000,000 block writes, 2,000,000 block reads, 128 entity spawns). This closes a gap where the audit previously checked only write bounds while leaving the generated read envelope and operation ceilings unvalidated at the content acceptance boundary.


## Homestead interior lighting

The homestead script now places four standing lanterns at local coordinates (-3,1,-2), (3,1,-2), (-3,1,2) and (3,1,2). Each lantern is directly above an existing cobblestone floor block at Y=0; no bounds expansion or coordinate overlap is introduced. Stage 50 checks that all four lanterns remain the final writes at their coordinates and that each floor support remains cobblestone. The static aggregate increases to 29,103 literal block calls and 28,548 unique coordinates; repeated-coordinate totals are unchanged. This is a source-level geometry check, not a lighting-engine/runtime certification.


## Ruined-watchtower ladder support and access

A placement audit found that the previous 32 ladder blocks occupied a free-standing central shaft with no adjacent backing block. They have been replaced by 18 continuous rungs at local (-4, y, 1), y=1..18, with the explicit Bedrock state `facing_direction=5` (east-facing, attached to the west side). Each rung is backed by the existing west wall at (-5, y, 1): stone bricks for y=1..17 and a stone-brick wall block at y=18. The ladder passes through the three existing landing/loft floor levels at y=5, 11 and 17. Stage 50 now checks every rung's exact state and backing block and rejects the former unsupported central ladder positions. The script remains within its original bounds; it now has 1,065 literal writes and 1,065 unique coordinates. Aggregate totals are 29,086 writes, 28,531 unique coordinates, 537 repeated coordinates (498 conflicting and 39 identical). This is a source-geometry correction; climb behavior still needs runtime verification.


## Ruined-watchtower ground entrance

The watchtower now has a two-wide, two-block-high entrance through the east wall at local X=5, Z=0..1, Y=1..2. The four opening cells are explicit air writes, while the two stone-brick sill cells at Y=0 remain intact. The interior route along Z=1 from X=-3 through X=4 is clear at Y=1..2 and leads to the wall-mounted ladder. Stage 50 verifies the complete opening, sill and clear passage. No bounds or placement-count changes were introduced by the doorway; the watchtower remains at 1,065 calls and 1,065 unique coordinates.
