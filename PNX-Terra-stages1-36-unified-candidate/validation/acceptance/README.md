# Terra Runtime Acceptance Harnesses

These are independent Terra/adapter acceptance fixtures. They do not implement, replace, or modify Core Stage 51.

## 1. Generated catalog inside the adapter JAR

After ConfigPack migration and overlay generation:

```bash
python3 candidate/PNX-Terra-stages1-36-unified-candidate/validation/acceptance/verify_bounds_jar.py \
  --adapter-jar artifact-output/adapter/PNX-Terra-1.0.0.jar \
  --inventory "$RUNNER_TEMP/terra-configpack-inventory.json" \
  --output evidence/catalog-jar.json
```

The verifier reflects into the exact JAR, requires at least 228 profiles, requires every post-migration feature root, and checks all 13 fantasy roots for generated static interval proofs. An empty checked-in placeholder catalog cannot pass.

## 2–5. Saved biome IDs, physical structure fixtures, cross-chunk save/reopen

```bash
bash candidate/PNX-Terra-stages1-36-unified-candidate/validation/acceptance/run-world-storage-acceptance.sh \
  --server-jar artifact-output/pnx/powernukkitx.jar \
  --adapter-jar artifact-output/adapter/PNX-Terra-1.0.0.jar \
  --config-pack artifact-output/content-pack/terra-overworld-fantasy \
  --seed 16012026 \
  --output evidence/world-storage
```

The runner compiles a temporary POSTWORLD test plugin, starts an isolated server through the existing Terra runtime smoke, and writes evidence to `runtime-acceptance.json`.

The plugin:
- reads the exact `.tesf` block records for floating island, castle keep, ancient city and underground catacombs;
- preserves last-write-wins semantics for repeated coordinates;
- chooses real adjacent block pairs so writes cross X=15/16 and Z=15/16;
- decodes block states through the pinned PNX block registry/property API;
- saves chunks, unloads them, requires new chunk instances after reopen, and compares encoded block states;
- samples biome IDs from a generated chunk, saves/unloads/reopens it, and compares the actual IDs.

**Scope boundary:** this is deterministic physical replay of the exact ConfigPack structure block records. It verifies PNX block-state mapping, chunk-boundary writes, chunk storage and biome-ID persistence. It does not prove that Terra's probabilistic feature distributors select/place these roots in normal terrain, nor does it test WAL crash recovery, idempotency, or Stage 51. Those remain separate acceptance gates.

## 6. Artifact provenance

Capture after all overlays and JAR packaging:

```bash
python3 candidate/PNX-Terra-stages1-36-unified-candidate/validation/acceptance/provenance.py capture \
  --candidate candidate --pnx pnx --terra terra --adapter adapter \
  --config terra-config --artifacts artifact-output \
  --expected-candidate-head "$CANDIDATE_HEAD" \
  --manifest artifact-output/provenance.json
```

Then run the same command with `verify` to recompute and compare all source, overlay, ConfigPack and JAR hashes.

## One-command orchestration

After the pinned checkouts, overlays, ConfigPack migration and JAR packaging are ready, run:

```bash
bash candidate/PNX-Terra-stages1-36-unified-candidate/validation/acceptance/run-acceptance.sh \
  --candidate candidate --pnx pnx --terra terra \
  --adapter-checkout adapter --config-checkout terra-config \
  --artifacts artifact-output \
  --inventory "$RUNNER_TEMP/terra-configpack-inventory.json" \
  --seed 16012026 \
  --expected-candidate-head "$CANDIDATE_HEAD"
```

This runs the JAR catalog gate, isolated world-storage harness, provenance capture/recheck and final artifact checksum generation. It writes all evidence below `artifact-output/acceptance/`.

## Acceptance policy

- A source-level check is not a runtime PASS.
- A report is accepted only when the harness actually ran and wrote its evidence JSON.
- These harnesses do not touch Core Stage 51 files.
- Changes are isolated on `terra-runtime-acceptance-latest`; no merge into `R16` is performed pending Core and QA coordination.
