# The Hollow Star — fourth abyss and real relic trial

Previous three-level subterranean cathedral retained and extended below its
vaults: a 25-block-high obsidian vessel, suspended faceted ruby/amethyst star
and chained structural ribs over a magma fracture, ring walkways, four carved
support bridges, hidden fourth descent, distinct trial/key vault and last
resonance treasury. Exact original block geometry, not an illustration.
123×97×121, 449699 explicit cells /162948 occupied, one 6-connected component.
24/24 supported goals, 2126 path cells, no clearance added; 14774 emitted
cuboids; bottom -57, locator minimum world bottom+58. No water authored.
Seven individually named relic items (five enchanted), 21 native stacks,
two guardian spawners Skeleton/Stray, actual Breeze TrialSpawner and key Vault.

Separate authored exact tree 9c1ebb8de97ab8dc91c3355fb8ecf84dd4981f0673f71e62db1007a2b9f6ebc0
1591 files, root source3aa9eb992779e1bccc1ef46cce8fa479e7bd1cf57034e2ac003f089e9e8d1b1c;
only echo root and locator lower bound modified. Active Study11 unchanged.
3 unit tests PASS; actual TerraScript compiled 8/8 geometry trials (two seeds,
four rotations), 24 materials; actual native NBT/WAL 8/8 geometry actors
88 typed actors/168 stacks/56 relic metadata, actual 16 dark guard checks and
16 emissive negative controls. Initial diagnostic zero-leaf proof emitted an
unnecessary zero-count sentinel, removed without content change. Initial 1.5GiB
actor recorder admission refused the legitimate 1060MiB WAL recovery envelope;
isolated 3GiB diagnostic heap succeeded without changing native budgets.
Real actor-only native PNX write/restart (seven chests, 21 stacks, 7 named /5
enchanted relics, 2 spawners, Breeze trial, key Vault), closed raw LevelDB
11/11, two deliberately changed copied NBT fixtures refused independent readback.
Exact actor WAL 3d038af33460d1516e5ebbe38ad024c9d2a5c67313c8eaa245a4a67720c6ef9c.
Source world and WAL unchanged. Core3cf8d3c8… adapter28e879b8… exact clean Stage97.

Two historical registered natural cave locations on unchanged generator terrain
replayed with exact site-pinned ingress guards and the **new** full geometry:
- seed20261227 (-6923,7,-8948) q0. Tree f01661d7b2a58447a558c09ac0e047030829d272e88be7d028eeced3d4b81284,
  100 exact terrain guards, 23 outside rock cells excavated, 35 explicit gate
  clearance cells, 449757 total writes, 11 actors, 25/25 routes, 61 base chunks.
- seed20261228 (-5471,20,17789) q0. Tree 6be2e3fcbae5a31517dc0dea3ae97638903240851d93444ff3ecdeba09bc86a4,
  160 terrain guards, 32 rock +35 gate, 449766 writes, 11 actors, 25/25 routes,
  59 chunks.
Wet and absent supporting floor mutation in EACH exact site refused with zero
writes. Native detached terrain generator, not live player or full scheduler.

Private archive PNXRTP-Hollow-Star-Abyss-PRIVATE-DEVELOPMENT.zip, 5,547,933 B,
SHA256 77fc853afd2e63c2fb5c6c07ec4d891508e46a87a093197aa71a0e258b9870b7,
1632 SHA paths and ZIP CRC validated. Library libfile_fde3_f-976a747ff1ac8191967ec606bdfd63aa_ec12372c978881918cff54d7d509809c.
Contains exact authored pack under plugins/PNX-Terra/packs/OVERWORLD,
both isolated diagnostic root overlays and proof, source voxel table,
all eight actor WALs and images. **Do not install exact-site variants in an
ordinary world**. Generic safe cave ingress/terrain-wide fluid/reservation
proof, integrated panel, actual guardian fighting/key use/client visuals and
all final art acceptance remain open. No change to active art counters.

Reproduce with exact Study11 pack from clean CI52546857075:
compose_flagship_hollow_star_abyss.py SOURCE FRESH_PACK FRESH_PROOF;
run_native.py PACK PROOF CORE ADAPTER JDK FRESH_NATIVE. For real native actor
WALs compile FlagshipRiftLootWitness.java against Core+adapter and the native
classes, run in native fixture with 3GiB diagnostic heap, explicit fixture
heap-only admission, arguments PROOF FRESH_ACTOR_OUT fantasy_echo_labyrinth 11.
run_hollow_abyss_native_actors.py CORE ADAPTER JDK PACK WAL FRESH_DIR.
Raw VerifyFlagshipLootStorage.java with VerifySmokePersistence.java and
VerifyBanditTileStorage.java, run on fresh copied stopped world/DB; actual
mutated copies must then independently refuse verify with unchanged WAL.
For sites use compose_echo_ingress_site.py PACK PROOF previous stepped-plan.tsv
previous stepped-guards.tsv FRESH_SITE FRESH_SITE_PROOF SEED --abyss; compile
EchoIngressSiteWitness.java, NaturalArchitectureRouteWitness.java,
NativeTidalTerrain.java on Core+adapter; run in marked native fixture with exact
site pack and native addons, PROOF --abyss. These proofs do not authorize a
general locator or production promotion.
