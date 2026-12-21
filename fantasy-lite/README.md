# Fantasy ConfigPack Lite (experimental)
Separate branch for stock PNX 3.0.6 / PNX-Terra 1.0.0, Terra 016961c19.
The full Fantasy overlay is preserved. No core, adapter, or workflow changes.

## Build
Requires Python 3, PyYAML, Bash and Git (same tools as the existing pack pipeline).
```sh
git clone https://github.com/PolyhedralDev/TerraOverworldConfig.git base-pack
git -C base-pack checkout 445848bc9f9f28fab1d760f01f9a552d93944681
python3 fantasy-lite/build.py --base base-pack --output Fantasy-Lite.zip
```
Install the ZIP (pack.yml at archive root) in the stock adapter's packs directory,
with other OVERWORLD packs removed from that directory after backing them up.
Use a fresh test world.

## Evidence and limitations
The reported stock adapter log registers Fantasy scripts but fails on
spruce_tree_procedural. The pinned upstream tree contains that script; the
cause of its absence at runtime is not established. The builder checks the
complete script inventory and refuses missing or duplicate IDs.
Stock PNXWorldHandle returns AIR for unrecognized Java block mappings.
The builder removes inline block-entity SNBT from Sponge palette names,
preserving indices and geometry, rejecting collisions. Loot and archaeology
metadata are not guaranteed on stock adapter. No claim of runtime compatibility,
successful spawn, or cross-chunk integrity. Runtime test on stock JAR required.

2026-12-22: actual artifact 17456058844 was inspected and repackaged locally: 437 unique TerraScripts including all 150 Fantasy scripts and spruce_tree_procedural; YAML parsing and ZIP CRC checks passed. Twelve inline LootTable states in four scripts converted to explicit mapped chest/suspicious block states. Stock runtime remains untested (local Java 21 only, no stock server JAR). Loot metadata is lost. No claim that the missing registry entry is fixed at runtime.
