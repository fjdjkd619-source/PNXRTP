# Stage100 — exact real warm prepared native checkpoint, irreversible ownership

Stage97 allowed a reversible prepared group claim only; a claim could be
released even after native checkpoint mutation by an incorrect caller. This
stage checks every actual prepared handle is storage-COMPLETE before claim;
revalidates the independently bound v3 WAL identity immediately before native
mutation; marks all group handles irreversibly reserved before arming holds.
It rejects individual schedule, persistence, ordinary claim release and stale
handle removal after that point. No fallback on uncertain native write.

Warm checkpoint now pins exactly actual loaded, initialized, unavailable
storage-COMPLETE PNX owners and retains generation-task references before
capture. Its separate warm queue stamp allows legitimate dirty pre-checkpoint
queues but guards native mutation/loaded versions, clock, active work and
bounded count. Cold clean-stamp semantics unchanged. Native provider/Level/
Chunk unload, replacement and relocation are fenced, ordinary direct hold
release is explicitly refused. A complete raw checked DB snapshot after native
PENDING sync revalidates exact two-layer terrain, actual WAL roots and current
projection digests, full raw/live frozen tick certificates and physical pins.
No native warm effects, ACK, public future or ordinary release permission.
The reusable warm checkpoint code is NOT yet called by production.

Stage98 clean independent seven native JVMs on clean Core05d08b76…/
adapterbabe2b7f… passed (19.42/17.71/17.36/17.61/12.86/16.61/14.38 s),
source unchanged, exact two-store held failures and independent cold readbacks.
Hollow Star remote0b99d1f CI52554340342 SUCCESS.
Stage99 remote c79d200df7aae656d065e19eb39b63fe39773214, CI52555640680 running.

Stage100 diagnostic Core3c8b5ff9c88389f85cbc24716b0cf07b936e69a2afc275d833c4d29c00bdf3f1
exact six changed members from pinned replay. Adapter final
41dc9a10130bffd56cedf86c7ee3a8ab49ddc52e0e6d588f9cd9d53e621b5f15
ten changed/new members, CRC/unchanged ZIP entries verified.
Marked native actual normal terrain, not flat: same 4 actual prepared owner
handles and four actual WAL source roots, 786432 native cells, 18 natural
scheduled +8 fixture future rows (22 scheduled/4 random). Preliminary3
native JVMs passed22.27/26.25/21.71s. Final three actual JVMs:

- 23.14s child137: reusable warm checkpoint exact native PENDING, all4 pins and
  durable holds, ACK0; irreversible claim close, ordinary individual schedule,
  forced Level/provider/native unload, relocation, provider replacement and
  direct group release all refused. Inject actual loaded tick addition into
  disposable live checkpoint: unchanged ordinary storage version, pinned
  checkpoint proof refuses, no public exposure.
- 21.91s child137: actual independent cold PENDING activation and dry native
  settle from the new raw checkpoint, 8 real falling gravel land,
  direct24/synchronous48/late48, all26 original tick rows and exact eight raw
  keys (including absent), full786432 cells, exact effects
  35de6952a0cf805c04688f3d946f0307db270603d35388508f21d5488815b45f,
  four durable WAL ACKs before each actual ordinary load callback.
- 19.88s child137: separate cold settled reload, exact native cells/ACKs,
  callbacks once. Original fixture tree byte-identical.
WAL seed1252 B SHA87874697164c2e59a52d3e26a1443794a2addd8d8a4f8bd4258c9f3586585df7,
settled/cold1764 B SHAefe043bb05d15889e40ceff34e8d834191f7460526b8927437f20b03df52c1f4.
Absolute native tick clocks may differ across independent warm runs; within
each actual held checkpoint, original raw and normalized queue evidence
matches cold. No mutation to stored ticks or effects after loaded-add control.
Platform-neutral runtime contract PASS incl prior Level lifecycle, executor,
journal lifecycle, policy; PreparedGroupOwnershipTest 50 checks now rejects
a not-storage-COMPLETE prepared owner and wrong native binding before marking
irreversible. Existing v2 cold native regression separate in v2-regression.

Private Stage100 native archive PNXRTP-Stage100-PRIVATE-WARM-CHECKPOINT.zip,
111769 B SHA 6bafc500db4d052f01445a9a4604127dcc72f08db178b34a002aabe78549f140,
41 SHA paths and CRC verified. Library libfile_fde3_f-988388ef66bc81918e41422e23dc5cc2_ec12372c978881918cff54d7d509809c.
Derived indexes omitted, authoritative seed/settled/cold native fixtures,
independent receipts retained. Restore only fresh test copies.
Repro run-native-wal-bound-group-settlement.py CORE ADAPTER EXACT_STUDY11_PACK
JDK FRESH_DISPOSABLE_DIR --warm-checkpoint.

**Remaining:** the existing production storage-COMPLETE callback is still
individual. Next actual restricted warm native effects accounting, exact warm
settlement/ACK/release and group claim terminal ownership; only then a bounded
storage-COMPLETE readiness coordinator at the actual production hook.
The warm pin deliberately cannot release a held owner yet. Any uncertain
durable operation fail-closes until separately verified handoff, graceful
shutdown and normal completion unresolved. General actors/fluids/client
and target-server performance remain open. No user world or Nexuz changes.
