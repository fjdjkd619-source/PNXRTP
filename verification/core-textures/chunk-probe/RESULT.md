# Native Core normal world; 5 target chunks

Actual incremental JAR SHA256 990e00bdc61bf1ac1c6f0bfdba6b973ce622934edc5a4a560624fd2439c747e3. Java 25; ActiveProcessorCount=3, Xmx2560m, no client, disposable fresh world.

- Fresh COMPLETE: 5/5, hashes written for all 196608 block-state cells per chunk (both layers, y=-64..319). All five nonempty, individual exact non-air counts in generated-fingerprints.txt. Explicit LevelDB writes, level save and graceful stop (exit 0).
- First restart check incorrectly assumed that transient COMPLETE must immediately be present. Persisted Bedrock finalization DONE is separate from transient state.
- Read-only cold load on subsequent restart: 5/5 persisted DONE, transient NEEDS_CFRD, **all five full block-state fingerprints identical**. No request for generation made before this read.
- Further restart: all five stored hashes initially identical; explicit requests to COMPLETE resulted in COMPLETE/DONE on all 5, **but at least one fingerprint changed**. This additional invariant is FAIL, not a fully passed persistence/playability acceptance. Reason not determined (CFRD, block updates or other runtime behavior require isolation). The earlier probe printed a RESUMED marker even when its verification raised; failure takes precedence. The source now suppresses that success marker upon a failed comparison.
- No real client login; external Minecraft service unreachable in test environment. Full clean build blocked by external Maven repository.

Reproduction: compile CoreChunkProbe.java against the pinned output JAR, include plugin.yml in a separate test plugin JAR, place in plugins/ of a new loopback-only server. Run until CORE_PROBE_PASS GENERATED, then graceful stop. Restart the same directory; verify read-only hashes and subsequent COMPLETE. Never put this probe into a production server or existing world.

## New unified baseline diagnostic (separate binary)

Exact full CI Core `d29c43f6…` from run 52274689632 (not the Core-only binary). Java 25.0.5.1, seed 20261228, normal generator explicitly selected in a new disposable world. First unconfigured attempt refused missing `terra` generator (expected for original unified Core without adapter). No cap weakened. The enhanced probe compares every block-state hash in both layers; 983040 total. All 5/5 were COMPLETE and DONE, all cold NEEDS_CFRD/DONE hashes identical and 5/5 returned to COMPLETE/DONE with zero changes. See unified-normal-resume-20261228.json. This does not resolve the isolated Core-only mismatch on a different binary/seed; repeat that exact seed/artifact and use the enhanced diagnostics. Native state check independently passed 659 exact art states on the pinned prior unified Core+adapter. No new build, live server, client, or full Terra persistence claim.

Reproduce: compile the updated probe as before; `python3 run_normal_diff.py /path/core.jar /path/probe.jar /path/jdk25 /new/disposable/world`. This harness refuses an existing output, enforces graceful shutdown, and independently compares all binary snapshots; probe writes snapshot files only in that directory.
