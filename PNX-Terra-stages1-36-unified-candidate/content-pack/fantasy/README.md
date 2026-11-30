# PNX–Terra Fantasy Content Overlay (Stage 49)

Additive overlay for the pinned TerraOverworldConfig revision:

- ConfigPack: `PolyhedralDev/TerraOverworldConfig@445848bc9f9f28fab1d760f01f9a552d93944681`
- Terra runtime: 6.6.1
- PNX block registry: `PowerNukkitX/PowerNukkitX@c57499365737654eca32df008751ef6bca5af142`

## Included procedural features

- Large high-altitude floating islands with layered stone undersides, groves, crystal outcrops and a spring.
- Large underground amethyst geodes with basalt shells, calcite transitions and crystal cores.
- Multi-level ruined watchtowers with internal landings, ladders and parapets.
- Walled medieval fortresses with curtain walls, gatehouse, four towers, central keep and courtyard.
- Timber homesteads with a gabled house, fenced yard, crop beds and farm storage.
- Multi-room underground crypts with side burial chambers, altar, pillars and crystal niche.
- Stepped ancient sanctuaries with colonnades, raised shrine and crystal altar.
- Long stone bridges with parapets, lanterns and multiple support piers.
- Large underground halls with a central nave, side aisles, pillars, crystal alcoves and a pool.

Three additional fantasy biome definitions are registered in the temperate climate/elevation distribution: Crystal Highlands, Enchanted Grove and Ancient Highlands. Crystal Highlands now uses Terra's peaked EQ_MOUNTAINS sampler; Ancient Highlands uses the rugged EQ_ROCKY sampler; Enchanted Grove uses EQ_MULTI_TERRACED_LAND. All three retain the pinned pack's land carving, cave and USE_RIVER integration. The base biome's underground-water lake/stream preprocessors remain inherited, so the fantasy overlay does not replace or bypass the core hydrology pipeline.

Every overlay structure is authored with literal block coordinates so its placement envelope can be statically analyzed. The bounds generator must still prove each profile and the pinned PNX registry audit must confirm every block identifier before runtime enablement.

## Apply

Run `content-pack/apply-fantasy-pack.sh --terra-config PATH` from the candidate checkout. It copies feature, structure and biome assets into the pinned ConfigPack, registers the nine features in the abstract base biome stages, and inserts the three new biomes into climate distribution. The operation is designed to be idempotent.

## Remaining Stage 49 content

This remains a partial content pack, not a completed world generator. Still outstanding: connected village/road networks, biome-specific waterfall placement, additional dedicated fantasy cave networks, ancient cities, broad temple complexes, biome-specific landmark rules, runtime-verified terrain/continent balance and rare landmark combinations. Underground water lakes and streams are inherited from the pinned base ConfigPack; their runtime behavior on PNX still needs certification. The pack must be loaded in the pinned Terra runtime and checked across representative seeds before it can be considered complete.
