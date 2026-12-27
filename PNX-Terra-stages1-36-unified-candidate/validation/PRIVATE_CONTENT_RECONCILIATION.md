# Reconcile rich R16 source with the repaired phone pack, without publishing private artwork

Source A: the user-supplied Fantasy-R16-config-pack.zip (SHA-256 90df084b0c5b7dd83de68cf047bcdbf88dd2eb1028f7e9808970d813f7cd05b5), content tree 8c5ba0a2dc72a7b1e5078095abf6d5372678b4a78e56437c37e231ed48501e06. Source B: separately authorized private GitLab project 90631518, commit 44acd2934ee3543b63805b70124fcc678bbf3204. These are not interchangeable release artifacts. Among 1,545 input files 1,213 are byte-identical. All 169 named Fantasy scripts differ, 143 feature distributors differ, 20 biomes differ. Preserve the 20 phone biome files: historical malformed palette shapes reappear if they are overwritten. Matching URLs, file names or green historical CI are not acceptance.

**Rebuild privately from authorized inputs only.** Extract the supplied ZIP into a private directory with pack.yml at its root, make a clean separate Core checkout at 94366754702c88cdeea4a2f6316a6785c1099251, and use an authorized existing clone containing the GitLab commit:

```sh
python3 validation/compose-private-r16-source-candidate.py \
  --base /private/phone/OVERWORLD --git /private/fantasy-pack \
  --core-source /private/PowerNukkitX-pinned --output /private/new-candidate
```

By default, every changed script AND its corresponding changed feature are required, identified from the real feature→structure reference. Try one phase with repeated `--root fantasy_ancient_city --root fantasy_archery_range`. A partial selection is explicitly disclosed, never counted as a complete pack. Git object contents are read at the pin independently of dirty worktrees. Production and existing input paths are never used as outputs. The tool writes a private 169-entry per-root decision matrix, full audited inventory and a new 391-root catalog. Subsequent stages must still compile every input, verify registered materials/NBT and check real terrain and WAL bounds. **Do not install the phone catalog or certify the phone's 80-block reach on these assets.** Large city alone needs ±85; giant islands may exceed this. Neither source satisfies the user's artistic requirements just by having more files or more blocks.

For the selected pair, regenerated candidate tree e6991d91fc35f712be7b7746eb9d1ce0e968fb5e2e5a5714f38dd67344cd00c7 (two scripts + two authentic feature configs), all 20 phone biome repairs retained, 391 profiles/0 deny-all. All 626 executable/schematic literal states in the inventory resolve using the actual pinned Core and adapter. The city has a 171-block span and matching width 4096/padding 256; the fixed archery range is 33 blocks wide with width 1088/padding 128. These features still only sample surface/support at their anchor; full slope, water, inter-type collisions, indoor access, natural placement and player approval remain unproven. Do not copy all prior artwork over the phone versions automatically: 141/169 older files are smaller, which does not establish better or worse geometry. Record comparisons and select or redesign by actual evidence per root.

Keep both source packages, generated content, inventories and private GitLab export in private storage. This repository contains tools, measured aggregates and hashes, not the licensed or private inputs.
