# Stage744 actual live extrusion range diagnostic — independent audit

Run 53237820942, head 7a3bc8442d676b037adfcb908774aba8bb085f94. Artifacts:
- seed 999, 18441451891, SHA-256 ebef873130abafc136adbe42ae8f75e52b863ab4d7a8b58c1035f9283e0dad25
- seed 20261228, 18441856078, SHA-256 13a44246950d3697ca41f177367cadadff91951ba643837d37fada412308d9ee

Both archives CRC-tested, original frozen Stage703 archive/inner SHA-256 verified. Re-run `python3 independent744.py <directory>` with those two evidence archives stored as `999.zip` and `20261228.zip`, plus `frozen-inner.zip` from artifact18424709368. Java runtime able to execute pinned actual certificate helper required. The report is deterministic; it independently parses actual server rows (not reusing Stage744 parser), recomputes phase overlaps, matches original strict reports without waiving them, checks exact old/new jar file entry bytes and actual certificate predicates, and checks prior ACK retention. Both actual diagnostic reports positive; both original native strict exits **1/red**. No selection, no speed claim, no Nexuz, no phone acceptance.

## Actual bounded live observations

All eight fresh/cold arms complete actual client motion, clean exit0, no durable/raw/WAL error, 0 OOM kills. Exact provider sees 12 ordered live ranges:
`[-7,49),[-7,49),[-7,49),[-7,49),[-64,7),[-7,49),[-7,49),[-7,49),[-7,49),[-64,62),[-64,7),[-64,7)`.
Every observation outside [-64,62) returned identical original input reference; every inactive sample is outside this actual contiguous union. No refusal/unknown shape across all 1,881 samples. Each worker in each process consumed exactly eight startup samples; independent paced movement count stayed below its limit. Note observer is bounded/time-paced; observed share not a representative call-distribution estimate.

| Scope | Outside live union and original return unchanged |
|---|---:|
| All observed | 1006 / 1881 (53.48%) |
| All marker-armed observations | 926 / 1753 (52.82%) |
| True common walking phase wall overlap (100ms margin) | 411 / 792 (51.89%) |
| True common sprint phase wall overlap (100ms margin) | 400 / 724 (55.25%) |
| Both common moving phases | 811 / 1516 (53.50%) |

Individual moving-phase shares: 44.12–60.44%; 63–104 actual samples each. These are counts of observed identity-unchanged calls with live inactive ranges, **not bypassed calls, throughput, CPU saving, or speed improvement**. Stage744 always ran the original full 12-rule loop.

Fresh common native raw+ACK exact: seed999 107, seed20261228 140; zero raw or ACK differences. Cold retained prior ACKs exactly:
- seed999 OFF159, ON130; new139 and103 respectively.
- seed20261228 OFF142, ON186; new72 and51 respectively.
All four stopped-state before/after hashes preserved, same prior ACK digests. Native raw overlap from fresh to cold was zero in each arm, so this is not physical cold cell replay proof. Natural specific close witness absent in both seed jobs. Strict motion still red: seed999 five issues, seed20261228 eight issues (near9/actual co-travel/receipt/gait/TPS/health gates). No acceptance waiver.

Exact addon SHA 112e1e4b569ba473a673739c5e01aff893047398741d5eddc8c5944eebf18eec, 32 entries; modifier only provider plus three diagnostic classes. Exact final adapter entry maps both seeds have 6,340 identical files; backing archive SHA differs due packing metadata, each actual job uses its own pinned adapter SHA in all arms. Exact final delta vs frozen adapter: selected sparse verify-only classes plus two explicitly certified identity classes, no unrelated file changes. Actual Java certificate helper rerun on each archived adapter under `-Xverify:all` for repacked and superseded observer tree, both old/new only contracts pass. Original exact core and content packs retained; no subsequent production selection.

## Ownership decision: no Stage750 shortcut from current evidence

Expanded frozen whole-kit constant-pool audit (`mutation744.py`, exact 42 jars/51,151 classes) found **zero direct calls** to `Range/ConstantRange.multiply/add/sub/setMin/setMax` across the kit. This is stronger negative evidence for direct mutation, but is not receiver provenance or reflection proof. Nine class images directly reference the mutable config-loader registry registration API (including duplicate copies in separate jars). TypeLoader lookup is dynamic; raw config, generic loader dispatch, reflection and owner lifetime still need proof.

The exact original bytecode concretely permits aliasing:
- `BiomeExtrusionTemplate#get` gets its private List field at offset 9 and hands that same reference to the provider constructor; constructor offsets42–44 store the incoming list unchanged. No ownership token/transfer/immutable wrapping.
- `ReplaceExtrusionTemplate#get` gets inherited protected Range at offset9 and hands it to ReplaceExtrusion constructor, which stores the same reference unchanged (offset10–11).
- `Range` interface publicly exposes five mutators; exact ConstantRange implements them with direct mutable min/max writes. Original provider publicly accepts arbitrary mutable list. A list `set` is not caught by ArrayList structural modCount; a constructor-only union or size/modCount guard would miss it.
- Exact GenericTemplateSupplierLoader invokes supplier, ConfigLoader.load, then ObjectTemplate.get, and exact ArrayListLoader/RangeLoader allocate fresh objects. That is plausible loader ownership, not a proof of all runtime registered loaders/preprocessors/reflective reads or template retirement. Direct closed-kit caller count alone does not establish no foreign alias or mutation. Existing local actual-class contract proves late mutable list/range changes affect original output.

No cache, fast-return, runtime mutation suppression, or global bound change is proposed as safe now. A *future explicit construction* path has a tractable proof target: a separate private owned provider path, with immutable ordered tuple and private final scalar ranges minted directly at an exact audited loader boundary, not a snapshot of a caller's existing mutable objects. Own data must never be exposed to a mutable template/foreign caller; unknown provider/range/loader types and all existing public mutable constructors must remain original-path. Do not silently seal an existing alias or globally change Range behavior. Only then derive half-open union from the owned values; invoke original ordered/tag/noise/replacement path otherwise. Prove loader registration and publication, no retained mutable alias, exact constructor/config/exception order and foreign/mutation fallback before implementing; cold reload must construct independent owned provider state. A versioned alternative requires complete list and range mutation invalidation (including set/iterator/sublist/replaceAll/sort), synchronization and no foreign raw alias; no such evidence currently. Per-call re-reading all 12 live bounds is safe diagnostic observation but duplicates work, not the desired optimization.

Current decision: retain Stage744 as diagnostic evidence only. Do not select or claim speed on both strict-red runs, and do not implement a stale bounds shortcut.
