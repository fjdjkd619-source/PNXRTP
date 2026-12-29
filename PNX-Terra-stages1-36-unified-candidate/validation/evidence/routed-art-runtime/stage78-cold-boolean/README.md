# Stage78 — no false-success boolean load for cold-held native owners
Scope: cold PENDING quarantined four-owner fixture only; not production recovery.
Real old clean CI Stage76 Core 3d0f64b689c315845e44fb9ca307f2e8dc527a476acf56a1f9964466c8ab39a4
(artifact18133576750, exact ZIP and 1630 SHA paths). Reproduced on the
stopped disposable copy: all four ordinary COMPLETE futures and direct
lookup paths refused, yet Level.isChunkLoaded, Level.loadChunk(false)
and Level.loadChunk(true) returned true for each physical cold-held
owner (12/12 false successes). Native provider physical membership is
deliberately different from a normal loaded chunk.
Patch78 examines the exact loaded IChunk and excludes cold held owners
from both public boolean checks without changing provider membership,
ordinary warm chunks, or generation/physics authorization. The cached
load path now fails closed; the previously uncached force-load path
retains its existing exception semantics when generate=true.

Canonical Core and exact staged standalone replay changed only the two
boolean methods. Full staged source replay from 94366754702c88cdeea4a2f6316a6785c1099251,
Terra 016961c19c41c2501737599175937ae40699beb1 and adapter
74318b4a1eae95322550f12d5eb8a76d92a93731. Reverse patch check on exact
staged source succeeded. Recompiled staged Level using JDK25 and
Lombok1.18.48, overlay replaces only Level.class in old clean Core
(other ZIP members independently byte-identical; CRC clean).
Diagnostic Core SHA256 89514e8bb1ff6077812c3a3029c82c24991ce3abfb8f97a8d80c2e634c74abd5.
Five actual native JVMs: PENDING and released source checkpoints killed
137; old cold red 12/12; fixed cold green 12/12 refused, four physical
owners raw/persistent hold exact and uninitialized; separate released
cold four public COMPLETE owners and all 12 boolean calls normal, four
gold markers raw, no holds. Source stopped world hashes unchanged.
No user world, no Nexuz, no actual player, no claim of cold group
recovery or cascading effect settlement. Clean CI build of patch pending.

Reproduce with run-native-hold-boolean-boundary.py OLD_CORE JDK FRESH_OUT
then the same command with NEW_CORE appended. This is intentionally a
staged diagnostic, not deployable release certification.
