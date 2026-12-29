# Stage116: actual native held SETTLED envelope ACK and cold torn-prefix recovery

A new exact bounded envelope ACK primitive retains the legacy 8-owner group
limit, with a separate cap40 for full V2 envelope. Under one WAL lock, check
the complete independently derived source-anchor set (bounded65536), exact
observed sequence, every target projection and any prior ACK's actual digest.
Rebind exact native receipt with NONE/ANY/ALL ACK modes: absence differs from
a stale/conflicting digest. Only independently proved held SETTLED native
terrain permits acknowledgement. Cold recovery pins the exact envelope but
never activates effects; same scope and cold recovery verify immutable
inputs and all exact ACKs before releasing only transient pins. **No native
hold release, ordinary lifecycle, publication or production policy yet.**

- Core same Stage115 6aa0c970…; actual positive adapter
  35274b2652481dea5bf109e2cf83a13848ae77d8b3eb5c18a8399896124e20e6,
  19 overlay members. Actual warm/cold/reopen controlled137
  18.86/17.62/13.35s. Same-scope 12/12 ACK then exact idempotent retry
  (no new WAL frames), cold 12→12 exact ACK no replay, all holds closed.
  Separate native raw proof both cold/reopen all2,359,296 final states,
  392 exterior and96 owner nonterrain keys unchanged, expected16 block
  and8 section changes,4 exact heightmap columns; all holds retained.
- Real prefix: adapter
  b47a2950a933122944785ad73af593fa0dd4360b62f7b5f8598dd07e1c294419;
  warm/cold/reopen137 15.85/16.85/13.88s.
  On isolated cold SETTLED copy, intentionally cut original 3748B WAL after
  5 complete ACKs +5 bytes of next header (2857B). Native journal recovered
  5 ACKs, removed 5 torn bytes, then restored remaining7 within exact
  cold held lease. Result byte-identical to full WAL. No native effects ran
  on cold. Independent raw verifier all expected physical cells and exact
  untouched exterior/heightmaps/holds before and after repair.
- Standalone WAL proof parses all CRC32C frames, original byte-exact prefix,
  rederives each of 12 ACK digests from original placement records targeting
  those chunks and verifies completed sources. Both full and repaired runs:
  source28 frames +12 ACK =40 total, SHA256
  5a71b5f967476b57aae1348ec376b560a799da8d9fb2ddebb7bdacc7584cbee7.
- Actual changed WAL source *after durable SETTLED before ACK*:
  warm13716.11/cold13716.10s, adapter4c6f7873b068986f9ced42f2a00c3e357842b56336870354efc553278a5448fe.
  ACK0 held/pins12, native raw/live final unchanged and independent raw
  physical verifier green; offline WAL proof source28 plus1 intentional
  placement event, zero ACK frames.
- Legacy V3 actual same Core warm ordinary0 24.02s / cold13715.09s,
  native12/12 and ACK12, source unchanged, adapterba0fb8b4….
- Neutral actual journal test exact12, missing source and observed sequence
  refusal, stale ACK, torn prefix5, legacy max8; V4 source proof now32
  checks including NONE/ANY/ALL. Full Java21-release runtime contract
  compile/tests PASS. Initial neutral fixture refused tmpfs reserve / 512MiB
  heap; used existing diagnostic 2560MiB and actual physical workspace,
  no budget exception or weakening.
- Stage115 published ff3afbc29… CI52595873580 clean compilation and
  disk/quota checks passed, native gravel step running at checkpoint.
- Luna art26 profiles, exact source and loot124/380/0 and all380 actual
  native item entries valid. Visual Vesper/Sunscar poor baseline rejected;
  exact revised17e73f5 independent geometry reproduced and images inspected:
  much improved massing, reliefs, rotunda, courtyards. Still pending final
  aesthetic/interior/natural/native acceptance. Latest Rookscar and
  Cloudbarley quality revision b600ec81… independently unverified.

Private archive 1127621B SHA256
7967f729ebc4ea10fff994b6b401a9d01079d6f1e52adde9bfd3a8eb010c2ebd,
565 exact checksum paths CRC OK. Library
libfile_fde3_f-8a79f664f49c819185828114671f66ec_ec12372c978881918cff54d7d509809c.
Contains stopped synthetic proof DB/WAL and exact torn copy, no user world.
NEXT P0: cold exact SETTLED + all12 ACK lease, atomic metadata-only native
hold removal, independent raw/live final and ACK readback while runtime
fence closed; direct ordinary initialization of all12 under group fence,
then public COMPLETE. No effect replay. Verify crash after release and
failure before release; then real loaded R16 reach256 production path.
