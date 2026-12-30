# Stage75–76: native private group receipt and cold quarantine (isolated)
Predecessor exact verified clean CI 52486508424, artifact18129468634:
Core fb31257c6754ce837e4f287517490376318cb6bf50102f403b35ce3eca568c6c,
adapter 4fd2e6a87526ef53fdfaebb9cef759bd72f7f599a944cc65c52beba39dedb51f.
Study11 unchanged. No Nexuz, no user world, no player. Test-only private reentry and group caller.

Stage75: new independent InitialPhysicsGroupReceipt binds exact four owner input
projections and roots; PENDING/RUNNING/SETTLED state distinguishes not started
from uncertain effects; 25 pure checks. Actual seven JVMs in marked disposable
worlds, 4 gravity roots, 8 native falling actors/gravel blocks, 24 direct
subjects, 786432 canonical layer/block cells verified across every owner.
Actual child137 after PENDING, after RUNNING before dispatch and amid actual
moving actors. The mid-effect ordinary provider save kept all four raw
terrain and actor digests unchanged; cold RUNNING explicitly refused blind
replay and raw baseline remained exact. Actual continuous native effects
settled, atomic sync persisted, cold readback retained hash
152c606d5d5f7d66ef5484d64f60c61656f23cb68ed777e83873de34f4a10eca.
Important RED: the old Core ordinary cold load exposed all 4 owners even
when PENDING or RUNNING; group receipt alone is not a publication fence.
See stage75-native.txt and run-native-initial-physics-group.py.

Stage76: Core opaque persisted group marker; blocks ordinary cold init,
COMPLETE futures and normal lookup until explicit recovery; exact group
membership validated before native atomic writes. Exact settled effect + hold
removal in one synchronous native LevelDB batch; the transient fence remains
closed until the owning caller confirms. Single/subset/foreign commits fail.
Stage76 replayed the full clean baseline source overlays (pinned Core
94366754..., Terra 016961c19..., adapter 74318b4a1...) then applied patch76;
compiled 29 class entries against the exact clean native Core preserving all
other JAR entries and seasonal methods. Test-only JAR
8f9023c2709524645d71c62a3cda0f4d467afde7e9daab78824f3b9c77a5530f.
A direct canonical checkout class overlay was rejected for missing staged
seasonal Chunk methods and is NOT evidence. The revised probe used the
fully replayed staged source. Actual four fresh native JVMs:
- PENDING checkpoint child137, 9.05s.
- Cold PENDING 4/4 COMPLETE request failures, 4/4 normal lookups hidden,
  physical hold owners uninitialized, raw markers and stone preserved (6.93s).
- Fresh atomic SETTLED+release child137 before runtime confirmation (9.58s).
- Cold SETTLED 4/4 ordinary COMPLETE, gold markers persisted, 0 holds (10.00s).
The actual group-gravity transition plus Stage76 quarantine has NOT yet been
integrated into one protocol; authorized cold PENDING initialization, RUNNING
effect recovery, malformed/mixed legacy behavior, bounded cascades/fluids and
actor deletion beyond this narrow fixture remain open. No production group
caller, admission policy, host/client or artistic acceptance claim.

Reproduce Stage75 against exact clean pre-hold Core:
`python validation/run-native-initial-physics-group.py CORE JDK FRESH_OUTPUT`.
Reproduce Stage76 after full source replay and patch76, not root checkout:
`python validation/build-persistent-generation-hold-core.py CORE STAGED_PNX JDK LOMBOK NEW_JAR`
then `python validation/run-native-persistent-generation-hold.py NEW_JAR JDK FRESH_OUTPUT`.

**Clean CI repeat:** source 9d049c05…, run52492614501 SUCCESS, artifact
18133576750, zip SHA256 bbed3c90a76481a670718c9e2674a0fc770c6f03f815e7bdfc51b38d2798a6a6,
114117461 bytes, 1630/1630 SHA paths and ZIP CRC verified.
Core 3d0f64b689c315845e44fb9ca307f2e8dc527a476acf56a1f9964466c8ab39a4,
adapter 966ee83b70513143b66735488d75c75297e304ec2126455e52f603a88b4b9c7a.
Same four native JVM fixture repeated successfully on the clean independent
artifact: PENDING child137 12.81s, cold held 8.80s, release child137 11.59s,
cold released 12.02s. See stage76-clean-ci-native.txt.
