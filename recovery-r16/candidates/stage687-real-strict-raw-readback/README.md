# Stage687: exact Stage680 owner raw readback
Status: source candidate only. No Nexuz access, no release, no native integrated runtime acceptance.

## What targets actual owner stalls
Real Stage680 hardware: 3 equivalent CPUs, 2 compute workers, 2.1GB sampled peak/no OOM. First designated walking 26/31s=.839, still 14s full-walk all-missing-near zero-send plateau, Level TPS minimum2.5. More worker threads alone cannot remove unpreemptible owner work and could starve level ticks. Native manager inFlight high-water defaults to 6*worker parallelism and subtracts suspended async barriers from dispatch accounting. PnxLevelExecutor's fixed 2ms/4-job batch cannot preempt the first expensive durable owner job.

Actual Stage680 production-shaped adapter still uses source PnxDurableProjectionReadback (blob262b8c2...) which:
1. Validates all raw v9 palette layers, widths, counts, every slot and each NBT map.
2. Decodes the same full section again through native ChunkSection; allocates duplicate bit arrays/section, resolves registry, then hashes selected winning cells using an allocated eight-byte ByteBuffer header per cell.
3. Runs synchronously on the Level owner via PnxChunkHandle.saveDurably, after actual durable LevelDB write and BEFORE physics/ACK.

The already developed Stage366 fixture readback (blob60300b8...) intentionally never entered Stage680 standalone kit. Actual exact Stage681 targeted native fixture artifact18418886011 had directSections cumulative 9/19 OFF,10/19/29 ON and zero fallback, shadowMatches=0. ON raw projected target 844 cells exact verified3.253ms, then ACK/replay. These are native fixture timings, not measured readback speedup or real host acceptance.

Stage687 reuses the Stage366 single-pass concept only when every palette entry is **exact current native version, registry known, hash-matched, tag identical to canonical registered state**, with reserved hash/legacy/unknown/aliases falling back to original strict two-pass decode from byte zero. All original structural checks, including validation of unused slots and every NBT entry, remain in direct path. Any malformed structure fails closed, no skipped/partial verification. Original raw decode stays bytecode-canonical unchanged. Native identity comparison can shadow all8192 cells/layers of every direct section, not just projected winners; both arms retain exactly the same projected-cell hash. Header scratch reuse encodes identical big-endian index+payload length and is opt-in jointly with direct path. No LevelDB save, publication fence, owner queue, physics, or ACK change.

Opt-in flags:
- `-Dpnxterra.readback.stage687=true` (default false)
- `-Dpnxterra.readback.stage687.shadow=true` (default false; diagnostics, full native identity comparison)
- `-Dpnxterra.readback.stage687.trace=true` (default false; sampled exact verified/direct/legacy/shadow counters and elapsed ns).

## Validation
Pin exact Stage680 artifact18418112975 run53180361225 core4470e280... adapter0acba921... . Compile frozen preimage and variant, ASM canonical full class equality except explicitly named methods/fields, including retained original Proof nested bytes. Overlay one class + two private helper classes; every other jar entry exact. Java native contract uses actual selected native registry states and BitArray/NBT for all widths (0,1,2,3,4,5,6,8,16), both layer conditions, negative and top-of-world sections, exact legacy known-state fallback, missing section air, corruption including out-of-range palette cell outside all projected positions, unknown, missing states, malformed header/tags/truncation/trailing bytes, and exact 1-bit leaf mismatch. Frozen/OFF/ON/SHADOW success digests+refusal rows identical; shadow identity positive for all18 current sections. These are native raw verification contract tests, **not** actual storage readback or world-generation acceptance.

Paired hosted microbenchmark measures thread CPU time, allocation bytes, wall time for real native verifier over 844 winners spanning10 native raw sections, forward/reverse order rounds, shadow+trace off. No fabricated performance gate or claim. Full native fresh+cold fixture run with actual LevelDB raw+ACK parity remains required before integration with other candidates; reuse the current production-shaped Stage685 fixture once available. No user trial or Nexuz access until user window ends.
