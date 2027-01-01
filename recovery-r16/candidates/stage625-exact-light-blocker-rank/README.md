# Stage625: prioritize actual missing native lighting dependencies (isolated)
## Evidence before changing scheduling
Stage620 raw server artifacts 18382968896 (seed20261228, job164413149189)
and 18383638764 (seed999, job164413149496) were independently examined.
This is a position-window diagnostic, not exact clock alignment: include
actual connected flying server samples x >=130 and x < client fast-flight
end x minus 2, both players. Count every logged hole observation, not unique
chunks or elapsed duration; co-travel samples may contain the same coordinate
twice. The probe samples state, demand and first native dependency separately,
so races/ambiguities remain. All rows parsed. Results:

|seed|arm|player samples (both)|hole observations|with COMPLETE demand|NEEDS_LIGHTING|of those wait neighbor state5/8|LIGHTING|COMPLETE|POPULATING|NEEDS_COMPLETION|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|20261228|off|44|212|210|98|86|52|42|20|0|
|20261228|on|68|168|160|112|74|32|10|14|0|
|999|off|48|160|150|126|98|18|10|4|2|
|999|on|36|104|100|82|66|4|12|6|0|

Note 620/644=96.3% already held native COMPLETE demand; 324/644=50.3%
had first native dependency sampled at state5 required state8. Many others
are already lighting or at COMPLETE but awaiting publication/send. No evidence
that dropping accepted distant demands helps; those can own live source
dependencies and transactions. Native manager source pinned in parent:
src/main/java/org/powernukkitx/level/generator/ChunkGenerationManager.java
blob 70a43c222de99969ea09483b9f347b6463a44bd7. Its independentStage only
exempts specific population/CFRD tasks, never native state8. The state8
dependency predicate requires all loaded non-discarded 3x3 neighbors to meet
native state >=8. A loaded state5 neighbor is an actual blocker. Existing
Stage620 selectBlockers examines the 1-ring of *every* retained unfinished
near root. It ranks broad state<8 overlap, even when the pending root is not
state8 or lacks that dependency. It only selects <=4 targets with one-per-
distinct-center reservation. Stage620's extra 2..8 unresolved anchor cohort
is disabled in BOTH arms here (same source helpers, no other behavior change).
Stage620 had positive actual preferred dispatch proof but both native strict
motion gates failed with mixed rates/coverage; no promotion.

## Candidate
Common bounded sample (at most existing two centers, eighteen near roots,
100ms refresh) computes broad legacy order and one exact state8->5 neighbor
vote order. Re-sampled state5 must still be loaded/valid to vote. The candidate
uses exact votes ahead of broad overlap after both active players have spawned.
No vote => legacy order identical. Initial joins remain legacy. Keep the 4
cap, existing one-per-center reserve and broad secondary order; no actual
request, lease, anchor acceptance, source geometry, completion/readiness or
lighting change. Same original scoring, native CAS and 1/8 oldest fairness.
The only difference between arms is exact rank flag default false. Both use
the same frozen Stage620 adapter transform and native core bytecode pins.
The trace reuses selected actual certified source sets already in the weighted
map; a new target must have been omitted in legacy ordering, recorded native
state8-to5 neighbor votes and remain state5. Actual finite score and post-CAS
native submit marker for state0/2 work in its certified source/ring required;
preferred lane must appear in real motion window, control must not select new
targets. This is correlated dispatch evidence, not proof of causal speed.
All proofs advisory; native live validity retains authority.

Contracts test legacy omission case, no vote fallback, state6/unloaded exclusion,
signed coordinate edge, cap and per-center fairness. Run original Stage379,607,620
and additional Stage625 contracts. Source/adapter pins, workflow/YAML/Python
syntax checked; local Java compile unavailable (JRE only), actual Java25 CI
must compile and execute contracts. Both native seeds in exact 3CPU/6GiB/no swap
3328MiB fixture, original native strict dual rates/near coverage/TPS,
real client identity/inventory/cold/raw/ACK and cgroup safety. Candidate must
satisfy strict near coverage and no regression, not just throughput. If omitted
target witness or preferred motion dispatch absent, inconclusive. Do not select
or deploy candidate unless both strict native gates and all user acceptance
checks pass. No Nexuz or mobile claim.
