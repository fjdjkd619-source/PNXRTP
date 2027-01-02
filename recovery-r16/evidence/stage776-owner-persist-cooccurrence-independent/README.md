# Stage776 coarse owner persistence co-occurrence — not causal attribution

Read-only replay of actual artifact 18458049635 / run 53278299175 / job 164994883398, immutable SHA256 c516e36e0dcb356373188aa964d389a5adc9499adf56c6ce460c37506680bc06. The companion independent owner-window replay verified raw Stage763 callback association, physical WAL/ACK/raw, prearm, near coverage, movement and strict red. This follow-up compares retained actual main-thread INFO logs of Cross-chunk target prepared/persisted against those shared native PROFILE_WINDOW intervals. Every profile witness row used here is checked to correspond to its exact actual server-log line (n, wall start/end, heartbeat max). A persisted row between consecutive native PROFILE_WINDOW lines is ordinal co-occurrence, not a proven timing interval: logs have HH:mm:ss precision (whole-second uncertainty), are adjacent to but not nested in individual heartbeat invocation markers, and may be buffered/interleaved.

| Arm | Max heartbeat ≥50ms: persisted ordinal | <50ms: persisted ordinal | ≥50ms: possible persisted second overlap | <50ms: possible overlap |
|---|---:|---:|---:|---:|
| fresh ON | 24/24 | 1/37 | 24/24 | 9/37 |
| cold ON | 21/21 | 0/39 | 21/21 | 10/39 |

No persistence second bucket is wholly contained by any selected shared window; none is a proven subtask duration. At cold sprint window 63, heartbeat max585.936ms, five owner samples, near5/9, five ordinal persisted logs; fresh sprint window35, heartbeat max502.770ms, ten owner samples, near9/9, five ordinal persisted logs. The exact compute bypass markers have precise wall time but explicitly belong to ComputeThreadPool worker threads, not owner. The aggregate timing, timestamp/ordinal evidence, and raw log message labels narrow where to investigate next, not what necessarily caused stalls. No retained task wall durations in these records, no scheduler task timing or exact owner-persist subphase chronology here; no individual latency, cause, or acceptance claim. Main-thread cross-chunk persistence is an obvious candidate for bounded call-level instrumentation split into preflight, save, confirm/physics, ACK; this does not justify moving work, skipping checks, or capacity changes yet. Strict ordinary survival red; no Nexuz or release.

Reproduce via `python3 replay.py exact-artifact.zip` or stdin. Raw replay results in proof.txt.
