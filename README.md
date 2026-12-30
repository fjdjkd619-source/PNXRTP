# PNXRTP R16 | Luminara Storybook 2.1

Original standalone resource-pack update, for Bedrock 1.26.60. Separate from source freeze V2.0 `91ad3c107765fe751db644be2880f71060cdd041`; do not overwrite that checkpoint.

## Download

`resource_packs/PNXRTP-Luminara-Storybook-2.1-BEDROCK-1.26.60.mcpack`

SHA256 `3fa58ff1a2a625aceb69d1511dab8ef0e628e04db4b764cd7971ea0b018b8304`, 3,486,722 bytes. Same Storybook header UUID `b7bcffc0-f5c1-4f5c-b3e6-fac3ff58d8eb` with higher version 2.1.0, module version also 2.1.0. Minimum engine 1.20.0. Use only one Storybook version in the active server directory. Do not mix V2.0 and V2.1 or the three old overlays in the first clean test. Retain prior archives outside active resource_packs, never delete saves or owner-private Pastel. Restart server normally and accept updated pack. Verify actual version downloaded by client. If a stale server-resource cache is observed, remove the specific stale server pack through Minecraft's own storage settings and reconnect; do not delete worlds. The user already received V2.0 for testing; V2.1 is an independently frozen broader candidate, not an automatic server update.

## What's new since V2.0

- 400 block variants (+54), 351 entity atlases (+180; individual variants/layers included), 97 inventory icons (+42), 850 regular ZIP entries. Exact diff: **276 new, 0 removed, 30 changed (manifest, 16 woven wool replacements, 13 creature sprites), 544 unchanged**. 118 native TGA bindings total.
- Actual P121 test-package content audit: 607 TerraScript files and 544 distinct literal Minecraft identifiers across the TerraScript/YAML pack; see `release/r16_material_literal_audit.tsv`. These are reference counts, not generated-world occupancy. It informed the high-priority new architecture materials: pale moss/hanging moss/carpet side, quartz bricks, smooth basalt, copper patina series, gold and iron, glowstone, sea lantern, lantern/soul lantern, magma, bookshelf/occupied+empty shelves, bone, all 16 woven wools, pink petal groups, mushrooms, wrought bars, obsidian/crying obsidian, gilded stone, bamboo and kelp. All selected bindings are actual 1.26.60 paths. No vanilla model/terrain atlas override is added.
- Modern exact adult pig.v3/cow.v2,cow.warm,cow.cold/rabbit.v2/chicken.cold UVs. Farm and wild variants, horse v1/v2 with distinct coats (base equipment UV kept transparent), donkey, mule, skeletal/zombie horses, fox sleep poses, sheep fleece, turtle, parrot, sea creatures, glow squid, allay, bat, camel, llama, happy ghast, armadillo, sniffer, nautilus/zombie, camel husk. Neutral dye-mask on tame cats/wolves (adult 4 / baby 1 base alpha, collar 255), sheep adult/baby alpha classes, glow squid native 90. No copied source raster masks.
- Regional villager and zombie villager robes, separate profession overlays with distinctive embroidered symbols, proper ordinary/animated vanilla geometry and texture dimensions; profession-specific hats (only mapped regions, faces unobscured), native TGA masks as applicable. Existing level badges/default overlays may remain vanilla. No new gameplay mechanics.
- New armored item icons, codex/paper/maps, echo shard, coal, dye, spyglass, totem, lamps, nuggets. Dyeable leather item TGA icons keep neutral dye regions alpha255 and intrinsic leather trim alpha3; chestplate native grayscale PNG retained as dyeable base. Actual armor meshes/materials still vanilla.

## Evidence & limits

- Exact target reference: [Mojang bedrock-samples v1.26.60.5](https://github.com/Mojang/bedrock-samples/tree/15701fa9c13923f12662984c32c124327e40e3d3). Terrain atlas blob 4cd6771474fd7c2d6a22cb0eaea5878e7363a194, item atlas blob df5ce661c9d8f20da62f7486712e574b1af95dc1. Lantern-carried item paths verified via terrain atlas mapping. All **276 added physical names/extensions** fetched and pinned against target (including corrected leather TGA paths), and **96 used UV reference model files** fetched from target and matched exact local source references; see the two binding TSVs. Numeric UV layout contracts only, no vendor source model file or third-party bitmap copied.
- ZIP assets 850 unique/safe/regular/CRC-clean. No same-stem PNG/TGA duplication. Deterministic independent rebuild produced identical archive and metadata. Exact source asset paths, atlas proportions, native TGA tint/emissive classes, opaque/transparent leaves, 16 terrain wrap seams, 3-frame lantern/magma and 5-frame sea-lantern animations, original aquatic frame counts validated. Actual 3×3/UV asset previews are not game screenshots.
- Decoded RGBA amount ~68.7 MiB before mipmaps; compressed size ~3.49 MB. Actual GPU/RAM/FPS depends on client loading; unmeasured.
- V2.0 source and the three original packs remain byte-for-byte unchanged. No server, engine, Terra, content-pack or user-world changes. No private Pastel raster copied/published.
- Native Bedrock client verification still required for actual material/tint/dye/emissive layers, animation, item icons, server pack negotiation/cache, visual quality at normal distance, and FPS. Selected-resource scope; not every vanilla resource. Complex tropical-fish dye patterns, specialized sulfur-cube behavior/effect layers, some equipment/decor overlays and miscellaneous mobs/items remain default until correct contracts verified. A static pass isn't a promise that every shader behaves identically on every client.

## Reproduce

Python + Pillow + NumPy; no bitmap source inputs required.

```sh
python src/build_pack.py build/fresh resource_packs/PNXRTP-Luminara-Storybook-2.1-BEDROCK-1.26.60.mcpack build/assets.json
python src/validate_pack.py resource_packs/PNXRTP-Luminara-Storybook-2.1-BEDROCK-1.26.60.mcpack build/assets.json build/validation.json
python src/preview_v21.py resource_packs/PNXRTP-Luminara-Storybook-2.1-BEDROCK-1.26.60.mcpack build/assets.json build/previews
```

All art authored in deterministic local code with texture coordinate facts from the exact game sample reference. Minecraft reference files remain licensed under Mojang's EULA; no such vendor file included. Preserve all applicable project and game license conditions when distributing original pack.
