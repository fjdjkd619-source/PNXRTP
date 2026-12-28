# V3 runtime/recovery evidence — BENCH-ONLY

Этот follow-up обновляет checkpoint `eb8feb59`, где отдельный recovery ещё
не был подтверждён. Новое доказательство получено оператором стенда, не
запуском Java на Git worker. Nexuz не изменялся.

## Входы и источники

- CI run: **52201134071**, source `cd2499f24de3cdf9b713ff5d97fb2783d9504e55`.
- Core, неизменённый CI: `223f6ecbc18aec985d68cc7f2768dcb26fa3d1f41cb1b23ca18f589cc8c430c8`.
- Raw CI adapter: `9540bb4567c61ae1346a189da3b9aae953f79c6367cb0d0cc71739ea10ac90ff`.
- Actual BENCH adapter: `6119f81dfa64a2b75fdc5583fd38ecb87e6a07375196ee305c6e123c18edebda`.
- PNXRTP 1.5.2: `1f8e7e044a2af067a5fba653b733d4f76e164a765b9cc82a811149fa3d9d85cc`.
- Actual Probe jar: `c1b9aa283f5c810770bfd15c3036f54a2846cb803b8bf8d89aa23ebbc7b2566d`.

`runtime-export/installed-inputs.json` records the exact two legacy BENCH heap
guard classes + marker overlaid onto the CI adapter; every other adapter entry
was byte-identical. Production admission was not tested. This is **not** a
production-compatible artifact approval.

Actual Probe source is `runtime-export/Probe.java`, not the older R16 Probe.
`recovery-source/{PrimaryIdentityAudit,RecoveryPublic}.java` are the actual
later public-recovery helpers. Earlier helper copies under `harness-source/`
are retained only as run-time harness provenance; use `recovery-source/`.
Probe uses read-only access to the existing runtime for journal stats/acks.
Its diagnostic known-placement checkpoint is a separate output.

## Сохранённые доказательства

- `runtime-verification.json`: 120 canonical targets, **1532** byte-identical
  LevelDB records including **1172** subchunks, DONE=2; readback logs contain
  no generation commands/events checked by the archived validator.
- `surface-scope-diagnostic.json`: original full-square PNG assertion failed.
  The square includes 169 chunks, while r100 requests 120. Scoped pixels whose
  current/west/north chunks are all accepted targets match; this is not full
  PNG equality or Bedrock visual acceptance. Original failure stderr retained.
- `recovery-public/recovery-result.json`: actual `new PlacementJournal(wal)`
  on a fresh primary-only copy (WAL + checkpoint, no derived indexes).
  **603063 events / 598759 identities**, full identity equality and canonical
  event-byte digests, 3 target digests/acks, idempotent append without sequence,
  WAL or stats growth, unchanged primary bytes, close and JVM exit **0**.
- Constructor: **595.245416 s**, HWM **465064 KiB**; `/proc` write_bytes
  **27879186432**. Concurrent actor test ran on a different world/WAL;
  no isolated performance claim, and host free memory/disk were not Nexuz limits.
- `resource-verification.json`: 185 game resource samples, 3 clean game JVM
  exits and clean standalone recovery exit. This is observed RSS/HWM and logical
  disk size, not live Java heap or production cgroup validation.

Full sorted identity digest (both authoritative primary and rebuilt backend):
`ae56b3be2b5a9c4d22d03647226bc43d85db4cb46d1a8ead2e4832c386e82d23`.
Git worker independently streamed both full gzip exports, checked strict sorted
unique identities, counted 598759 each and reproduced that digest.
`offline-identity-recheck.json` records this; it is not a new constructor run.
The full external dump count/digest can be repeated without Java:

```sh
gzip -dc "$EXTERNAL/recovery-public/primary-identities.sorted.gz" | sha256sum
gzip -dc "$EXTERNAL/recovery-public/backend-identities.sorted.gz" | sha256sum
gzip -dc "$EXTERNAL/recovery-public/primary-identities.sorted.gz" | wc -l
gzip -dc "$EXTERNAL/recovery-public/backend-identities.sorted.gz" | wc -l
```

## Воспроизведение

The Git checkpoint is source/text only. External immutable export:
`/work/bots/pnxrtp-md/bench152/history-v3-export.tar`,
SHA256 `0decc91e8276b2e39234e26e7180c414b16656e59c5e81d0ee77f76cca91984f`.
It contains JARs, worlds, primary-only recovery input, PNGs, diagnostic singleton
checkpoint and both complete sorted gzip identity dumps. These are intentionally
not in Git. `runtime-export/SHA256SUMS` is the original complete external manifest;
`SOURCE-SHA256SUMS` describes only the saved source/text subset.
No private runtime configuration was copied into Git.
The scoped `.gitattributes` preserves original text/CRLF bytes and two trailing
spaces in captured map log summaries; source subset hashes must survive checkout.

On a separate sandbox with an extracted export (`EXTERNAL`), Python 3 + Pillow:

```sh
python3 runtime-export/acceptance-source/verify_radius_v3.py "$EXTERNAL" 100
python3 runtime-export/acceptance-source/verify_resources_v3.py "$EXTERNAL"
```

These validators write derived reports into the external directory: use a copy,
not the sole immutable artifact. Git worker repeated both on temporary copies;
their output JSON matched the accepted runtime reports exactly.
The simpler `verify_history_v3.py` requires only Git's TSV and Python stdlib;
it does not itself test separate recovery.

Actual historical launch, cwd `/workspace/srv152history3`:

```sh
/workspace/jdk/bin/java -Xmx8g \
  -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -jar powernukkitx.jar
```

The actual radius harness was `python -u /workspace/bench152/run_radius_v3.py`;
it delegates to the archived V2 body with V3 paths. **Do not rerun on the old
world/WAL.** Fresh world preparation, exact binaries/addons/pack and independent
rollback are prerequisites; archived scripts have fixed historical `/workspace`
paths and are provenance, not a deploy installer.

Public recovery runner is `recovery-source/run_public_recovery.py`. It expects
compiled helpers under `history-v3/recovery-classes`, Java 25 and pinned adapter/
Core. Compile `PrimaryIdentityAudit.java` and `RecoveryPublic.java` together:

```sh
javac -cp "$BENCH_ADAPTER:$CORE" -d "$CLASSES" \
  runtime-export/recovery-source/PrimaryIdentityAudit.java \
  runtime-export/recovery-source/RecoveryPublic.java
```

The runner's exact historical command, deadlines and primary hashes are saved
in `recovery-public/recovery-result.json` and `primary-input.json`. It refuses
existing scratch/output directories and uses a copied primary; no experimental
or grouped recovery flag. Adapt paths only in a new scratch reproduction.
No Java build or constructor was rerun for this Git save.

Clean-primary success does not prove torn-tail/power-loss recovery, actor/entity
projection, lighting/NBT/ticks, Bedrock login, two-player or long-load acceptance.
**BENCH-ONLY. Не ставить эти JAR/Probe/heap override на Nexuz.**
