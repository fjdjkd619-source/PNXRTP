# Stage119e — actual ordinary native water flows after publication, saves, restarts

Marked exclusive Normal fixture, no real player, no production Terra routing
or Nexuz. Same core edac341798ff5acfa8ecf4fbe5e0c47faf5ef11ed2b61dfa688a90ed0ed306ba,
adapter f9bf132c94e626e9d78be9b5f872ec8882c04b1094d7d9564eb364a0080cef75.
No manual scheduled tick or manual water placement. After the exact V2 final
schedule (30) and ACK12 public proof, add a real native TickingArea for the four
public effect owners; ordinary Level.tickChunks drives the actual scheduled
water updates. The four authored WAL root cells initially air become water;
remove ticking area, allow ordinary queue work and save through Level.save(true),
verify native raw/live full state, then graceful shutdown. Cold test requests
actual public COMPLETE, verifies same changed raw/live states/remaining queues
and original exact ACKs; no fixture reauthor. Ordinary postphysics changes are
correct and must not be forced back to prephysics WAL projection.

- Warm public then actual ordinary flow: actual graceful0 33.54s and cold137
  18.44s; 4/4 root destinations flowed, ordinaryWorldTicks=4 in diagnostic,
  postflow raw/live12, native2,359,296 exact. Independent stopped raw same-run
  prephysics snapshot vs ordinary saved: 15 air→water cells only, four changed
  sections, 37 scheduled rows. All588 known nonmeta keys identical on ordinary
  cold restart (206 present); full raw 4/4+8/8 both, ACK12 CRC40 exact WAL
  SHA5a71b5f967476b57aae1348ec376b560a799da8d9fb2ddebb7bdacc7584cbee7.
- Actual flow from a previously stopped public world: seed controlled137
  25.63s public12 with scheduled30, fresh cold genuine ordinary ticking area
  graceful0 19.03s, 4/4 roots flowed (2 ordinary world ticks from area addition),
  separate third cold137 18.15s exact postphysics retained. Independent raw
  same-run initial vs postflow:51 changed cells (18 air→flowing_water, 15 air→water,
  18 water→bubble_column from normal native scheduled simulation);6 changed
  sections,41 scheduled rows; same four root canonical states as warm-start,
  all588 physical keys exact after another cold, unchanged exact WAL40 ACK12.
  Different ordinary simulation deltas/timing are not proof of deterministic
  world evolution, and no global production determinism claim.
- First cold-start red: raw queue proof incorrectly required warm live absolute
  clock for unchanged cold hydrated exterior17,18. Native scheduled loader
  rebases live clock/due times but does not mark untouched queue dirty; ordinary
  save retains old raw absolute proof. Corrected independent expected save
  witness uses fresh live proof for dirty queue and prior raw proof for untouched
  queue, always requires exact current live relative multiset before save and
  after raw sync/readback; random exact. Actual repeat retained1 old raw clock
  with exact relative delays, not silent delay relaxation. Clock-only advancement
  of non-dirty queues outside this tested scenario remains to audit separately.
- Stage119c clean CI52606194836 SUCCESS, including actual held native liquid
  seal+independent raw proof step; artifact18181995637 ZIP114348095B SHA
  f22a26bb8466259a227644d52b5970bb08a97b49e36e29a52bc05c4fdd073847,
  downloaded CRC/all1630 SHA exact, clean Core1c3d81bf… adaptera015dd66… .
  New full clean CI adds actual cold-start ordinary flow and independent raw
  postphysics/WAL proof, YAML parses; current clean CI not yet verified.

Next layer1 stable waterlogged host (e.g. actual native oak slab with source
water layer1; distinct marked capability, no general writes), then normalization
of invalid layer1, water/lava mixing under exact owner proof, and above all
actual loaded Terra reach256/dynamic production scheduling rather than assuming
the marked Normal fixture represents production. Ordinary current production
`ChunkFinalizationCoordinator.persist` writes terrain before calling
`PnxChunkHandle.applyPhysicsIntents` (normal queue), then ACK; unsafe gap for
initial-effect crash has not yet been replaced in production. No live server,
real client, user worlds, or approved artistic acceptance.

Private proof archive1474164B SHA256
20dd3c8576932f0dcd81cfbb25a764f3bb1945e6bccd654a05c1eb415374bcf9, 457 SHA paths CRC
OK Library libfile_fde3_f-9452ffaff9788191bb300a8dea71955d_ec12372c978881918cff54d7d509809c.
