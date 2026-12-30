# Stage82: global Level actor ticks must not bypass private publication

## Identity and reproduction
Clean CI 52505718298 SUCCESS at source 262957645f54c2821917139b64fbea71d32b8d95.
Artifact 18138796671 ZIP SHA256 fab04121192fcd15408dc9a3a1178f62dc6f5273b1653c1ca9e9e51eae662102,
CRC and all 1630 SHA256SUMS entries verified.
Clean Core 8d347ce8822f94e2e4ac8d0dbd1f492e08ba1222a3e17c9b73ed35108c83a1d2;
clean adapter a8fabda6da040abca36c89c31dd9e65d8cb7eb34c1e8ba35df55d5f426c370f7.
Clean six-JVM native Stage77 regression also passes independently (not a production caller).

The actual native Level global entity and block-entity loops bypassed the Stage79/80
per-chunk publication gate. Marked fresh normal-generator four-owner fixture: real preexisting
falling-gravel actor and burning furnace were registered before the durable PENDING
4-owner group was armed. Old clean Core moved actor and consumed furnace burn time
before RUNNING. No user world or player involved.

Staged patch82 checks both exact current chunk reference and actual physical
cached coordinates; ordinary held entities (including async prepare) and block entities
are deferred, not discarded or activated. Narrow exception only for an exact native
vertical gravel actor born inside an admitted owned normal effect, using runtime actor
identity, exact retained Chunk instance, durable hold identity and the batch's failure
state; motion must remain strictly vertical centered in its cell. Unsupported privately
born native actors poison the owner. Bounded 4096 permissions per Level; removed on
actor removal/close; removal outside admitted tick poisons owner. A late failure remains
observable through batch.hasFailed() after both historical queue-drain futures finish.
No generalized actor permission, no recursive scheduled/fluid ownership or settlement claim.
In particular, ordinary actors moving from outside into held space, native external
plugin changes, asynchronous descendants and cold PENDING/RUNNING authorization are
still open, and the production integration remains disabled.

Final diagnostic JAR c42d56ba5cdc3e3c1a78d491daffc8720a0d76e4571e44475d3339e4bf005f5c
built from the replayed actual standalone source against clean Stage81 Core. Exactly
three changed/added ZIP members, all other member CRC/size unchanged; whole CRC pass:
Level.class, Level$OwnedVerticalGravel.class, OwnedNormalUpdateBatch.class.
Preliminary jar-tool overlays also ran but rewrote two multi-release module descriptors;
the final exact Python ZIP overlay was independently retested. Patch replay from exact
Stage81 baseline produces byte-identical changed Java sources; canonical root applies
without conflict. Clean Stage82 CI still pending.
Unit: 7/7 (late actor failure after both drains included).
Native ordinary RED=child137 11.10s; final GREEN=child137 13.01s (ordinary actor/furnace
clock unchanged while held, resume after actual durable release).
Final negative=child137 13.61s, mutate owned actor's horizontal velocity via native
setMotion; no further tick or position change, batch failure visible, durable RUNNING held.
Final six-JVM Stage77 re-run retains exact 24 direct, 48 synchronous descendants, all
8 real gravel landings and 786432 canonical block-layer cells; same effects digest
1879ace5e694fc361716814f0ecb3c2232e37b35049582f0535cb56c6ec8e685, cold PENDING/RUNNING
quarantined and cold SETTLED normal. Durations diagnostic only (parallel JVMs).
