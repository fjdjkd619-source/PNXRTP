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

Three additional fantasy biome definitions are registered in the temperate climate/elevation distribution: Crystal Highlands, Enchanted Grove and Ancient Highlands. They reuse the pinned pack's terrain samplers and base cave/river systems; they do not replace the original climate map.

Every overlay structure is authored with literal block coordinates so its placement envelope can be statically analyzed. The bounds generator must still prove each profile and the pinned PNX registry audit must confirm every block identifier before runtime enablement.

## Apply

Run `content-pack/apply-fantasy-pack.sh --terra-config PATH` from the candidate checkout. It copies feature, structure and biome assets into the pinned ConfigPack, registers the nine features in the abstract base biome stages, and inserts the three new biomes into climate distribution. The operation is designed to be idempotent.

## Remaining Stage 49 content

This remains a partial content pack, not a completed world generator. Still outstanding: connected village/road networks, biome-specific waterfall placement, stronger natural cave-system variety, flowing underground rivers/lakes, ancient cities, broad temple complexes, biome-specific landmark rules, terrain/continent balance and rare landmark combinations. The pack must be loaded in the pinned Terra runtime and checked across representative seeds before it can be considered complete.
