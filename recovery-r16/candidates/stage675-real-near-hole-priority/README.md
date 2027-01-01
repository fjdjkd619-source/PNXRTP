# Stage675: current near-hole priority, actual Nexuz baseline

Stage671b real walk sustained 0.323 new used chunks/s with 30 seconds in void and near coverage 6/9. Ready-to-prepare p50 20 s / p90 59 s / max 127 s after join. Not a diagnosis of the separate durable target failure. This experiment targets existing rank in refill only, to reduce current player-visible starvation by distant old pending views.

Exact frozen core from Stage671 production build: SHA256 0d0049bd76811b4491a86db4740227f48ca1309b8ed37294bfa732698fd6651f, native manager 5c5db3273999cd00ab9309082ca6972a9b12101396e245f5423a226a91742f6c. Injector requires exact manager and original ScopedViewReadinessPriority/Snapshot hashes, exactly one native live/score/interleave in refill, verifies all other method canonical byte images unchanged. No readiness state, barrier, radius, load/retention, demand creation, publication, lighting, journal, structure/geometry, or original 1/8 age-fairness changes. Reads physical non-discarded existing loaded views only, original registry root intersection with current 3x3 of at most 2 connected players. Focuses an existing physically incomplete root or a state8's actual physically loaded under-state8 neighbor; no synthetic root or native request. No complete-demand requirement (actual bench could have zero while views absent). No candidate when no retained existing hole. Default OFF; ON via `-Dpnxterra.nearHoleFocus=true`, sampled `P121_STAGE675_NEAR_HOLE` trace with `-Dpnxterra.nearHoleTrace=true` or existing measurement flag. No fixture auth code.

Local Java25 compile, exact injector verification, native class linkage with `-Xverify:all`, and 9 rank cases passed. Performance and full runtime correctness not yet tested, no release claim.

## Building an isolated kit

Build and verify usual Stage671 production core first (including Stage292, Stage561 and startup dependency). Then:

```bash
Q=recovery-r16/candidates/stage675-real-near-hole-priority
mkdir -p build675/injector build675/overlay build675/test
javac --release 25 -proc:none -cp ready/powernukkitx.jar -d build675/injector "$Q/InjectNearHolePriority.java"
java -cp build675/injector:ready/powernukkitx.jar InjectNearHolePriority ready/powernukkitx.jar build675/overlay
javac --release 25 -proc:none -cp ready/powernukkitx.jar -d build675/overlay "$Q/NearHolePriority.java"
javac --release 25 -proc:none -cp build675/overlay:ready/powernukkitx.jar -d build675/test "$Q/NearHolePriorityContracts.java"
java -Xverify:all -cp build675/test:build675/overlay:ready/powernukkitx.jar org.powernukkitx.level.generator.NearHolePriorityContracts
python3 "$Q/apply-overlay.py" build-candidate/production-candidate-core.jar build675/overlay build675/production-candidate-core.jar
```

This verifies Stage671 separately and Stage675 jar delta exactly one changed, three added classes, all other entries byte exact. Use explicit ON on the separately disposable actual test kit, recompute all engine hashes and manifest; do not overwrite existing kit. Real paired baseline/ON must compare initial spawn, grounded walk with normal client, near 3x3 min and hole durations, rolling native used chunk/s, readiness/lighting, server TPS, durable close/reopen and block hashes. Neither this patch nor its tests resolves or waives durable failures or permits entities to act through missing chunks. No unverified optimization accepted.
