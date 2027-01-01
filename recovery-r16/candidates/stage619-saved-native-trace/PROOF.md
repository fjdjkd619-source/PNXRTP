# Stage619 — saved-region native phase attribution (diagnostic-only)
 
Parent Stage610 paired seeds 999 / 20261228: genuinely previously ACKed
stationary reconnect cold after boot 6.016–9.516 s (client launch to spawn
marker), same-process 4.012–6.018 s. StartGame→spawn marker respectively
2.645–5.725 s and 0.326–0.645 s. All prior packet ACKs and prefix verified.
The prior ACK readiness snapshots repeatedly include NEEDS_GENERATION,
NEEDS_CFRD, NEEDS_LIGHTING. Actual core source (base HEAD
9ec1b1476ed29bd56ddf024449d36794d2023c38):
ChunkGenerationManager.java blob 70a43c222de99969ea09483b9f347b6463a44bd7,
executeTaskAsync() lines 1355–1384: successful persistent provider read still
advances to NEEDS_CFRD unless raw held COMPLETE; native initial lighting
process and bounded generator callback remain required. ACK is not sufficient
to prove resolved storage, native lighting or publication state. Do not mark
any chunk ready or skip those stages. Prior Stage610 pack-load 8.6–11.4 s is
separate from client joins and this experiment does not optimize the pack parser.

This identical-configuration experiment adds only fixture-core observation
after Stage610's exact manager equality check; no release or production jar
changes. It logs real runTask entry and finishTaskExecution callback entry
with actual request creation time (total request age at worker entry, not
pure executor delay), matching native request coordinate/stable stage/
creation time/identity token. The true synchronous storage call and actual
InitialLightingManager.process call are replaced by stack-identical wrappers
that call the exact original method once and return the same result, recording
its native duration/outcome and storage/init/light/publication flags. They
are not skipped even if the target is already ACKed. Finish callback entry
is explicitly **before native CAS and publication**; timing from entry to
callback covers actual execution (including async suspension), not proof of
completed publication. No callback or dependent future is installed. No
chunk/future retained and no extra demand/lease/priority/queue changes.

Scope restricted to dimension 0 and prior coordinates in the same stopped
authoritative Stage610 ACK marker, loaded once with bound 8192; record bound
32768; actual fresh run must have zero trace. Atomic one-write ASCII records.
Parser checks markers and timing; reports matched/unmatched events rather than
assuming missing event duration. For previously ACKed *delivered* stationary
coordinates, require positive native provider success, lighting call and
matched CFRD callback; preserve every existing Stage610 first login, motion,
cold exact WAL/ACK/raw/identity/inventory/target cgroup and reconnect gate.
Both seeds / both same-config arms remain unassisted. Diagnostic overhead
can affect timings, so never select a performance candidate from these runs.
Existing stationary process readiness and packet timing remain separate.
Actual runtime test pending; no source-based claim of acceleration.
