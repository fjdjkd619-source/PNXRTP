# Nightly operator: live policy identity audit (source-only, blocked)

Scope: exact Stage790 nightly plugin and Stage703 native binaries used as frozen basis. Stage796's actual run is untouched. No implementation, changed runtime, workflow, deployment, host, user world or claim of progress. This audit supersedes the assumption that a safe identity is already publicly accessible in the preceding source-only operator proposal at `d64720ed65f00edca171bf99b8359da014f82bed`. The user should **not** run the proposed night command.

## Actual binary evidence

Independently downloaded and parsed in memory the exact Actions artifacts (SHA-256):

| item | pin |
|---|---|
| Stage703 outer artifact 18424709368 | 5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722 |
| Stage703 inner ZIP | 2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8 |
| Stage703 core JAR | 89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02 |
| Stage703 adapter JAR | 6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0 |
| Stage790 outer artifact 18471385165 | cde4c9a1c96a21320f8e8a1223f43ce1feaeb9831b33d91511c6f9dcd98370b0 |
| Stage790 plugin JAR | 4a721156fbb33b182a4ce8ae5757ade17695b38135f151e35e98084ed3719182 |

See actual-binary-proof.json for class SHA, JVM access flags/descriptors, Code attribute SHA, selected references and entire public descriptor scan matching PnxGenerationJournalRuntime or GenerationPolicyReceipt Identity within Terra. Core major69; adapter major65. Source pins below are Git blob SHAs, not interchangeable with binary SHA256.

* TerraGenerator `journalRuntime` access 0x42 = private volatile; `getJournalRuntime(Level)` access 0x22 = private synchronized; bytecode references actual verifiedGenerationInputs and openNewWorldImmutableBound, openPolicyBound and legacy open, each writes runtime. Cannot reflect into it or call it merely to inspect: it opens or changes state and hashes actual input files. Its existing public usesScopedPlayerViewStages reads production flag only; usesImmutableBaseTerrain reads production and diagnostic flags; getConfigPack/getLevel are not policy/lifetime evidence.
* PnxGenerationJournalRuntime exposes public open/openPolicyBound/openNewWorldImmutableBound lifecycle methods, worldKey and journal, not a read-only current live lookup. Runtime Level, state, shutdownStarted and PlacementJournal boundPolicy are private. The public legacy TerraCrossChunkRuntime.forLevel(Level) returns different WAL/ledger types and no equivalent production identity. NativeFrontierCheckpoint.fixturePolicy is fixture-only. GenerationPolicyReceipt.verifyBound accepts an expected identity constructed by caller and verifies disk; it is not a trusted lookup.
* PNXPlatform.verifiedGenerationInputs(ConfigPack) checks actual loaded object identity, revalidates input files and resets cache on mismatch. Useful at lifecycle binding, not owner-safe and not proof of existing open bound journal.
* PlacementJournal actual boundPolicy private final. Stage794 compaction-only transformation preserves this missing identity interface (transformed class SHA bc69b0c584845babaeced8834fa8d6bd8510a848e6f02672e795dd999324f165). Stage712 sparse-only.
* Stage790 actual plugin descriptor: load POSTWORLD, rtpgen permission pnxrtp.admin, no night usage or Terra depend. Terra plugin load STARTUP. Class-loader adapter visibility cannot be assumed; do not directly import or reflect adapter classes in this plugin.

## Source evidence

Paths relative to repository at d64720ed65f00edca171bf99b8359da014f82bed. Terra path prefix `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/`, core prefix `src/main/java/org/powernukkitx/`.

| relative path | exact source blob | key region |
|---|---|---|
| TerraGenerator.java | bdfb55b0794dac6d89a9d923f92aa61c4a46a6cb | 268–305; 723–730; 769–771 |
| PNXPlatform.java | fd87809de2e3870404fad65b6aab621583f4fa7f | 119–158 |
| crosschunk/runtime/PnxGenerationJournalRuntime.java | 40bef4aeab2d9ed93c47e9190a152904fd1c0230 | 43–52; 166–214; 852–878; 951–979 |
| crosschunk/journal/PlacementJournal.java | eb02198f1c46933a9561bc710f9e398052304d29 | 48–79; 114–175; 2349–2358 |
| crosschunk/identity/GenerationPolicyReceipt.java | 7fe2cfd35b848f93293aae7fdbf3f7ae3f94f5d6 | bind/verifyBound |
| crosschunk/identity/LoadedGenerationInputs.java | d4f0c16266c225b807362309fa89014f3dccc746 | captureEngine/revalidate |
| crosschunk/scheduler/CrossChunkDependencyScheduler.java | 2e68b5c3fb96ca7f368f5fdf5f9fb3552ebae1e0 | 667–674 |
| Server.java | 323def17e5b06aa633ad45f84e8138d850f595d9 | 290–312; 1343–65; 1498–1503; 1837–55; 3324–3371; 3506/3612; 4052 |
| command/PluginCommand.java | 50e4bb1527597222ca615850d0df4862e7cfd171 | 110–125 |
| command/SimpleCommandMap.java | 1eaad3750a05354932409d5cd0192e119235bdbc | 472 |
| level/Level.java | 22cc152d6cf79edda366f2273e81d165e3587266 | 412/489/585/602/608, 671–685, 1005, 1088–1145, 2174, 7639–7643, 8831, 8918–8926, 9529 |
| level/generator/Generator.java | 943066a0005310125acaab8e1a1f57d55c09ea5a | no native receipt accessor |

