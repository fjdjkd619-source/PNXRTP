# R16 development checkpoint — 2026-12-31 08:24 MSK

**Not an accepted or deployable release.** All runtime evidence here is from an isolated Linux GitHub Actions fixture with a real PNX Java25 server and real local Bedrock-protocol clients, normally pinned to 3 logical CPUs and 2560 MiB Java heap. No physical handset or Nexuz measurement is claimed. The live server remains unchanged.

## Confirmed actual gates (candidate-specific)

| Gate | Evidence | Scope |
|---|---|---|
| Separate direct offline identities and reconnect | Stage378 [run 52902745714](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/52902745714) | Two simultaneous distinct UUIDs/name indexes, clean exits and same-world actual cold reconnect. Signed Xbox and installed proxy paths unchanged; no automatic migration of ambiguous old blank-XUID player data. |
| Combined actual independent saved inventories and world | Stage384 [run 52903775153](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/52903775153) | Apple3/Bread5 persisted independently without reseeding; identities, prior raw WAL/receipt, cold composite gate exact; 85,272 sealed records mount 34.481 ms, not the entire login time. |
| Native history scale | Stage380 [run 52903209138](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/52903209138) | 8,192 synthetic anchors, 262,144 native placements, 286,720 WAL records, separate-JVM cold journal mount 64.845 ms, exact old raw segment SHA/receipt/counters/sample. NOT 286,720 generated terrain chunks. |
| Stopped-world derived COW retirement | Stage386 [run 52905822318](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/52905822318) | 143,360 synthetic records; selected CURRENT, prior WAL and receipt unchanged; forced mid-deletion process halt and exact native reopen before/after complete sweep; saved 33,338,824 bytes out of 151,374,195 (22%). Fixture only, not integrated into automatic production startup. |
| Native batched stable locator delta | Stage387 [run 52906048491](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/52906048491) | Same-host original vs batch full exact shadow, 123,067 rows; epochs 2–6 roughly 4.5–5.6x faster **specific delta reconciliation**, actual rollover and cold raw/receipt pass. No claim entire generator accelerated by that factor. |

## Actual motion and acceptance

The strongest prior single-client candidate Stage372 (actual native multi-blocker priority) reached 2.292/1.792 unique delivered chunks/s average across 24 s slow/fast phases, actual travel 122/180 blocks, rolling minima 5/8 chunks per 6s, near 3x3 coverage 9/1 and TPS 17.12. This remains **RED**, because all rolling windows, all near chunks and tick responsiveness must pass together. Some slower candidates reach 1/s average but leave large holes or stall fast movement. Stage384 combined two-client motion remains below target despite correct persistence.

Strict gate remains: each real client slow/fast phase >=85/170 actual blocks, >=1 unique visible chunk/s in every rolling 6s (>=6 packets), near3x3=9 at every sample, TPS>=18, p95 tick spacing<=1250 ms, all native durable/identity/clean-exit gates. Direct first login ideally <=20s, actual fresh 78–108s in current fixtures. Reconnect at a previously explored frontier also still slow on the combined candidate. No threshold lowering, fake COMPLETE, lighting bypass, no hiding work in prewarm.

Native queue3 experimental configuration caused one actual durable raw projected-cell hash mismatch (Stage385 chunk3,-4, 585 cells); ACK was withheld. Five actual repeated direct/native/shadow/trace tests clean but root cause not established. Queue3 is rejected, not selected; default native queue retained. Correctness gate must remain fail-closed, and final candidate must be retested.

## Active experiments

- Stage393 [run 52907571054](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/52907571054): larger synthetic native history goal 1,146,880 WAL records, same exact batched delta and stopped derived sweep, verified separate-process reopens and raw receipt parity. Running, not a result. Existing native 100k retained-anchor/applied limits, 320 MiB COW quota and actual disk capacity are still separate requirements. No millions-of-chunks claim.
- Stage394 [run 52907682960](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/52907682960): same base16+4 demand cap, at most two actual forward extras for already retained full simulation roots, real continuous server motion/TTL, no synthetic center or owner eviction. Running; requires actual native witness and motion.
- Stage395 constructor native fallback guard for exact seeded 2D expression memo: prior Stage391 12.78m exact memo hits but 232.7m unknown calls paid unnecessary helper overhead, no net motion gain. Guard unknown and off paths direct native, actual raw shadow required. Source de219da013d1b0fd503ffd8db85fd0c99c0faded.

Source and full measured evidence: `recovery-r16/candidates/` and `recovery-r16/evidence/`. Head at checkpoint was 8f322e74ba841d5a32939597438f7bdd5fe9d5b7. Full user requirements remain in PNXRTP_FULL_COMPLETION_SPEC.md, PNXRTP_ACCEPTANCE_MATRIX.md, R16_SECTION_EVIDENCE.tsv and recovery-r16/POST_GENERATOR_ACCEPTANCE_20261231.md. No final ZIP or real deployment until actual strict engine gates; then actual Nexuz and two-player validation, full R16 architecture/biome/procedural variation, per-structure spawn/loot/quality and lightweight complete medieval fantasy mobile visual validation.
