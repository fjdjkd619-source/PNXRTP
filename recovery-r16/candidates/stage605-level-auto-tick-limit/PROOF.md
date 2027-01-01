# Stage605 — bounded native auto-level-tick throttle paired experiment

## Evidence
Stage604 actual native fresh/cold and common fixed raw/ACK match at both seeds. Removing the automatic throttle removed scheduler lag (effective rate=1, max lag=1) and improved moving visible-chunk mean, but global TPS regressed; this is not an accepted baseline.

| Seed | Default slow/fast chunks/s | No throttle slow/fast | Global TPS default/no throttle | Default/disabled motion executor queue p95 ms |
| --- | --- | --- | --- | --- |
| 20261228 | 3.667 / 2.375 | 5.083 / 4.292 | 17.74 / 16.36 | 2558.089 / 1279.803 |
| 999 | 3.458 / 2.417 | 3.625 / 2.708 | 16.93 / 15.03 | 1881.151 / 1532.794 |

Both strictly red; near3x3 and TPS not solved. Actual default observed max rate16/11; disabled rate1. Stage604 native outputs at run53068999015 artifacts and recovery-r16/evidence where archived. Existing PnxLevelExecutor uses FIFO, batch4/2ms, delay1; native scheduler heartbeat is driven exclusively by actual Level tick. The capped rate tests a balance instead of forcing every global tick to execute a level tick.

## Exact A/B
Based on Stage604, both arms leave native autoTickRate=true by omission and baseTickRate=1, levelThread=false. Control leaves native autoTickRateLimit default20; candidate sets only level-settings.autoTickRateLimit: 4 (native units global ticks per level tick, nominal 200ms at 20 TPS, not asserted as elapsed wall-clock). Both arms queue generationQueueSize=-1, 3328MiB + exact empty-tail retry, actual 3CPU/6GiB/no-swap, same two-client co-travel, no added core/adapter code, no modified scheduler or journal ownership. All previous strict motion/TPS and identity/inventory/native raw/ACK/cold gates copied unchanged.

Level.tickAndAdjustTickRate (native source at 34ee094f..., around 2060–2098) increases from base via max(base+1,min(limit,nanos/nanosPerTick)) or increments only below limit; decreases toward base. With base1, start at1, limit4 is a source contract for rate1..4. Both fresh/cold and true motion-window samples must verify effective settings [true,false,1,20] vs [true,false,1,4], actual measured level TPS, rate bounds and scheduler lag; old min/max and actual raw cadence retained, add minRate to verify all sampled rate values are >=1. No positive-throttle witness is represented as explicit no-sampled-throttle-witness, not a pass of a causal benefit; global TPS/interval remains authoritative for original strict gate and no promotion without actual evidence. Actual executor queue/run duration samples are biased (not full population). The identical Stage604 Java probe is reused byte-for-byte, once per level on the existing sample cadence.

No Nexuz or release. Local validation of exact anchors and gate preservation; actual Java/native runtime CI pending.
