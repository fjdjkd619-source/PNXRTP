# Stage86: exact native cold checkpoint reservation

Scope is a short-lived retention lease only, not a PENDING effect replay,
initialization or publication authorization. Stage85 clean CI 52515642419
SUCCESS at 0ea5a789, artifact 18142607800 e3879a3c...: archive CRC and
all 1630 SHA manifest entries verified; shipped Core
867471ab1b29ffe5bbde39fd11c095489f0903c4e600d0d12f38e32635a2423f,
adapter c21e697bce2ae15a846d9294fad8eb08e0e32a17c9b2f43fa31cf23f4450bb80.
Actual pinned standalone source Stage86 compiled over this exact Core; ZIP overlay
402d658aba70960748ac9ffe6051e9623ae5d409245bc9e268879e6d197f719a
changes precisely Level.class, Chunk.class, LevelDBProvider.class and adds
Level$ColdGenerationReservation.class. CRC and all other members identical.

Actual stopped marked true-flat PENDING baseline copied from Stage84, all
four cold physical owners / 786432 canonical block-layer cells. On clean
Stage85, checked observational proof passes, then real forced Level unload
discards one owner: RED, child 137, 6.04s. This is a physical-identity gap
not proof of data corruption. New exact native Level reservation takes all
members or none on the primary thread and pins the same physical Chunk
instances while the checked adapter snapshot and the live recheck run.
The cold hold itself is unchanged: no initialization, availability, COMPLETE
callback or effect permission. Force-unload is refused through Level,
provider and Chunk; replacing a persistently held owner through provider
setChunk or putChunk is refused, pinned relocation and direct staging of
hold release also refused. Duplicate/reserved scope, foreign thread, missing
subset and tampered raw receipt fail, and failed preflight releases the
transient pins without changing disk hold. Valid repeated acquisition and
release preserve exact full-state proof. GREEN child 137, 6.78s.
Stopped original source tree unchanged, no user world accessed.

Independent native warm-fenced six-JVM regression on final exact overlay:
PENDING 8.28s/137, cold 7.18s/0; mid-effect 9.03s/137, cold 7.23s/0;
SETTLED 13.31s/137, cold 10.81s/0. Direct24 + causal48, all eight native
gravel land, six-JVM cold behavior and 786432 full cells exact effects
1879ace5e694fc361716814f0ecb3c2232e37b35049582f0535cb56c6ec8e685.
No production caller, no active pack change, no Nexuz or client proof.
Next gate: private cold runtime access confined to held identities without
ordinary initialization/public exposure, native RUNNING-before-first-effect,
atomic settled commit and one-time normal lifecycle only after release.
General native actors, scheduled/random effects and cold RUNNING uncertainty
remain open. The ordinary PENDING saved world with legitimate ticks is still
explicitly unsupported, not sanitized.
