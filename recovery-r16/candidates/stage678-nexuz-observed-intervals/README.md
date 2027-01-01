# Stage678 — additive real Nexuz interpretation, no runtime mutation

Preserve the Stage672 parser *byte-for-byte*. This wrapper imports that exact source
(SHA-256 `ebcce5c2d23b3d5984491b08c14c917578cf83aa874b452414d24702bd7da976`)
and retains all of its original structural checks, strict synthetic 3 CPU / exactly
6 GiB cgroup gate and output under `legacyStage672StrictSynthetic`. It reads only
the existing anonymous complete marker log. No plugin, server, auth, chunk, or
player change; no raw credential, IP, absolute coordinates or identity needed.
Release acceptance is always false.

## Real Nexuz hardware is a separate observation

A real host can have a different cgroup ceiling from the panel's configured
6144 MiB. The actual run measured 6764572672 bytes (6451.19921875 MiB). Do not
mislabel that as exactly 6 GiB in cgroup or claim the legacy synthetic check passed.
Supply the four **actual independently read panel values** in a JSON file (not a
requested/config template). For the user's verified panel:

    {"cpuQuotaPercent":300,"memoryMiB":6144,"diskMiB":25600,"swapMiB":0}

The parser cannot independently authenticate this input, and panel disk/swap are
not cgroup sampled. The separate real-host hardware evidence is true only with
the exact panel values, reported complete cgroup v2 fields at START/all SAMPLE/STOP,
stable actual quota/period/cap, exact three CPU quota and JVM CPU count, actual
cgroup limit at least 6144 MiB, observed peak **at most 6144 MiB** and within actual
cap, unchanged actual OOM count, monotonic usage/throttle counters, and complete
operator STOP. Missing fields or panel record fail; no silent defaults. This
recognizes the actual target instead of pretending cgroup limit is identical.

## Motion is observed, not declared

The wrapper uses the first contiguous observed alive, spawned, in-dimension,
survival/non-flight interval, stopping at first invalid/absent/waiting sample or
observed death. It also labels the subset within the first 32 phase-seconds. It
does **not** stitch respawn, later health, or post-death net displacement into an
earlier interval. It reports first observed death, first invalid sample, whether
later live samples exist, actual sprint/ground flags, scalar radial displacement
(not total traversed distance), actual level/global TPS, sample gaps and queue
peaks. A mixed-label walk does not become a clean walk because the operator
entered the walk command. The new server-side motion gate requires the *whole*
healthy contiguous phase, enough observed duration/net progress/grounded samples,
actual gait (walk no sprint flags, sprint at least 60%), all near9 ready and used,
actual distinct rate and rolling minima, global and level TPS>=18 and sampling/
co-travel limits. It uses the new real-host hardware condition only for this
separate real-host gate; old synthetic gate remains independent. Two-player
claims require both. The new checks are stricter than the legacy gate in several
ways, never a release substitute.

Counter increments are native send completion and sampled newly seen server-used
lower bound, not client packet receipt or rendering. Approximate rolling windows
use actual sample times (>=6 seconds). Zero-send plateaus require **unchanged
cumulative send counter**, not merely unchanged distinct coordinates, and report
whether any/all observed samples had near-demand or missing ready/used near9.
Demand/near is only sampled; neither a plateau nor the user's reported 30-second
void proves continuous missing demand for every unobserved millisecond. Full
phase includes waiting/stopping/mixed movement; don't call its average sustained
moving throughput. Death/respawn unobserved between samples cannot be ruled out.
No gameplay/fixture changes or new request caused by this parser.

## Run

From repo, the adjacent Stage672 source is default:

    python3 recovery-r16/candidates/stage678-nexuz-observed-intervals/analyze.py --selftest
    python3 recovery-r16/candidates/stage678-nexuz-observed-intervals/analyze.py /path/to/complete-anonymous-markers.log --panel-json /path/to/panel-record.json

When copied to the private measurement workspace, explicitly pass the previously
retained pinned source (e.g. `--legacy-parser /path/to/stage672/parse.py`). Exact
legacy hash checked before import; altered file or disabled assertions fail.

## Validation

Local actual Python3 Stage672 selftest plus new synthetic positive/negative
contracts passed: panel absent/wrong disk/memory/swap, peak budget overflow,
wrong quota, unknown/increased OOM, legacy strict cap mismatch, mixed gait,
level TPS5, death then later alive (no leakage of counters), low near with
real zero-send windows, and missing sequence marker. Also ran on the **existing
588 retained anonymous markers** from Stage671b (no network access/no server action).
Panel record explicitly supplied from already verified panel limits. Original
exact-6GiB false; new real hardware evidence true, cap6451.199 MiB and sampled
peak2390.176 MiB no OOM. Both motion gates and release false.
First32 designated walk: 10 distinct/server sends over31s=.32258/s at radial
45.435 blocks, 5/32 sprint flags, near6, 26/26 rolling below1, 7 actual zero-send
windows with any demand/missing near, max unchanged send counter 11s and all
observed demand/missing-near 6s. Full walk min actual level TPS3.271. Sprint:
before observed death at19.663s phase time, 19 samples /18s, radial87.139,
18 distinct/sends=1/s, near8, level TPS5, 9/13 rolling below1; 9s actual
unchanged send counter, 3 zero-send windows with any observed demand/missing-near.
Later live samples detected and excluded (do not claim post-respawn net173 or
3.04/s as sprint performance). No proof of exact client arrival or durability.
