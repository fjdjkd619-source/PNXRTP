# PNXRTP 1.2.0 P121 plugin candidate — 2026-12-30

Scope: independent plugin only, custom P121 kernel API (Java 25). No changes to Terra,
core, adapter, content, user world or live host. Rebuildable JAR is in PNXRTP/dist.
Application runtime verification for the final candidate is in progress; this checkpoint is
not a production promotion.

Exact tested kernel SHA256: 912014e0863a8fda3fe89982ca91fe0c9d562d8284479b7928786ce476de4714
Exact adapter SHA256: af799e4645bce2baa06a22c506e533f2c797d98649dcfbfb84f5bb9d235c980f
Final JAR SHA256: 51eb621df7ec3ea634f00ac01467a135f390d5e9030db16ec09aa8dc4fc9b8e7
Final JAR bytes: 37060. Two clean deterministic builds equal; Java 25 javac Xlint succeeds.

Final contracts: 2021 geometry cases + stationary/teleport, fairness/dedupe, signed world border,
exact optional spawn coverage, LevelDB finalized state and publication hold metadata, version
validation, failure-circuit negative and reset. Exact source is under PNXRTP/src.

Prior candidate SHA 28b191a91b79b33e8cf1f2a23782668ea791fbbfee21073d3baa3f7ab13c44c6:
actual custom P121+Terra command test passed clean fresh and cold processes (both exit 0).
Travel with no players: zero plugin requests; manual spawn radius32 speed4: two plugin
native COMPLETE+lighting/no hold results, zero failures, pending observed ≤1/2.
Cold after restart: three persisted DONE metadata observations and one additional native
completion, zero failures. TPS sampled 20; not a host load/performance guarantee.
See prior-candidate-runtime-result.json; this is not final build runtime evidence.

A prior fixture without pre-created plugins/PNXRTP reproduced engine identity refusal because
the parent directory of the adapter changed at plugin initialization. Actual corrected fixture
pre-creates this directory before starting, preserving receipt verification. No bypass.

Final change since prior candidate: producer pauses following three consecutive native
request errors, avoiding endless background pressure on broken worlds. Actual final
fresh/cold test running, no user world touched. Real moving Bedrock players/two-player
host/P121 full project acceptance remain open.
