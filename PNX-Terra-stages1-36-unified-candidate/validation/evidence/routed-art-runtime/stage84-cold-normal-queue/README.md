# Stage84 — native cold admission proof also sees ordinary normal tick records

Stage83 did not check the legacy pendingNormalTickBlocks extra-data key,
which the actual native LevelDBProvider restores on ordinary init, or
ordinary global Level.normalUpdateQueue entries targeting held cold owners.
Actual native old Stage83 proof accepted all three:
1. valid raw persisted normal record (mutation on a disposable DB copy);
2. valid loaded extra-data normal record;
3. real ordinary queue entry at an exact held native owner's coordinates.
No activation occurred, but these were false positive empty proofs.

New Stage84 proof rejects presence of raw or loaded normal record and
uses a bounded exact physical-owner scan of the real Level global normal
queue before and after the checked snapshot. No queue consumption.
Multiple ordinary entries for unrelated owners are allowed; over 24576
inspected entries conservatively refuses rather than doing unbounded work.
Observational read-only, not an exclusive mutation lease or activation right.

Exact diagnostic Core bb007704657efee18fede6dc243f5c732f81a1a1395d2efb57fcff7a96ea9566
based on Stage83 335c6496…; Level.class only changed, whole ZIP CRC verified.
Real RED old Stage83 native child137 8.10s.
Final GREEN actual child137 8.55s, all three invalid scopes refused including
raw/load and global normal, 24577 unrelated entries hit cap without consuming
them, unrelated single entry accepted, original raw and queue state restored.
Actual new full seven-JVM Stage83 regression passed:
normal scheduled negative, flat PENDING seed, native RUNNING kill, cold PENDING
786432 cells +13 restored raw negatives, cold actual RUNNING refuse, generation
queue and live limbo negative, all source world trees unchanged.
The canonical Stage84 Level patch replays exactly against previously staged
Level. No general scheduled/actor/limbo recovery, cold private runtime
initialization or production integration has been activated.
