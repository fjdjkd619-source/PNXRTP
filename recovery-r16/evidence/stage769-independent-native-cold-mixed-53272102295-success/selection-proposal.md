# Proposal: narrow manual offline cold-persisted cursor opt-in (not activated)

Keep existing selected Stage738 JAR and Stage757 optional kit unchanged. This **separate recommendation**, pending root review, concerns exact Stage762b JAR from successful build artifact18453490714, 51,235B SHA256 `2a909b52574b8e081b274a26e3bd602a2f74ea71d455c4d1a7cbd65280851941`. Explicit manual offline SPAWN speed4 saved-world resume only, no online players, base Stage738 opt-in ON and new `-Dpnxrtp.stage762.offlinePersistedBatchPipeline=true`; default remains OFF. Do not change production flags, start script, existing kit, autoTravel, foreground/player work, cadence/pressure/admission/receipt checks, barriers or actual host, and no deployment/ready ZIP. Require normal approved isolated benchmark setup for any future real test; no user world mutation here.

Two same-runner seed comparisons with reversed order and exact bounded target, not pooled cross-runner speed:
| seed / order | phase | OFF (s) | ON (s) | time reduction |
|---|---|---:|---:|---:|
| 999 OFF/ON Stage766 | fresh96 | 273.606 | 286.658 | -4.77% |
| | cold96 | 29.521 | 25.768 | 12.71% |
| | mixed112 | 126.659 | 120.657 | 4.74% |
| | cold112 | 35.525 | 29.521 | 16.90% |
| 20261228 ON/OFF Stage769 | fresh96 | 320.634 | 302.500 | 5.66% |
| | cold96 | 35.529 | 31.775 | 10.57% |
| | mixed112 | 135.706 | 129.696 | 4.43% |
| | cold112 | 41.534 | 35.529 | 14.46% |

All four cold comparisons pass ≥5% speed-ratio and ≥1s gate (time reductions above); both seeds save about3.75s at radius96 and6.0s at radius112, zero native new requests in both cold radii. Both seeds/reversed orders have exact original persisted inner113, mixed36 newly generated and full149 common native raw+ACK, physical cold WAL and generation-policy exact, no new cold wrappers/entries/complete/raw/ACK. Stage766 has full exact Stage748 prior map; Stage769 only independently known seed20261228 prior113 and exact paired new36. ON mixed two successful exact full-old batches and third mixed rejection occurs before observed base post-issue marker; unchanged native issue/re-probe path and new36 exact. ON fresh no actual Stage762 marker; fresh results mixed direction and cannot be attributed to new optimization. Mixed fresh physical safety and observed times only, not reason to enable during generation. All exact actual capped hosted Java/quota and no OOM/kill. **Cold-only mechanism and narrow manual use evidence, not player-visible loading, general generation acceleration, real Nexuz or release.** No assumption of benefit outside these radii, no full-world scaling. Stage738/757 existing selection unchanged until explicit reviewed integration. No automated selection/package or further tests requested here.
