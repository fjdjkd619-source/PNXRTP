# Stage98 — durable native SETTLED while held, WAL ACK, then release

**Scoped isolated actual PNX proof, not production scheduling.** Native effects
were previously independent of WAL acknowledgement. Releasing the persistent
hold in the first native SETTLED write would permit ordinary cold initialization
after a crash before WAL ACK. The new v3 path keeps the serialized hold during
the first native SETTLED sync, verifies the entire raw/native checkpoint, commits
the exact current WAL group ACK under one journal lock, rechecks ACKs, and only
then removes the four holds in a second native sync. The old v1/v2 entry points
still reject v3. A separate v3 reservation derives its roots and placement
digests from actual completed WAL anchors and revalidates before activating.

## Clean input and independent repeats

Stage97 remote f6efa69ba2ce198061e70c7f058cbe643b97d24f; CI52546857075 SUCCESS,
artifact18154928585 ZIP114183852 B SHA256
0dcf3e7ce6f5a617814272ffd482f43356726258159b0d081de11c82596d3caf; CRC and
all 1630 SHA paths verified. Core 3cf8d3c8102b60e99d1b995ec13651360629b375e45e7ab4c9667c0ee367b86c;
adapter 28e879b82a814073b7e328bc19e05cfa2222360ab9f1b8015099936a0a4f355c.
Active Study11 exact 1591-file pack unchanged. Independent clean Stage97
native two-JVM v3 PENDING observational repeat passed 15.31/12.08 s, source unchanged.
Eleven-panel CI52545585314 SUCCESS.
Stage96 clean native independent nine-JVM repeat all PASS (seed10.81, mutation7.30,
active mutation8.04, settle10.85, cold9.55, precommit13.81, cold RUNNING8.84,
postsync14.31, cold SETTLED10.30 seconds); private Stage96–97 stopped fixture
archive 359255 B SHA cefdfce92afea2dfba0fe031b6c7683fe3f5f07f65bc50e7bcd9c722c6932727,
173 verified paths, Library libfile_fde3_f-08175613c86c8191a5531264bd099f19_ec12372c978881918cff54d7d509809c.

Stage98 test Core exact one changed ZIP member (Level$ColdGenerationReservation.class),
SHA 3f415a2cfc5ae9bc6a96f4835bb3f8479abfcf7ba821ccac29f8908a5bc8287a
compiled from pinned replay source with Lombok (not root-only source).
Stage98 final adapter exact19 changed/new members, SHA
c502acb08e445d1fe202c71c60e214d1e84d4951afda3f659fe79bba21fda2f6.

## Actual normal terrain, not a flat world

Fixture reentry only; four native retained owners, four actual prepared target
handles, four started/completed WAL source anchors, four resolved roots. Real
native dry pool plus unchanged 18 natural scheduled and 8 explicitly seeded
future queue rows (22 scheduled + 4 random). Match all 786432 canonical
two-layer cells, eight exact raw tick keys, 8 real falling gravel landings,
24 direct +48 synchronous +48 late actor descendants. Full independent native
effects SHA 35de6952a0cf805c04688f3d946f0307db270603d35388508f21d5488815b45f.
Seven marked, isolated actual child JVMs killed only after their recorded marker:

| Case | seconds | observed |
|---|---:|---|
| seed | 16.85 | v3 PENDING, hold4, ACK0 |
| settle | 30.70 | exact final native effects, ACK4 before EACH actual normal ChunkLoadEvent, callbacks once |
| cold settled | 18.62 | exact same raw/live final terrain and ACK4 before each normal callback |
| pre-ACK capacity fault | 21.38 | actual native SETTLED + hold4; WAL refusal, ACK0, callbacks0 |
| cold failed ACK | 13.81 | exact raw final terrain + hold4, ACK0 and manager public requests fail; blind PENDING replay refused |
| post-force derived history failure | 18.14 | authoritative ACK frames forced; poisoned journal rejects reads; native SETTLED hold4, callbacks0 |
| cold post-force | 14.42 | actual replay reconstructs four current exact ACKs; hold4, public0, no blind PENDING replay |

Independent unchanged source. Actual seed WAL 1252 B SHA
87874697164c2e59a52d3e26a1443794a2addd8d8a4f8bd4258c9f3586585df7
(12 events); successful and post-force WAL 1764 B SHA
efe043bb05d15889e40ceff34e8d834191f7460526b8927437f20b03df52c1f4
(16 events), both corrected cold copies byte-identical; failed pre-ACK WAL
byte-identical to seed. Preconditions reject premature settlement and wrong
independent final hash. Source files and inputs not modified.

Journal test SETTLED_GROUP_ACK_PASS: 4 preflight negatives unchanged WAL,
2 exact retries, two valid-prefix/torn-tail repair cases byte-identical,
one stale prior ACK refusal, one post-force derived history recovery.
Existing PlacementGroupDurabilityTest, PlacementJournalPoisonedFailClosedTest
and PlacementJournalDigestValidationTest pass. Actual independent v2 regression
nine JVMs pass, same 786432 cells, exact raw tick bytes, queue mutation refusal,
precommit RUNNING and postsync normal cold proof. Timings in run logs.
New group ACK test wired into fresh-build CI. No native production activation.

Repro: compile the pinned stage patch into Core (CI applies it after Stage96);
run validation/run-native-wal-bound-group-settlement.py CORE ADAPTER
EXACT_STUDY11_PACK JDK FRESH_DISPOSABLE_DIR. Use physical storage with enough
budget, not tmpfs; no policy bypass except existing explicit heap-only fixture
flag for missing cgroups. No live server.

**Remaining critical:** SETTLED+hold is now safe but not yet recoverable by a
general authorized release path. Next independently verify exact held SETTLED
native receipt, baseline/final effects and actual WAL (zero/partial/all ACKs),
complete missing ACKs idempotently and release the entire group without
replaying native effects. Production warm prepared dispatch and immutable
source ownership throughout asynchronous effects, actors/fluids, user clients,
host performance and graceful close remain open. No acceptance inflation.
