# Stage118 — same-live native V2 envelope through actual Core public callback

Marked exclusive Normal generator only. No production Terra routing, no real
client or Nexuz. Reuse exact retained initialized warm members and their warm
queue pins from actual storage COMPLETE callbacks, never demote or initialize
again. The entire four-effect/eight-exterior native group proceeds through
PENDING, RUNNING, actual normal/gravel effects, durable SETTLED, exact 12 WAL
ACKs, verified metadata-only release while shared runtime gate stays closed,
and completes the original Core publication callbacks only after all physical
proofs and current ACKs are checked. The public gate remains unavailable while
physical ownership is active. Legacy cold path retained. Early red run failed
closed at last pre-sync witness because warm verification incorrectly expected
ordinary physical access after the fence closed; corrected witness now expects
null during fencing without weakening native identities/tick hashes.

- Core SHA256 beb3cb0b9b378df649a1cd87adc7dc454a81269008b6aa4ecf1b0a9bf74c0259,
  adapter b8eb5ea666b5d45e67fdcef0c26965ae2988c7b94ecf44771610b4126af904bb.
  Pinned core patch replay byte-exact, javac adapter warnings-as-errors except
  existing removal warnings.
- Actual same-live public COMPLETE12, ACK12, hold/pin0 and native2,359,296
  exact cells, no restart before success. Controlled137 36.48s (whole JVM startup
  and proof, not production throughput), subsequent fresh ordinary cold137
  17.92s public COMPLETE12, no effect replay. Native effects digest db931346…;
  independent stopped DB full raw owner4 and exterior8 PASS before and after
  ordinary cold. All588 known nonmeta keys (205 present) byte identical and
  all other metadata identical, same SETTLED identity and no hold in either DB.
  Independent raw WAL verifier 28 source +12 exact ACK=40 frames all CRC,
  3748B SHA256 5a71b5f967476b57aae1348ec376b560a799da8d9fb2ddebb7bdacc7584cbee7.
  Warm source baseline prefix reconstructed from first28 frames of final WAL;
  not a separately stopped pre-effect database. Cold copy leaves seed unchanged.
- Actual Stage117 cold V2 regression same Core/adapter: controlled137
  19.10/18.86/17.42/17.10s, exact native held ACK12, public12 after fenced
  release, cold public12 with byte-identical ACK WAL, source copies unchanged.
- Stage116 remote 907e3872… clean CI 52597447761 SUCCESS; artifact 18178267272
  reported size114311771B and sha256 7987b718f8066f9f69b49706103830dd94d128cbb4168af94eadcc9add87161a.

## Next: native water normal callback and durable scheduled intents
Existing native BlockLiquid.onUpdate NORMAL checks flow configuration, performs
mixing (lava may mutate/emit effects), normalizes layer1 where necessary and calls
Level.scheduleUpdate with native tickRate. Direct dry-only scope explicitly
refuses water/layer1 and only permits air/stone/gravel native writes. Existing
frozen queues bind baseline storage/loaded versions, clock, and full multiset;
blindly allowing scheduleUpdate or accepting a changed frozen stamp breaks the
proof. Keep original dry path and separate new bounded water schedule mode.
Capture exact owned callback scheduling causality, coordinates/layer/block state,
order/check and native delay, retain existing queue entries and multiplicities;
no partial admission outside exact owners, no queue execution while held. Seal
independently predicted final schedule and final terrain separately from baseline
receipt and persist in same SETTLED transaction. Verify native raw pending tick
NBT and exact delay multiset after reopen; scheduled water must actually flow
after publication without replay of initial normal updates. Pure water first,
then mixing/layer1 and actor effects; production scheduler policy/reach256 and
actual loaded sources, global concurrency/WAL source mutation exclusion remain
separate open gates. NativeHeldNeighborTickProbe already proves held foreign
neighbor defers real scheduled water and later resumes, not this new scope.

Legacy V3 actual same artifact warm0 25.85s and cold137 17.87s: all12 native
raw/live equal, ACK12 no reentry, sources unchanged. Stage116 artifact independently
downloaded ZIP exact reported SHA/CRC/all1630 checksums; Core836b78b7…,
adaptere9ecfadf… . Private Stage118 proof archive1053401B
SHA256 3975714f7477b5b09c2071061fd42939aa262f99e27e51f327ba40f63c0cf08e,
534 SHA paths CRC OK, Library libfile_fde3_f-ad6d77c4c2fc819196adc4615971a276_ec12372c978881918cff54d7d509809c.
