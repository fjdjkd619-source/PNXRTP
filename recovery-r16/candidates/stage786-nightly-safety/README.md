# Stage786 explicit nightly SPAWN safety admission (build-only)

Exact selected Stage762b source main 32f68432a69472134e32dc6682064ffc9e8bd052, tests 5ad3936f11ea73802a57f53b0a19ebbfadd3e35d, actual plugin JAR 2a909b52574b8e081b274a26e3bd602a2f74ea71d455c4d1a7cbd65280851941. Rebuild all original stages, require exact prior plugin before applying the nine narrow source changes and independent inverse. Core, adapter, WAL, durability/ACK, generator, radius/cap/cadence, cursor, persistence checks, Stage738 and Stage762 authority untouched. No native test/deployment/production claim.

## Why this matters

Original plugin's strict travel producer/owner and memory/TPS gates are kept. Stage738 read-only overlap requires no players, but ordinary SPAWN issuance itself does not. This opt-in profile requires manual SPAWN start, no online players and fresh disk headroom both at producer and after owner ticket/cap reservation, immediately before native entry. A join between those points, mode change/stop, stale/error budget or changed epoch vetoes unused admission; only that unused native cap reservation is released. Already accepted work drains through existing native future and persisted recheck; no cancellation or fabricated done. A join after final check is already-accepted work, never cancelled. This is not a guarantee of zero generation after first login packet; no concurrent lock with the network login path is introduced. Pending native requests collected normally, manual pause respected, automatic budget/player hold automatically resumes only if the existing explicit nightly operation is still generating, empty and fresh valid disk evidence. Regular default OFF remains semantically unchanged.

## Guard configuration (future explicit isolated launcher, not current host instructions)

Properties:
- `pnxrtp.nightly.enabled=true` (default false)
- `pnxrtp.nightly.root=/home/container` only if that is the explicit canonical panel-quota tree, including original preserved worlds and this isolated runtime. No root /, no relative path, no symlink component; runtime must be under it.
- `pnxrtp.nightly.softBytes=20000000000` max/default 20 decimal GB
- `pnxrtp.nightly.reserveBytes=2000000000` default 2 decimal GB, min 1GB
- Stage738 overlap true and Stage762 cold-only resume flag unchanged by this addition; default autoTravel OFF. No automatic start: explicit /rtpgen mode spawn, finite radius, speed4, start.

One daemon worker, at most one asynchronous full scan, refresh 30s, max sample age from scan START 60s. SecureDirectoryStream rooted at filesystem root, each path segment NOFOLLOW, relative basic attrs and each child directory NOFOLLOW, directory identity checks, scan/root/runtime identity rechecked; no regular file contents read, no symlink followed in inventory. Counts regular/dir/link apparent size by entry, hardlinks counted per path conservatively; no symlink target counted. Bound 500,000 entries, depth64, 10s cooperative elapsed (cannot forcibly interrupt blocked OS I/O; no owner waits; stale sample fails closed). Unsupported path/FS, disappearing file/identity, overflow, unknown sizes, error or rejected executor leaves no usable evidence. No quota scanner on the ordinary path, no owner filesystem scan, no deletion/compaction. Files.getFileStore root/runtime usable check separately, minimum. Metadata paths are revalidated by secure identity before accepting; hostile external ABA mount/root replacement is not claimed prevented. Scan is not an atomic filesystem snapshot; Java usable space may be host rather than panel quota. Actual panel usage monitor can be separate, no credentials in plugin. Soft budget gate conservatively refuses used >= budget-reserve (default18GB) or usable <reserve; it cannot guarantee a hard bound on concurrent filesystem growth or storage engine compaction. If scan cannot complete, safe refusal, do not disable reserve to force a huge radius.

## Existing measurements and practical finite area

Actual Stage748 seed999, radius192 circle441 target coordinates (440 new), speed4 cap2, 3 CPU/6GiB. 946.764s ON =0.464741 new/s, physical WAL81,790,814B, stopped runtime total783,703,375B, world tree4,801,342B. Earlier Stage738 radius96 circle113 WAL30,580,873B, stopped total713,462,852B. Actual delta per added target ~214,148B for total runtime (one seed); WAL means185,467–270,627B per target, not a storage bound. Exact circle coordinate counts:
- radius512: 3209, ~1.92h, illustrative WAL0.595–0.868GB
- radius768: 7213, ~4.31h, illustrative WAL1.338–1.952GB
- radius1024: 12853, ~7.68h, illustrative WAL2.384–3.478GB
- radius1152: 16241, ~9.71h, illustrative WAL3.012–4.395GB
- At unchanged measured hosted rate, 8h ~13385 targets (~1044 blocks radius), ~2.48–3.62GB WAL alone. Existing worlds, Java/engine, other runtime files, compaction, journal side indexes, generation dependencies and terrain content vary; don't equate this with panel's 25GB limit.

First use a separately guarded finite test radius192/512, then resume/expand 768/1024 only by actual stopped panel totals and safe ETA, preserve pnx.time and every existing world. No arbitrary speed/cap increase without actual comparative evidence. Stage738 selected opt-in speed4 + Stage762b cold-only retained. No Nexuz execution in this task.

## Build-only gate and future native checks

Actual Java25 reproducible Stage762b JAR, exact source transform + inverse, prior contracts + new secure filesystem fixture (only temp data, symlink negatives, boundaries, stale/invalid, epoch reset, deterministic join producer/owner gate model with actual cap reserve/release). Rebuild deterministic JAR, exact old plugin.yml and unchanged non-PNXRTP classes; only PNXRTP classes and new helper allowed. No server starts in build-only. Future explicit hosted run must verify ON/OFF fresh+cold raw/ACK/WAL/projection equality on common radius, no requests on synthetic player arrival/low-budget/expired snapshot, accepted drain normal with complete valid native receipts, no pending/leaks/new duplicate requests; test real stop/resume and expansion after panel capacity check; no actual Nexuz without root authorization.
