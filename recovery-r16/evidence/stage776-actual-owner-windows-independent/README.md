# Stage776 actual independent artifact replay, hosted native only
Run 53278299175, job 164994883398, artifact 18458049635; pinned composition b3d54753f37056dc0ac2b0a2c3f8e3db6e2a42e7. Full immutable ZIP 23,703,889 bytes, SHA256 c516e36e0dcb356373188aa964d389a5adc9499adf56c6ce460c37506680bc06; all 173 member CRCs pass. Replay using `python3 audit.py downloaded-artifact.zip` (Ubuntu libabsl CRC32C symbol, checked against standard vector) or stdin.

- Physical stopped WAL: all 502,145 v4 frames, 222,431,067 raw bytes, CRC32C and sequence verified; exact ACK keys/digests compared against stopped results. Native raw prephysics projection parsed directly from logs, not entire LevelDB byte equality. Fresh common 109 raw and ACK, cold 9 raw / 128 ACK, no common differences. Each arm retains all fresh ACKs after its cold restart (154/128); prior raw common is zero on each own arm (do not claim own raw equality). No OOM kills.
- Both fresh and cold arms each show exact 22 server and 16 client Stage771 prearm trace rows. Every successful client manually closed only after actual phase ends; callback OTHER follows close; mapping unknown. This does not reproduce or explain Stage773 prior disconnect.
- Stage763 default OFF both controls has no profile markers; ON fresh/cold active and arm at tick 2501/1261, respectively. All 73/74 contiguous owner windows parsed; callback association independently uses native cadence tick/rate, exact rounded last owner tick, both survival player states and paired near rows with rounded coordinates, shared client wall windows inset 100ms and callback span <=200ms. Fresh refusal is owner-or-player-ended only after shared phases; cold no refusal. Raw aggregates equal analyzer exactly.

| Profile ON | windows / samples | heartbeat max | heartbeat weighted lower-bound phase share |
|---|---:|---:|---:|
| fresh walk | 31 / 570 | 240.567ms | 69.34% |
| fresh sprint | 30 / 353 | 502.770ms | 91.54% |
| cold walk | 30 / 568 | 270.581ms | 48.49% |
| cold sprint | 30 / 489 | 585.936ms | 84.66% |

Slow selected windows (actual last owner tick >=50ms or any phase max >=50ms): fresh 24, heartbeat 95.28%; cold 21, 91.06%. Integral averages times sample count are phase-time lower bounds, not elapsed-window wall time. These bounded samples indicate heartbeat is the largest measured coarse component in slow windows. They do not identify an internal heartbeat function, establish which tick caused any particular client hole, or prove that profiler overhead is harmless. Only profiler flag differs; do not select a performance arm.

Strict normal survival RED all four, not merely flight. Fresh OFF walking 0.781/0.844 ch/s, near6/9, ~15.8s receipt gaps; ON cold 0.4375/0.4375 ch/s, near4/9, ~15.8s gaps. Minimum global TPS 16.27–17.52 across relevant profile windows and movement phases, far under 18; exact per-player raw metrics are in proof.json. No real Bedrock-phone/Nexuz acceptance; no deployment or release. Diagnostic evidence only.
