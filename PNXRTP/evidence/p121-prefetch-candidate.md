# PNXRTP 1.2.0 P121 plugin candidate — 2026-12-30

Scope: independent plugin only, custom P121 kernel API (Java 25). No changes to Terra,
core, adapter, content, user world or live host. Rebuildable JAR is in PNXRTP/dist.
Final candidate has actual fresh/cold plugin command and stopped metadata verification.
This remains an initial-test candidate, not full production/host/client acceptance.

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
request errors, avoiding endless background pressure on broken worlds. The pure circuit
contract passed; an actual server-level three-failure circuit exercise is not claimed.

Final exact artifact runtime:
- Fresh command test: enabled plugin, /rtpgen start in TRAVEL with no players yielded 0
  producer requests; explicit SPAWN radius32 speed4 made 2 requests, both native
  COMPLETE+lighting/no hold, 0 failures; 1 persisted DONE observation. Max sampled
  pending1/2, child exit0. No forced readiness/manual direct DB writes.
- First cold: observed 3 real DONE metadata records, child exit0, but one new native
  request failed closed because this cloud disk was at 4.7 GiB free and journal
  physical safety+maintenance reservation refused. This is not a clean new-generation
  result. Result JSON retained separately; cloud disk refusal is not Nexuz evidence.
- After reclaiming only earlier stopped disposable copies (~1.3 GiB; free 6.0 GiB),
  final exact JAR and same preserved final test world cold retry passed: 2 saved DONE
  observations and one additional native COMPLETE+lighting/no hold, 0 native task
  errors, 0 plugin failures, max sampled pending1/2, child exit0. Sampled TPS19.52-20.
- Independent stopped copied DB check: 34,787 WAL frames with valid CRC/sequence,
  34,475 placement events, 4 distinct ACK targets; all four LevelDB records explicit
  DONE, current migration metadata, no publication hold/unsettled receipt.
  WAL SHA256 unchanged: 4d0eae52cc841c3096d22929de8007818c61629aa64dfaa6026b0496ce78dfbe.
  This is ACK+metadata exactness, not a physical-cell comparison or general crash test.

Runtime scripts are chronological harness snapshots; they use an isolated directory
containing the exact P121 kit, JDK25, ship-fix core and adapter. The test property
testOnlyAllowHeapOnly is cloud-only and is not included in the plugin or instructions.
No user world/host touched. Real moving Bedrock clients, two players on Nexuz, large-world
sustained proactive throughput and complete R16 acceptance remain open. The plugin
cannot bypass the native generator's dependency geometry, WAL recovery or disk guards.
