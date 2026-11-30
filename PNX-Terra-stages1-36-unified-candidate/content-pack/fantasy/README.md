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

Twelve fantasy biome definitions now cover nine surface environments and three underground cave variants. Surface variants cover the pinned oceanic, Mediterranean and subtropical-humid temperate families: Crystal Highlands, Ancient Highlands, Enchanted Grove, their Mediterranean highland variants, the subtropical grove, Fantasy Canyonlands, Whispering Plains and Whispering Valleys. Each uses its intended pinned terrain sampler and climate buckets while retaining land carving and river integration. The four highland variants also invoke the pinned `TRAVERTINE_WATER` preprocessor and `TRAVERTINE_WATERFALLS` postprocessor for rare calcite-cliff springs and waterfalls.

The cave variants are `FANTASY_CRYSTAL_CAVES`, `FANTASY_MOSS_GROTTO` and `FANTASY_DEEPSLATE_ABYSS`, each inheriting Terra's `CAVE` and `BASE` abstractions and registered as weighted destinations in the native `LAND_CAVES` cellular extrusion. Crystal Caves use ancient-cave/deepslate palettes, crystal clusters, ceiling-anchored crypts/halls/catacombs and native glow-lichen, spore-blossom, glow-berry and dripleaf features. Moss Grotto uses the native lush-cave palette, water pools, azalea landforms, moss, vines and dripleaf. Deepslate Abyss uses ancient-cave/deepslate palettes with fossils, suspicious deposits, trial-ruin remnants and underground landmarks. These are configuration-level additions; runtime cave selection, carving continuity and landmark placement still require sampling.

Surface landmarks now use denser PADDED_GRID regions: ordinary roots have 320–640 block active regions with 64–96 block gaps; ancient-city districts remain intentionally rarer at 2048/512. Cave landmark regions range from 192 to 384 blocks with 64–96 block gaps. This reduces the distance between discovery opportunities without claiming a measured runtime placement rate. Stage 50 locks the exact distributor pairs.

Every overlay structure is authored with literal block coordinates so its placement envelope can be statically analyzed. The bounds generator must still prove each profile and the pinned PNX registry audit must confirm every block identifier before runtime enablement.

## Apply

Run `content-pack/apply-fantasy-pack.sh --terra-config PATH` from the candidate checkout. It copies feature, structure and biome assets into the pinned ConfigPack, registers all thirteen fantasy features in their intended biome feature stages, inserts all nine surface biomes into climate distribution, and adds all three cave variants to the native `LAND_CAVES` extrusion. The operation is designed to be idempotent. Surface variants are installed under the matching oceanic, mediterranean and subtropical_humid directories; the cave biome is installed under `biomes/cave/fantasy`.

## Remaining Stage 49 content

This remains a partial content pack, not a completed world generator. Still outstanding: connected village/road networks, additional cave-network variants, connected cave passages and biome-specific underground transitions, ancient cities, broad temple complexes, biome-specific landmark combinations, runtime-verified terrain/continent balance and runtime certification of the inherited spring/waterfall processing. Underground water lakes and streams are inherited from the pinned base ConfigPack; spring and waterfall processing is enabled on highland calcite cliffs through pinned Terra features. All of these water systems still need runtime certification on PNX. The pack must be loaded in the pinned Terra runtime and checked across representative seeds before it can be considered complete.
