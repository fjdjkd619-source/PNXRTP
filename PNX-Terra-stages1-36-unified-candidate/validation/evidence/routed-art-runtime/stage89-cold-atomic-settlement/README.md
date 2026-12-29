# Stage89: narrow whole cold PENDING lifecycle reaches durable SETTLED

Actual final pinned standalone source Core
19058d7adb191ad32762a52a216f8f4f90b21156ae9688ff206a9d3a3c98f584;
exact diagnostic ZIP vs Stage88 changes Level.class, Chunk.class,
Level$ColdGenerationReservation.class and adds its SettlementCheckpoint
class. CRC, entry membership and all other contents verified. This is a
real marked true-flat actor/tick-free PENDING source; no production caller,
no actual Nexuz/player or ordinary normal-world scheduled-effect claim.

Core retains exactly one owned native batch in the private reservation.
Requires durable-start, direct+sync+actor queue drains, no failed actor,
no retained late actor, all actual owner normal, scheduled, random,
generation queues and live actors/tiles empty. Adapter separately binds
independently expected final canonical two-layer terrain per exact owner,
verifies one native LevelDB raw RUNNING baseline/session/hold snapshot,
native actor digests/limbo and metadata, sets same SETTLED receipt for all,
then atomically writes actual final terrain + receipt + removal of the raw
holds. Independent raw readback before public lifecycle verifies exact final
terrain and receipt/hold absence. No ordinary ChunkLoadEvent before the
durable commit; one normal callback per owner after readback and transient
publication confirmation. Public reads/async unavailable before release.
Wrong independently expected final digest and premature completion are
actually refused with still durable RUNNING/PENDING baseline. User's world
untouched.

Actual preliminary after-sync control found an additional direct confirmation
gap: old private marker allowed direct confirm/setAvailable=true before
ordinary init, although ordinary lookup remained hidden. Marked native RED
child137,10.80s. Final Chunk pending flag includes private runtime marker;
direct confirm refuses while marker active, direct setAvailable remains false.
Final actual native post-sync callback verifies raw SETTLED4, raw hold0,
ordinary public0/callbacks0, both direct flag attempts refused and foreign
async/normal lookup refused. Controlled kill before any public lifecycle.

Six actual final JVMs:
- full PENDING resume to SETTLED/public, child137 12.82s; cold normal restart
  child0 8.73s, full exact cells.
- controlled precommit crash after live receipt staged (no sync), child137
  12.09s; cold raw RUNNING (hold retained) refuses and reconstructs original
  full baseline, child137 7.30s.
- controlled after-sync/prepublication crash, child137 11.84s; cold normal
  restart child0 9.00s exact actual effects.
All 4 owners, all 8 true vertical gravel landed, direct24/synchronous48/
actorLate48, queues0; 786432 canonical cells exact and same independent
final effects digest 6d900d35fad048060dbd51cd85f55189b21efcf97218f16f813607e79bcb5175,
four ordinary callbacks exactly once on both natural success and each
cold settled reopen. Original source tree SHA invariant.

Native annotated event registration in the initial fixture failed with
Java25 InaccessibleObjectException in optional ASM MethodEventExecutor
without --add-opens; switched the fixture to actual explicit non-reflective
PluginManager.registerEvent (not a fake lifecycle). Separate core regression
will fix optional fast compiler fallback; no JVM module flag relaxation.

Limits: restricted real flat PENDING baseline verified empty before effects,
only dry stone/air/gravel and player-free scope. Production Terra's ordinary
normal-world scheduled actors/ticks, cold RUNNING uncertainty, WAL projection
receipts vs complete raw terrain identity, real native multi-client scheduler,
lighting/weather metadata, target performance and complete production caller
remain OPEN. No final 95%/99.9%.
