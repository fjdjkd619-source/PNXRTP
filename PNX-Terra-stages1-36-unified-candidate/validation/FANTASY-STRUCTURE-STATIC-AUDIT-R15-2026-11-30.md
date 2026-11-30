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
| Literal `block(x,y,z,id)` calls | 27,980 |
| Calls with non-literal coordinates or block IDs | 0 |
| Unique literal block-state strings | 64 |
| Exact state-key matches in pinned PNX registry | 33 |
| Subset-compatible states (PNX supplies omitted defaults) | 31 |
| Unmatched block-state strings | 0 |
| Unique block identifiers absent from pinned PNX registry | 0 |

The subset-compatible result means every explicitly requested property/value pair was
present in at least one state key for the same PNX block identifier. It is not a substitute
for runtime property application. The adapter remains fail-closed when Terra requests a
property that the PNX Java block type does not expose.

## Per-structure literal placement envelopes

Bounds below are local script coordinates, inclusive. They are derived from literal
coordinates in `block(...)` calls only. The village entry includes four newly added
three-block-wide gravel approach roads extending from the hamlet perimeter.

| Structure | Block calls | X | Y | Z |
|---|---:|---:|---:|---:|
| fantasy_ancient_city | 2,796 | -16..16 | 0..15 | -16..16 |
| fantasy_ancient_sanctuary | 1,587 | -10..10 | -3..13 | -10..10 |
| fantasy_castle_keep | 4,984 | -16..16 | 0..14 | -16..16 |
| fantasy_crystal_cluster | 1,183 | -7..7 | -7..7 | -7..7 |
| fantasy_floating_island | 6,581 | -17..17 | -23..9 | -17..17 |
| fantasy_homestead | 591 | -8..8 | 0..7 | -8..8 |
| fantasy_lake | 241 | -7..7 | -2..1 | -8..8 |
| fantasy_ruined_watchtower | 1,082 | -5..5 | 0..20 | -5..5 |
| fantasy_underground_crypt | 2,025 | -18..18 | -6..2 | -8..8 |
| fantasy_underground_hall | 1,780 | -12..12 | -5..5 | -8..8 |
| fantasy_underground_catacombs | 2,049 | -14..14 | -7..0 | -9..9 |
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

