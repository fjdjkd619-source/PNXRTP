# Stage80–81 — neighbor scheduled tick isolation and owned synchronous causality

Stage79 deferred ordinary normal updates on held generation owners, but
native scheduled and random schedulers still classified neighboring
physical COMPLETE owners as live. Actual native isolated RED: scheduled
water crossed a boundary into a durable PENDING neighbor, and the random
scheduler consumed its pending entry. Stage80 explicitly excludes
publication-pending owners from live-area admission while retaining
physically COMPLETE targets for retry (not lost). Actual native red
child137 23.89s; green child137 17.35s: both queues deferred while held,
native water again crossed only after actual durable release. Test uses
real native scheduled water and random pending-entry counts, not a claim
of arbitrary fluid settlement. Exact staged scheduler-only overlay
53fec1cdd2fd2db63dc7b096745ad312657bc5c1c1c6e661401d8ad9d93633e0
(two class files changed relative to Stage79; all others/CRC verified).

**Regression found:** repeat original Stage77 group on Stage80: PENDING
and mid-effect/raw cold checks passed, but normal continuous settlement
RED4/8 landed, zero actors, direct batch drained24. Stage79 ordinary
deferral also held legitimate untagged synchronous descendant updates.
Do not promote Stage79 or 80 alone as a full fix.

Stage81 represents explicitly owned synchronous causal descendants in
the normal queue, with a Level-local ThreadLocal scope only during an
admitted native update. Exact retained owner membership checked before
reading any descendant, bounded 24576 aggregate causal subjects, reserve
before enqueue, failed admission poisons the batch; no generic ordinary
bypass. Direct drain remains the original direct count. Independent
synchronousCascadesDrained future tracks direct + discovered synchronous
normal queue descendants only; cancellation/failure fail closed, not a
full effect settlement signal. No asynchronous actor, scheduled fluid,
redstone, arbitrary plugin or cross-thread effect authorization asserted.

Actual staged diagnostic Core SHA256
992fe212f6000f945dcc38eda69e878d7b21c5e76264d8a2d7163166d84d2bee.
Exactly Level.class, Level$QueuedUpdate.class, OwnedNormalUpdateBatch.class
changed from Stage80 diagnostic overlay; all other ZIP entries verified.
JDK25 + pinned Lombok, replayed exact standalone sources, reverse checks of
patches 80 and 81. 6/6 batch JUnit (prior four plus separate cascade
future, bounds/cancel after direct drain). Actual six JVM Stage77 repeat:
PENDING crash/cold, native mid-effect crash/cold raw baseline,
continuous direct24 plus synchronous48, all eight gravel landed,
all786432 two-layer canonical cells exact, native SETTLED+hold release,
child137 then cold ordinary four owners, exact historical effects digest
1879ace5e694fc361716814f0ecb3c2232e37b35049582f0535cb56c6ec8e685.
Actual seventh isolated negative: admitted direct gravity subject on
edge, descendant would escape retained group; explicit failure after
RUNNING, no foreign owner admission or forced outer load, both futures
failed and private hold remained. No live user world. Clean CI pending.
Full cold PENDING authorization, uncertain RUNNING recovery, global
entity/block-entity and asynchronous/scheduled effect ownership, pressure
and durability of ordinary deferred queues, natural production integration
and client acceptance still open. No Nexuz.

Final diagnostic Stage81 separately reran actual Stage79 ordinary held
and Stage80 neighbor scheduled-water green fixtures: child137 12.56s
and 9.81s, exact native markers. Ordinary unrelated update stayed held while
owned native effect ran; scheduled neighbor water and random pending entry
remained deferred until release. This guards against merely reintroducing
the original leaks to repair the gravity cascade regression.