Stage790 source transformation `653f57d4c8c23758d61ebde61579afcfb6e4fdca`; generated main source blob `385e2a0b5175976c8332a2ba6f19b6efd230a238`, donor Stage786 `c0b38664cecee3682bbc407f197f96c6e9407f86`, Stage613 donor source blob `4a017c5aa0b5f6880e51cf1fbfea505571e8ed5a`. Donor lines 153–170 permission only and /rtp reload loadConfig; 393–414 start mutates generationLevel/resetPlan and radius/speed/lead from config before enabled/memory/Stage790 pending check. Stage790 adds deadline 1..86400 and arms once, but check is after existing mutations. Cannot use legacy start followed by setters or vice versa for atomic night. Donor 734–765 world resolver case-folds folder/provider and falls back; 914–915 worldKey sanitizes folder and may collide. Native receipt key is instead provider name+seed+dimension. Issue at 669 reserves/request on target Level owner. Timer scheduling at 135 is Server scheduler.

## Conservative future interface, not implemented

First scope is console-only, primary Server thread and **level-thread mode off**. Server.executeCommand reschedules off-thread calls, but PluginCommand directly calls synchronous plugin executor; explicitly reject direct/off-thread entry, not merely trust normal console dispatch. Check console sender object identity against actual server console and permission. Server.getLevels is a raw HashMap, inserted before initialization completes. Loaded map does not prove readiness. Resolve one exact literal folder by equality (no provider alias/casefold/default/sanitization) among dimension0 Level objects, reject duplicate, inspect native Level id/ref and provider/name separately; getLevelByName is provider name lookup, not literal folder. All dimensions can share folder path. Level close marks closing then lifecycle hook before provider drop; spawn and provider seed are mutable despite final folderPath and id. Capture actual loaded spawn center. No disk canonicalization on owner.

Add a minimal immutable shared-core API, e.g. BoundGenerationAdmission snapshot plus default Generator unsupported implementation, and Level forwarding to its existing current generator. Terra override is the only production producer. It must not depend on configured policy, log, a supplied hash, generator class name or on PNXPlatform rehash. Read existing volatile journalRuntime only; verify production immutable, exact Level selection/ref, exact current generator, non-null runtime, and no closing. Runtime supplies immutable descriptor derived solely from actually bound PlacementJournal verified receipt under exclusive process WAL lock at open and a private opaque lifetime token unique per actual runtime instance. No runtime/journal handles escape; token is compared by reference. Require runtime state OPEN, !shutdownStarted, no scheduler permanent journal failure, actual world key/seed/dimension/provider ref/name, actual Level id/ref and literal loaded folder/path, current actual spawn center and bound receipt policy fields.

PlacementJournal exposes a narrow read-only check by tryLock, **never block owner**. Busy yields unavailable. Check non-null boundPolicy, actual production rebuildable mode, not closed/poisoned/failed maintenance, channel/processLock validity; boundWorldKey may be null for untouched empty world; if non-null must match exact runtime key. This must not hash/read receipt/input files. Existing scheduler journalFailure and maintenance failure mean permanent health failure, not generic temporary resource pressure. No new locks held over Level/API/native calls; never hold Generator/runtime monitor while acquiring journal lock (existing runtime->journal and compaction order). Capture final immutable data then unlock and recheck closing/runtime ref/provider/generator/Level before granting. Return reason on unsupported, no open runtime, closed/replaced/mismatch, busy or unhealthy. This is snapshot, not race-free guarantee future requests cannot close after final admission; preserve existing native admission/close ownership and stop drain semantics. No changes to final owner guard or native publication/persistence barriers.

A typed API shared by actual core and adapter is an engine change: receipt engine SHA captures both actual JARs. Do not select or install on existing immutable world, do not transplant or overwrite receipt. Fresh isolated candidate/native positive+negative proof required; separate migration design if ever desired. Do not implement until Stage796 completes and root approves.

Only then design atomic night command: completely validate immutable proposal before any mutation (actual literal world/center/radius, config safe fixed 8/10h deadline, resource/player/owner guard, idle and no outstanding/pending). Single owner commit of complete plan/epoch and deadline; existing producer and final owner must independently compare descriptor token and actual identity, and retain known guard. Repeat same command status-only while active or draining, no rearm; active setters/reload/reset refused; stop retains accepted drain; explicit restart from idle rechecks actual runtime, deadline not reused secretly. Reject all alias/default/invalid world/seed/center/config changes without state changes. No increase caps.

## Required tests before any selection

Exact current binary and source pins/inverse behavior, class-loader and shared API origin; default unsupported unmodified generator; real bound OPEN immutable lifetime success (fresh fixture); diagnostic/legacy/empty null returns unavailable, no lazy opens/no file hash/reads from owner, journal lock held by compaction returns promptly; permanent scheduler failure/poison/processLock invalid/closed fail closed. Runtime close before/after snapshot, replaced same-world same-name different runtime/Level/provider/generator, mutable seed/name/dimension/spawn, duplicate alias/literal mismatch, stale token, nonprimary direct dispatch, level-thread mode rejected. Check zero partial options/epoch mutation on failure, active/draining setters/reload/reset and duplicate commands, same deadline after pause/resume, safe accepted drain, explicit restart. Preserve normal path and actual producer/final-owner guard, bound WAL and native save/ACK/raw exactness. Prove positive+negative on separately reviewed fresh engine fingerprint. None of these new operator tests has been run because accessor absent; no claim of native progress or readiness. No Nexuz/Termux interaction.
