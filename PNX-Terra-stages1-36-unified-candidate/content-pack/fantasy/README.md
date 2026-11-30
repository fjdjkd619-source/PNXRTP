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

Seven fantasy biome definitions now cover three pinned temperate environment families plus a dedicated underground crystal-cave biome. The cave biome inherits Terra's `CAVE` and `BASE` abstractions, uses the pinned ancient-cave/deepslate palettes, and is added as a weighted destination in the native `LAND_CAVES` cellular extrusion. It scopes amethyst clusters, crypts and large halls to cave volumes rather than relying only on surface-biome locators. The biome also reuses Terra's native lush-cave water pools, glow lichen, spore blossoms, glow berries and dripleaf features to create a living crystal-cavern ecosystem. The six surface variants cover three pinned temperate environment families: the original oceanic Crystal Highlands, Ancient Highlands and Enchanted Grove; Mediterranean variants of both highland biomes for the dry temperate highland climate buckets; and a subtropical-humid Enchanted Grove for temperate lowland buckets. Each variant inherits the matching upstream environment profile while preserving its intended terrain sampler (EQ_MOUNTAINS, EQ_ROCKY or EQ_MULTI_TERRACED_LAND). All retain land carving, cave and USE_RIVER integration. The four highland variants also invoke Terra's pinned `TRAVERTINE_WATER` preprocessor and `TRAVERTINE_WATERFALLS` postprocessor. Rare calcite cliff faces become eligible for spring-water placement and adjacent waterfall decoration; this reuses the upstream ConfigPack implementation instead of introducing custom fluid placement. The base biome's underground-water lake/stream preprocessors remain inherited, so the fantasy overlay does not replace or bypass the core hydrology pipeline.

Every overlay structure is authored with literal block coordinates so its placement envelope can be statically analyzed. The bounds generator must still prove each profile and the pinned PNX registry audit must confirm every block identifier before runtime enablement.

## Apply

Run `content-pack/apply-fantasy-pack.sh --terra-config PATH` from the candidate checkout. It copies feature, structure and biome assets into the pinned ConfigPack, registers nine fantasy features only in their intended biome feature stages, inserts the six surface biome definitions into climate distribution, and adds `FANTASY_CRYSTAL_CAVES` to the native `LAND_CAVES` extrusion. The operation is designed to be idempotent. Surface variants are installed under the matching oceanic, mediterranean and subtropical_humid directories; the cave biome is installed under `biomes/cave/fantasy`.

## Remaining Stage 49 content

This remains a partial content pack, not a completed world generator. Still outstanding: connected village/road networks, additional cave-network variants, connected cave passages and biome-specific underground transitions, ancient cities, broad temple complexes, biome-specific landmark combinations, runtime-verified terrain/continent balance and runtime certification of the inherited spring/waterfall processing. Underground water lakes and streams are inherited from the pinned base ConfigPack; spring and waterfall processing is enabled on highland calcite cliffs through pinned Terra features. All of these water systems still need runtime certification on PNX. The pack must be loaded in the pinned Terra runtime and checked across representative seeds before it can be considered complete.
