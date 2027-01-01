# Directional producer: separate low-pressure diagnostic

The original Stage613 paired strict motion workflow remains unmodified. Its two jobs
164396287462 (seed 999, artifact 18381717717) and 164396287765 (seed 20261228,
artifact 18380778918) had zero actual native producer entries. The raw
`pair-evidence/on/server.log` files explain why:

| Seed | 4-second status samples | cadence auto-pause | native pressure | empty corridor | wrapper attempts | native entries |
|---|---:|---:|---:|---:|---:|---:|
| 999 | 14 | 6 | 3 | 5 | 0 | 0 |
| 20261228 | 14 | 9 | 3 | 2 | 0 | 0 |

Seed 999: actual Level TPS 12.750455–17.009848 in sampled auto-pause rows;
13–15 suspended native demands in sampled pressure rows, queue 1–15;
33–35% memory. Seed 20261228: Level TPS 1.1869437–17.982018 in
sampled auto-pause rows; 9–13 suspended in pressure rows, queue 0–30;
32–33% memory. No wrapper dispatch or stale-ticket deferral was attempted.
These are sampled reasons, not exhaustive tick attribution. The plugin
correctly prioritised player load while the native Level was overloaded;
no reason to loosen the admission policy.

The separate witness workflow compiles the *identical* Stage613 plugin and
exact Stage608 native source/flags. It retains direct first join, normal
initial positioning, same 6 GiB/no-swap/3 CPU quota, no native or storage
shortcuts, raw ACK/identity/cold checks and fixed-coordinate A/B equality.
The real protocol clients hold their initial post-join position for 45s
to let ordinary queues drain naturally, then send normal flight input at
2 blocks/s for two 60s windows (1200 input ticks each), then allow a 30s final
drain. Only the assisted arm starts the unchanged travel producer at the
actual motion barrier, not at launch/login/cold rejoin. Both arms share the
same diagnostic profile; no forced candidate, bypass, fake player,
increased hardware, altered visibility, or lowered policy threshold.

The separate workflow prints all actual bounded native producer status
rows/reasons and requires real forward motion for both clients, positive
actual producer entry in the motion window, positive native entry counter
and at least one successful returned COMPLETE+lighting future observed in
the status counter. Zero entry or no completion remains INCONCLUSIVE. The
off arm must remain idle. The original Stage608/Stage613 strict gate
calculation is retained in the derived driver but this deliberately slower
diagnostic is explicitly `strictGateEligible=false`; it cannot replace the
strict unassisted speed, coverage, TPS, durability, Nexuz or mobile acceptance.
A positive witness proves optional producer functionality under spare
capacity only, not a speed improvement in overloaded travel.
