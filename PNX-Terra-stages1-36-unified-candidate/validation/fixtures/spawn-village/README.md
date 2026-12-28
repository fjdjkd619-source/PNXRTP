# Audited bounds: pinned R16 spawn candidate

This fixes only two entries in `OrigenBoundsCatalog`; it does not change the
placement guard, fallback sentinel, reach, journaling, heap/admission policies,
any world, or any other structure profile.

## Reproduction

The source fixtures in `validation/fixtures/spawn-village` are exact bytes from
`OVERWORLD-r16-spawn-candidate.zip`, SHA256
`87245c3a9f240e041f3b9ebe2bf16a0a61623dab0d4ea468e396f4c2a6f75144`.
The wrapper's sole nested call is `(0,0,0,"fantasy_village","NONE")`.
The village is unchanged from the accepted fixed R16 source.

Run from the adapter directory with JDK 21+ and Python 3:

```sh
python3 tools/audit_spawn_village_bounds.py --write-catalog
python3 -m unittest discover -s validation -p test_spawn_village_bounds_audit.py
bash validation/build-spawn-bounds-overlay.sh /absolute/path/to/adapter.jar /tmp/spawn-bounds
```

The catalog is generated. After a generic inventory regeneration, rerun the
first command to reproduce these separately audited candidate-specific rows.
Changed fixture hashes stop admission and require a new audit, not a larger
fallback envelope.

## Exact proof

* The original village is 429 literal inclusive cuboids: bounds
  `(-43,-5,-43)..(43,16,43)`, **22,666** block calls. Each forced block call reads
  the old state once in native Terra `016961c19` `BlockFunction.setBlock`.
  Thus the old `±30/y0..6/4043` profile was stale.
* Wrapper bounds: `(-47,-8,-47)..(47,253,47)`. At absolute anchor `(0,66,0)`
  this is Y **58..319**. It has 9,025 columns, eight foundation cells, two
  unconditional surface writes and 253 clearance cells per column.
* Worst foundation cell: three `getBlock` operands, one native pre-write read,
  one write. Lava attains this case. Worst clearance cell: condition read,
  pre-write read, one write. Non-air terrain attains this case.
* Whole root including child: **2,396,241 writes / 4,896,166 reads**, zero
  entity spawns. These are finite audited ceilings, not claimed actual writes
  for the chosen seed. The adapter's additional implicit water-state inspection
  is covered by the write budget, not counted again as a script read.
* Allowed nested IDs are exactly `fantasy_spawn_village` and `fantasy_village`.
  No wildcard. Unknown roots still receive the same deny-all sentinel.

The existing static-profile validator allows exact audited finite budgets;
the 2,000,000-operation ceiling applies to *unverified runtime fallback*
profiles only. Neither that ceiling nor any shared guard is changed here.
The journal's independent 2,000,000-actual-write record limit is also unchanged:
a worst-case placement exceeding it can still be rejected. This profile does
not promise arbitrary terrain will fit admission/journal limits.
The generic coarse analyzer clamps estimates at 2,000,000 and cannot establish
the correct root budget for this wrapper. This separate pinned proof does not
use that clamped estimate.

## Binary and runtime boundaries

The build checks the shipped catalog, profile API and actual native caller
SHA256 before compiling. It compares all catalog records against that JAR:
371 original profiles, fallback, singleton and dependency reach stay equal;
only `fantasy_village` changes and `fantasy_spawn_village` is added.
The ZIP carries exactly `OrigenBoundsCatalog.class`, compiled with
`--release 21`. `provenance.json` pins input, output, API parity and the delta.

The input production JAR SHA256 is
`d0c69956fd676269186a8c1ab711c874e11770e3565ba38de12a5d01fc5ea99c`.
Its exact source commit is unknown; this work does not equate repository HEAD
with that binary. Compatibility is pinned to the three actual class identities.
The test owner must back up the isolated bench adapter, stop it cleanly, replace
only the named class in its existing BENCH-ONLY JAR and verify the entry/hash
delta. Do not install on Nexuz or overwrite PR #7 classes.

Re-test a **new** world; the prior 49-DONE world is a negative control where the
feature was skipped. Require native parsing, all 14 stages, placement without
bounds/budget/admission errors, finalized target chunks, all 1,092 witnesses,
proper save/restart/reload, canonical comparison and an actual map.
These source, unit and ABI checks are not world/Bedrock-client acceptance.
