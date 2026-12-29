# Stage69 ordinary generation isolation, 2026-12-29
Clean CI 52451748784 (source 3fea87ef…, artifact 18116226990, ZIP SHA256 2e290fa0522b4a54b31f6ccdc83bc1b4b2e9323875d8080126aa7900ed5ecc58) Core 84867ac7440a250ae897dc9115df08aae9d377b6910eecced937587dee46ed6a and adapter b04814c7db83bc9a5a44e70145c690de6b86716508242c9357d883fd81dc72f5. Same active Study11 pack 74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8, 1591 files, full reach 256, same seed; heap-only local fixture, not Nexuz. Only the second test selects V9 native-derived index overlay 4157951d81429acdcc34ce6eace75aafecef5eb658a6e3a20178489c305090aa with the new isolated test-only `--diagnostic-art-native-derived-only`; no grouped placement or stable terrain, normal per-placement WAL force in both.

|Metric|Clean|Native-derived only|
|---|---:|---:|
|Strict 420s persisted|0/5 FAIL|0/5 FAIL|
|Anchor starts/completions|543/543|945/945|
|Placement frames|110192|205341|
|CRC frames|111278|207231|
|ACK / unfinished / torn|0/0/0|0/0/0|
|WAL bytes|48224922|89106353|
|VmHWM KiB|2023204|2057980|
|Runner/child|1/0|1/0|

WAL clean SHA256 8dca0911ee77116f69392a767bab0a1894f82aa925bc12eb5beae006a797e277; native-only cbeb5558cae59113e7e60a1fa0371756f7ac43022e0fffe0aae63eed30d35fa0. Native-only +74% anchor completion, but not acceptable performance. Common completed anchors 481, identical 396, 85 differ both in placement multisets ignoring ordinal and last-per-anchor block maps; 6177 distinct differing cell locations. Different derived backends can change execution ordering, so this is not proof of causal attribution to storage itself; same-backend reordered and receipt-bound immutable terrain must be verified before changing production semantics. No ACK was available to compare. No production promotion.

## Ordered shard-directory experiment
Separate patch retains each file force and atomic replacement, preserves ordered operations, batches only actual parent-directory fsync after all post-WAL mutations. 25-target contract: 52 ordered mutations to 27 parent syncs, readers wait, injected IOException/Error fail closed, exact WAL and all target projections recover. Xmx1536m legitimately refused admission; Xmx2560m passed. Real stopped WAL anchor(0,-1), 187 placements/5 targets: identical 218/218 shard files; baseline291/222ms candidate187/250ms. Anchor(0,-7),1781 placements/5 targets: 1507/1507 identical; baseline664ms candidate957ms. No consistent speed gain: canonical shard index remains unchanged. Rebuild patch SHA256 23199b663017c3105c6432bfeb65e974207f090d116f0068337e26b316d190bc; no production activation.

## Receipt-bound foundation
New explicit `PlacementJournal.openPolicyBound` requires independently published exact identity receipt, canonical parent and exact world-hash WAL name, no symlinks, verifies again under exclusive WAL file lock. Live events, replay and checkpoint enforce expected world SHA. Doesn't create or retroactively bless legacy worlds; no production caller. Direct actual-source native contract covers positive cold/checkpoint reuse, wrong receipt/path/lock/foreign world/mismatched WAL/checkpoint refusal, legacy refusal; source proof is `PolicyBoundJournalTest`. Next implement narrowly isolated fresh-world receipt-bound native immutable input witness before any runtime production policy selection. No claim that normal generation is deterministic or strict-ready.

Full neutral contract passed on JDK25 with only pre-existing [try] lint category disabled in the local javac wrapper; normal Java21 CI configuration unchanged.

Follow-up correction: an empty set of complete projection targets must never yield a positive `five_target_winners_match`; the comparator now requires all five target closures. Rerunning the exact two stopped WALs confirms all 481/85/6177 counts; five-target receipts and winner equality are both false/unproven. Original output preserved as historic evidence. Durable policy bind also requires the exact expected world hash in the WAL filename, not merely a syntactically valid hash. New wrong-world filename test refuses even an otherwise valid unpublished receipt with no file mutation; direct receipt contract (including competing pack identities), native policy-bound and native legacy refusal all pass. The 36-member data checkpoint PNXRTP-Stage69-ordinary-divergence-private.zip, 14988126 bytes, SHA256 3ef9f61ecd19247c511ff44b123bf2eaf4792db19b58a5485fdfa1e04c47bf2b, contains the two CRC-checked stopped WALs, scope evidence and the original comparator, privately retained. No actual client/real host claim.

Explicit `PnxGenerationJournalRuntime.openPolicyBound` now derives the receipt identity from the world's actual name/seed/dimension and supplied previously verified `LoadedGenerationInputs.Evidence`. Uses the same Level lifecycle registration and cleanup path as ordinary runtime. Direct compilation against exact actual Core/adapter succeeds (legacy deprecation warnings only); neutral Level lifecycle contract demonstrates prebound startup, one authoritative start event, clean close/reopen, mismatched evidence and legacy refusal with byte-identical WAL. This test uses synthetic evidence and a neutral Level stub; **no TerraGenerator/runtime caller, real input attestation integration, normal generation or production policy selection yet**.
