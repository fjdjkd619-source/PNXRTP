# Stage718 — solid predicate: source-first rejection of broad memo

Decision: **NO PRODUCTION PATCH; no runtime claim.** Isolated evidence-only object, parent `ceb00e5bb4fd75c3693d854a7d4969de209abe6e`. No Nexuz access. No build/test started. No branch updated. This does not resolve Stage1 survival performance.

## Native workload context and provenance

Parent assignment cites exact Stage704b JFR stack: `DirectMethodHandle.allocateInstance -> FastConstructor -> BlockRegistry.get -> Block.get -> BlockState.toBlock -> PNXBlockType.isSolid -> SolidMatchPatternTemplate -> MatchPattern.matches -> AdjacentPatternLocator.isValid`, weighted native allocations approximately 1.6 GB for seed999's ~32 s walking phase. This weight is an allocation estimate, not live memory. I independently retrieved the committed Stage704b condensed result `recovery-r16/evidence/stage704b-native-jfr-attribution-results.json` blob `c6dc2c847d4293d7e85adf65675b1832d1e84ae4`; it explicitly identifies the experiment as paired exact Stage703 cloud-only local two-player grounded profiling, 204 common raw/ACK for seed999, 130 for seed20261228, zero differences, strict motion independently red, phase seed999 walk 31.959 s. It does not contain the full PNXBlockType stack or block identities; the parent-provided JFR stack is not independently reproduced from the condensed JSON. In particular no per-class/state operation count or safe allowlist hit distribution is established here.

Historical searches on the repository: commit query terms `solid memo`, `solid cache`, `isSolid`, `PNXBlockType`, `predicate memo` each returned zero results; searched PROJECT_EXECUTION_LEDGER.md, CODEX_RECOVERY_STATE.md, PROJECT_COMPLETION_ROADMAP.md for isSolid / solid cache-memo / PNXBlockType references. Only an old compilation-blocker PNXBlockType reference was found in the ledger. These are limited searches, not proof no prior experiment exists.

## Exact pinned tree source witnesses

| Source | Blob SHA |
|---|---|
| `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXBlockType.java` | `4743bf86c733859d44b642952fb4a536a73fc213` |
| `src/main/java/org/powernukkitx/block/BlockState.java` | `1b0ff28292feecbe4d2cab4fb6a29ee2f337456b` |
| `src/main/java/org/powernukkitx/block/BlockStateImpl.java` | `58d9affd93a7ab6019eb3b124d7e3e24ea322eed` |
| `src/main/java/org/powernukkitx/block/BlockProperties.java` | `c488934e90e7c0a9f3c5442ad730dbcaee12106c` |
| `src/main/java/org/powernukkitx/registry/BlockRegistry.java` | `24a1291029aa3a44a24f356b65b98520c0ba082e` |
| `src/main/java/org/powernukkitx/registry/BlockStateRegistry.java` | `744eb9061d52b936d27a6de2519da9bac19d9fe6` |
| `src/main/java/org/powernukkitx/block/Block.java` | `236f3cdf95ee84cd888356a1227f76cabb2ea125` |
| `src/main/java/org/powernukkitx/block/BlockAir.java` | `1a653708ad732cb921a1a5cebb425f0339e78709` |
| `src/main/java/org/powernukkitx/block/BlockStone.java` | `d5f7879ebc85470e376eedc867ba0234a39d406d` |
| `src/main/java/org/powernukkitx/block/BlockSolid.java` | `cc55475bbdf15066c0bab7622e8d3ead860771fd` |
| `src/main/java/org/powernukkitx/block/BlockSlab.java` | `d8418f1aa43ec7c61c12725e0d8bb8b5dd11479a` |
| `src/main/java/org/powernukkitx/block/BlockLiquid.java` | `3c400380d7a10afa382e28cdc622715473068058` |
| `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXBlockStateDelegate.java` | `adee0f12d334aeeb6a8c8b81183021d3e607ca5c` |

- `PNXBlockStateDelegate#getBlockType()` resolves live registry properties by native ID and wraps their default state. Waterlogged delegates to base. But public `PNXBlockType` is a record accepting any non-null BlockState, not a closed registry-issued handle. The implementation uses actual `innerBlockState.toBlock().isSolid()` every time and `getDefaultState()` passes the exact inner state onward.
- `BlockState` is a public interface. Default `toBlock()` dispatches `Block.get(this)`; arbitrary implementations can override it. Even the record `BlockStateImpl` keeps a property-values array, exposes the generated record accessor, and its constructor stores the supplied array without cloning. Its `getPropertyValue` reads that array; immutable-by-annotation is not sufficient proof of observed state invariance. Unknown states are separately cached and can have the same -2 hash. Canonical default state identity alone is not generic purity.
- `BlockRegistry#constructorFor` resolves the int hash map first, then native ID map on miss. It does not derive constructor from the state object or canonical default identity. `register` and `registerCustomBlock` are public and update maps; `reload` clears and repopulates maps. Hash insertion uses putIfAbsent; BlockStateRegistry.register(BlockState) uses put (and throws on previous mapping), so identifier/hash equality is not a registry lifecycle barrier. The same canonical static state object can survive reload while constructor map is rebuilt. No registry epoch/immutable lifetime seal in these paths.
- `Block.get(BlockState)` falls back to fresh BlockAir if constructor lookup returns null; a failure from the constructor is wrapped by the registry in RuntimeException. Bypassing constructors indiscriminately changes fallback/exception semantics. Base Block constructor accepts supplied state by canonical identity **or** specialValue/hash match, else uses default; custom definitions can be obtained from registry.
- `Block.isSolid()` (no side) dispatches virtual overrides and for CustomBlock resolves current custom definition and its bounding box (height >=0.999), otherwise uses `definition.isSolid()`. Do not replace with `isSolid(BlockFace)`, transparency, water, collision or a content capability. A namespace test is not a class/constructor test. Constructors can have other registry dependencies (BlockSlab resolves double slab) or fresh mutable state (BlockLiquid allocates flow-cost map).
- Ordinary BlockAir and BlockStone show why a narrowly audited built-in allowlist could be studied: static DEFINITION, constructors delegate to the normal base, no observed no-arg isSolid override in those classes; BlockSolid's side-aware override is not the queried method. This is source-level illustration, **not** an authorized shortcut for every registered state or proof of the actual hot class mix.

## Requirements to reopen

1. Exact frozen Stage703b core+adapter bytecode/source match for audited allowlist, actual constructor hierarchy and all side effects; no production stacking or assumption of class/registry purity. This audit did not independently obtain/rebuild the frozen jar.
2. Actual native per-state/class/constructor workload witness from the locator path; count candidate-eligible operations rather than assuming all weighted samples are eligible.
3. If there is a sufficient safe subset, check the exact canonical state (not equals/hash), resolve current constructor by the original hash-first/ID semantics on every use, and require exact allowlisted constructor identity, avoiding mutable-property-dependent states, custom/dynamic/unknown cases, and all unproved constructor side effects. Preserve original fallback/exception path. Use no global identity memo; no registry reload bypass. Any metadata shortcut must be default-off, bounded, and prove its exact state/constructor contract.
4. Only after exact source/proof and actual positive operation witness, run paired pinned-native tests (fixed complete raw/ACK/identity/cold parity, no fake completion), actual grounded movement, throughput and near coverage, seed999 and seed20261228. A reduced allocation count alone does not establish survival acceptance.

No candidate or optimization is promoted. The remaining unresolved bottleneck is real, but this broad path cannot safely be memoized from the evidence.
