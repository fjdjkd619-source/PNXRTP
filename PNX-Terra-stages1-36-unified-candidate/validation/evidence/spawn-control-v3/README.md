# Closed-primary analysis: 87 spawn-control mismatches

This is a **known-failing content result**, not acceptance of the generator or
the actor fix. No pack, witness, world, running server or journal was modified.

## Inputs

- Native diagnostic control: `bench152/spawn-control-v3`, seed `20261220`.
- Pack SHA-256:
  `87245c3a9f240e041f3b9ebe2bf16a0a61623dab0d4ea468e396f4c2a6f75144`.
- Closed archive SHA-256:
  `421b7ecf7a4f5134f4c68b56cc9344290f78cd14e5d6f96ea62ce5b899384aed`.
- Witness TSV SHA-256:
  `8d505fad0c9d1ea1153f58840e060a56487ea35017b729737184e0c516925a97`.
- Unmodified authoritative CI-v3 adapter SHA-256:
  `9540bb4567c61ae1346a189da3b9aae953f79c6367cb0d0cc71739ea10ac90ff`.
- Unmodified authoritative CI-v3 Core SHA-256:
  `223f6ecbc18aec985d68cc7f2768dcb26fa3d1f41cb1b23ca18f589cc8c430c8`.

The refreshed archive was copied after its closure; its SHA matched the bench
owner's completed `SHA256SUMS`. Only the closed primary WAL and checkpoint were
extracted. Derived indexes were neither opened nor rebuilt.

## Reproduction

Compile `validation/QueryWitnessJournal.java` with JDK25, `--release 21 -g
-parameters`, against the exact CI-v3 adapter/Core pair. Run:

```sh
java -Xms128m -Xmx2g -cp "classes:$ADAPTER:$CORE" \
  org.powernukkitx.terra.crosschunk.journal.QueryWitnessJournal \
  "$CLOSED_WAL" "$SPAWNCHECK_TSV" > official-winners.tsv
```

The helper uses the official `JournalCheckpoint.readEach`, verifies every WAL
frame's CRC32C and sequence, and invokes the actual `PlacementJournal.decode`
without constructing a journal. It retains only the complete ordered write and
tile-intent subsequences at the failing witness coordinates. Unrelated cells
cannot affect per-cell `PlacementProjection.resolve`, so this bounded cropping
preserves the official result at each requested cell. State identifiers are
decoded using the official native `PnxBlockStateCodec`.

## Result

- Validated checkpoint watermark: **450000**.
- CRC-valid WAL frames after compaction: **49595**.
- Decoded logical events: **499595**; committed placements: **496184**.
- Matching cropped records: **79**; writes: **114**; tile intents: **0**.
- Failing witnesses: **87**.
- **87/87 actual native identifiers equal the official primary winner**.
- **0/87 expected identifiers equal the official primary winner**.

There is no evidence of a post-finalization native overwrite at these 87
coordinates: the observed result follows the existing journal arbitration.
This does not prove absence of an ordering defect at other coordinates.

The two distinct content causes are:

1. **61 cells have no layer-zero spawn-root write.** All expect AIR. The wrapper
   clears a cell only when `getBlock(...) != "minecraft:air"` in its generation
   read view. A cross-anchor decoration can therefore occupy a cell for which
   the wrapper never committed a competing AIR write.
2. **26 cells have the exact expected spawn-root write, but lose to a lower
   stable placement ID.** The root contributes 19 grass-block, 3 gravel, 3 AIR
   and 1 cobblestone writes at these coordinates. `PlacementProjection` chooses
   the lowest stable ID across roots, not the last feature stage.

The spawn root ID is
`0f32c6a1075dadee90e181b678e96c5921cc2e87d50f25f5cab205744f8b04d4`.
All 26 competing winning IDs compare lower. No IDs were searched for or changed.

The claim in the pack comment that a final stage alone prevents trees/flora from
covering the entrance is therefore insufficient under the current journal
contract. Deferring all early native writes would not repair these 87 primary
winners. A separately reviewed native generation exclusion/reservation policy
is required; neither witness relaxation nor actor/NBT deletion is a fix.

## Evidence and limits

`official-winners.tsv` includes the exact cropped committed writes (canonical
state payloads), source keys and all 87 official/expected/actual comparisons.
It is closed-primary evidence, not an actual in-memory tile capture.

The control finished 49/49 DONE and finalized 36/36, but passed only 1005/1092
witnesses. It did not reproduce the old tile conflict. The PR remains draft;
the independent fresh actor-candidate run and native content/save/reload
acceptance are separate work.
