# PNXRTP R16 | Luminara Storybook 2.0

New independent pack for Minecraft Bedrock 1.26.60, explicitly replacing the visual test stack. No engine, Terra, content-pack or world data in this branch.

## Download and clean first test

`resource_packs/PNXRTP-Luminara-Storybook-2.0-BEDROCK-1.26.60.mcpack`

SHA256 `2b1c99a02e4e1d1104f9ea28b0e6fe2ce1b5fe748deb5f659f70b43c1514776b`, 2,207,714 bytes. Header UUID `b7bcffc0-f5c1-4f5c-b3e6-fac3ff58d8eb`, version 2.0.0, minimum engine 1.20.0. Module UUID differs from header. All former pack UUIDs differ as well.

For one controlled comparison, stop the test server normally; retain the three old archives without modification in a backup folder **outside** the server's active resource_packs directory. Install this single archive in resource_packs (no nested archive, no behavior pack). Restart test server, accept the updated pack download on client, and inspect terrain/mobs. Existing world data can remain in place because this is client appearance only; never change world data for a texture test. If old global/client resources are independently activated, disable those for comparison. If a stale server-resource cache is observed, remove only the specific stale server pack through Minecraft's own storage settings and reconnect. Do not delete world saves. Actual pack negotiation/cache and Bedrock shader behavior remain client checks, not statically proved.

This single pack replaces 572 *selected* texture resources; uncovered resources are vanilla. It does not silently merge or redistribute the private PastelCuteWorld original. Optional later lower-priority private Pastel composition requires separately checking exact client pack ordering and duplicate same-stem PNG/TGA resolution. Don't enable the old three packs during clean first test.

## Why the old visuals were unchanged

Input inspection (all exact immutable):
- PastelCuteWorld: 3,087 archive entries; 1,269 block PNGs, 716 entity PNGs, etc. Its own manifest describes vanilla UV recoloring. No atlas mappings. Critically, regular/tree carried foliage and grass-side in Bedrock use TGA, not just the opaque PNG variant. The user seeing vanilla leaves is consistent with the missing TGA resources.
- Luminara Atelier: 73 block PNGs, no entity remaps; Hearthglass: 4 block PNGs, all overlap Luminara. No terrain/item atlas mappings in any of these. Multiple candidate masters permit overlapping replacements and old flat textures.
- Official Bedrock 1.26.60.5 references specify TGA for drowned, spider/cave spider, enderman, blaze, phantom, magma cube, dragon, etc.; the old PNG-only Pastel source omitted these.

The new single master includes 346 block variants, 171 entity atlas textures (variants included), and 55 item icons, native 43 TGA paths. 64px ordinary terrain, 32px aquatic flipbook cells retaining original frame counts, 2–4× character UV resolution (dragon uses native 256). New original pixel illustrations, periodic terrain grains/strata/pebbles, carved materials, distinct tree foliage silhouettes, tinted and opaque leaf variants, rich grasses, flowers, coral, woods, ores, mob faces with outfit/markings, and loot icons. No additional mesh, material or entity geometry definitions.

## Verification

- Exact target reference: [Mojang bedrock-samples v1.26.60.5](https://github.com/Mojang/bedrock-samples/tree/15701fa9c13923f12662984c32c124327e40e3d3). Terraform/Bedrock path contract checked with the target terrain atlas blob 4cd6771474fd7c2d6a22cb0eaea5878e7363a194 and item atlas blob df5ce661c9d8f20da62f7486712e574b1af95dc1. All selected terrain, item, and entity paths verified; all selected physical file extensions checked. 58 UV source-reference model files (including inherited/armor definitions) were byte-identical between initial 1.26.70.3 sample and exact 1.26.60.5. Removed two out-of-target calcite pillar paths.
- All 574 ZIP entries unique/safe/regular/CRC-clean. No duplicated same-stem PNG/TGA. Both UUIDs distinct and stable; manifest validated.
- Authored packed texture tests: exact target path allowlist, native TGA bindings/grass tint-mask/neutral foliage tint, transparent vs opaque leaf coverage, known emissive alpha classes, original flipbook frame counts, all UV dimensions/proportions in bounds, palettes greater than four.
- 16 representative terrain types checked 3×3 repeat and wrap/internal adjacent edge RGB delta; actual previews derived from final asset bytes. These are asset-level previews, *not* fabricated game screenshots.
- Built twice independently, ZIP and metadata byte-identical. Approx 31.6 MiB decoded RGBA textures before mipmaps; actual mobile performance unmeasured.

## Rebuild

Python with Pillow and NumPy. No third-party bitmap sources required.

```sh
python src/build_pack.py build/fresh resource_packs/PNXRTP-Luminara-Storybook-2.0-BEDROCK-1.26.60.mcpack build/assets.json
python src/validate_pack.py resource_packs/PNXRTP-Luminara-Storybook-2.0-BEDROCK-1.26.60.mcpack build/assets.json build/validation.json
```

Generate in new output directory; build does not overwrite existing output directory. Original illustrative raster artwork generated entirely from local deterministic code; no source Pastel or Mojang image bytes distributed. UV layout data captures numeric mapping contracts from public game model references, not model assets. Minecraft sample files themselves remain subject to Mojang's EULA; none included. Preserve all applicable project and game license conditions.

## Remaining visual gates

Native real-client test required to judge actual terrain tints, alpha/emissive material appearance (esp. TGA creatures), animation, layers, texture cache, visual quality at normal distance, and FPS. Some uncovered adults with unconfirmed modern model variants (e.g. cow/pig/rabbit, sheep), several decorative entities, and vanilla effect overlay layers stay default rather than guessing UVs. No false claim of changing every one of the ~3000 vanilla textures. Broader artistic pass should use the user's new actual screenshots and explicit priorities. Original private PastelCuteWorld preserved SHA256 8a744ea9fd8c403e52be7fcd4457d2b7e593cf606083b10548d49fb5891910b4; old Luminara 123be282ee002af3fe758fc3e4a650a60ab474a0e5ad5963a617189f0d79be61 and Hearthglass 418084fc25c1df2b3f55f2f834aa4a171ad653d26a2ac88973c691a6d2944f23 unchanged.
