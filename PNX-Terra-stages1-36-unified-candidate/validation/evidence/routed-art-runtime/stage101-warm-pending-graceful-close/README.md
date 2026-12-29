# Stage101 — verified durable warm PENDING handoff on ordinary Level close

Stage100 deliberately disallowed abandoning a native-started group: ordinary
runtime close could time out rather than individual-save an uncertain group.
This stage gives **only independently verified still-PENDING** held checkpoints
an exact close handoff. Runtime owns the exact group claim, registers a
one-time native proof callback after the original durable readback, and
rechecks that full native PENDING snapshot and actual unacknowledged WAL on
the stable primary Level close context. No runtime monitor is held across
native/journal reads. Only on verified success remove exact pending handles
and generation-task retains; leave native serialized hold and physical pin
closed through provider teardown. No per-owner save, ACK, effect dispatch,
public availability or effect replay. A failed proof leaves claim and WAL open
for retry, never individual fallback. An effects path must permanently revoke
the PENDING handoff before native dispatch; it cannot re-register after revoke.

Stage99 clean CI52555640680 SUCCESS; source c79d200df7aae656d065e19eb39b63fe39773214;
artifact18160990249 114193461 B SHA dd9c67e40048269ddc9f988ab3d278e6d5096b77743c91909eb651a1676d4dca,
ZIP CRC and all1630 SHA paths verified; Core10373bec0fc7311afc4e208275acda647ed5eb0940bea48edd0d1f4817cc4ad8,
adapter87b4aa79a1710607be13e5d6873a895188f8deb38d47876d4604b3a18a3f405d.
Stage100 remote798a98d8b10e0e2afb6ecd978c9352077027d1c7; CI52557325397 pending.

Exact actual Stage101 diagnostic Core unchanged from Stage100
3c8b5ff9c88389f85cbc24716b0cf07b936e69a2afc275d833c4d29c00bdf3f1;
adapter f7f14d6d4b33977fedde166a539d69e8964fecea0325d47f9cafeb8e84720f6a,
11 exact changed/new entries, untouched entries and CRC verified. Two separate
native normal-world warm PENDING then actual console stop + cold effect and
cold reopen sequences: preliminary stop exit0 20.61s, cold18.62s and subsequent
cold pass; final stop **exit0 17.92s**, cold actual settle19.39s/137,
independent cold settled19.94s/137 (only marked child fixture killed after
proof). Actual server logs show verified durable PENDING group handed off
owners=4, no close drain timeout/Level close abort. No false ACK during
graceful stop: unchanged exact 1252 B seed WAL
87874697164c2e59a52d3e26a1443794a2addd8d8a4f8bd4258c9f3586585df7.
Independent cold readback and actual 8 native gravel landings/24+48+48,
786432 cells, exact26 frozen ticks, all4 WAL ACK before each genuine native
ChunkLoadEvent once, same full effects digest35de6952….
Final settled and cold WAL exactly1764 B
efe043bb05d15889e40ceff34e8d834191f7460526b8927437f20b03df52c1f4.
Original source world/WAL unchanged. Existing neutral runtime contract
PASS, ownership50 and new PENDING_GROUP_SHUTDOWN_PASS10: actual journal in
Level stub, injected proof refusal leaves all4 prepared handles and no ACK,
subsequent verified close succeeds, actual WAL cold reopen confirms ACK0 and
all4 completed source anchors. First attempt at combining tests in the same JVM
correctly refused a different process-wide journal root; separate main process
preserves the root invariant.

Repro latest run-native-wal-bound-group-settlement.py CORE ADAPTER
EXACT_STUDY11_PACK JDK FRESH_DISPOSABLE_DIR --warm-shutdown. Entirely isolated
marked actual world. No live server, Nexuz, real player, or full production
acceptance. **Next** actual warm native effects accounting, exact RUNNING
checkpoint and durable warm SETTLED+ACK+release, terminal claim/future
ownership. Production post-storage-COMPLETE hook remains individual; real
in-flight RUNNING shutdown, actor/fluids and full performance remain open.
