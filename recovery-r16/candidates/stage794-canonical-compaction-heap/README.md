# Stage794: bounded canonical compaction reservation (candidate; not accepted)

## Exact observed failure, not a generic timeout

Actual hosted saved-area run53301204717 / job165067228181, artifact18473607060
SHA256 28769c1a30a08f4e00b2464571ff82961b16f487c25c484f55e5bfcd5953a3e7.
The exact independent archive `recovery-r16/evidence/saved-area-r512-actual-negative-53301204717/`
records 450021 CRC32C v4 WAL frames /186107690 B; 444669 placements, 1973 complete,
1974 start, 1405 ACK and 1405 independent projected targets of 3209. Every logical
identity in its event family is unique. Largest actual WAL payload243902 B
(includes v4 version; spool stores exactly the remaining243901 B).
Actual native log: `Process-wide journal heap admission denied
(requested=1111490560, available=1047776137)`, from
JournalMaintenanceGate.tryAcquire -> PlacementJournal.compact ->
ensureEventCapacity, suppressed first denial. cgroup peak2650767360 B, no OOM.
427 later observations froze and 5056 actual population errors occurred; no
player phase. The old native strict result remains red. The recorded unique
history supports, but does not directly observe, the canonical branch predicate.

The exact Stage703 archived adapter SHA6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0,
from artifact18424709368, is the actual Stage712 fixture donor (Stage712 modifies
sparse mirror only; these journal classes retain the same exact bytes).
Actual PlacementJournal class7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731,
JournalEventSpool ce3ae895d3a3474a2ec5d089b1991127b78bf92fcc818395ba2d117ab565e910,
JournalMaintenanceGate 0afcd7d1e2ee24dc663eb4c0b16f6021cc091e27a8c5cb85762eebce7b758ced,
Lease354e5059d862e1543f44509869e988a6422fb212f73715ebfe9e90b16612ab37,
HeapBudget d6f1f56c17a42551f2c23c565c342d11325301232f2f04ecf566e1a0374af925,
Checkpoint4307df7930905721e75e1cc5afd77b379600f1274cefed433e56953acab00345.
Independent direct download and in-memory class parser confirmed original Code
attributes (including handlers/debug):
compact(Z)V ba30d784e1f83fcba84dd9fe5724bfc2da64a2760b0bd9c2d7cfd113c9105cb1;
ensureEventCapacity()V bba9189adeeb55e00f869a244b10617dd0dab607b54f02c18da2536903517a80;
appendEncoded([BII)V a16e9e3c43cbcc2cdbf1833730a3524a774ab4c93e6417179c7bdeeb74581afd;
forEachLocated 6599433633901a185012005f57bec1c648e5c26290adce13da54cab81b2dea41;
Gate.tryAcquireInternal(Path) 7218f13ba39c4e1fc847c6575bffbe9bc2e0aee0ba06a1f53c3bd3c0232d6ef5;
Lease.<init> 74b7ca5ebcc4358b628bcc3749778271adc79d2cf4c3aa3568b7359dae07076e.
Actual private tryAcquire offset37 loads1111490560, offset40 unconditionally reserves heap even for null path. The historical no-path tryAcquire comment is wrong; that exact original method is NOT lock-only.
Actual compact offsets16/26 acquire generic gate before lock; offset64–82 selects
boundPolicy!=null && useRebuildableWalLive && !historyNeedsIdentityDedup;
offset96 is original canonical compressed writer, offset185 external-sort path,
offset235 compressed writer for sorted output, offset516 original automatic latch.
Original ensureEventCapacity at40 loads450000. Gate uses exact legacy1060MiB
heap envelope and1536MiB disk envelope before knowing the compaction branch.
Canonical path writes an already-ordered CRC/decoded spool via the existing v2
streaming checkpoint; no external-sort collection or identity run is needed.

## Proposed exact minimal change

Optional process property `-Dpnxterra.stage794.canonicalHeap=true` (default OFF).
Only compact(boolean), spool append/read and one synthetic max accessor/field,
plus one dedicated new gate entry cloned from the exact original private method, are touched; all existing non-target methods/full class attributes and JAR entries
remain exact. No new dependency or change to the original threshold, WAL,
checkpoint, CRC, event reader/writer, marker, force, truncate, ACK, index,
recovery, disk quota or global heap budget.

* Original gate acquisition calls select existing lock-only acquireForRecovery
  (blocking manual) or the new dedicated stage794TryAcquireLockOnly
  (nonblocking if journal lock already held), then original per-journal lock/predicate.
  The dedicated gate entry clones exact pinned tryAcquireInternal(Path) bytecode,
  explicitly sets argument0 null at entry (no caller-controlled path), replaces
  its unconditional heap reserve invocation with POP2/ACONST_NULL and preserves
  all original semaphore try, owner assignment, null lease constructor, catch
  cleanup and release. Original methods and attributes including misleading
  tryAcquire() are unchanged. The clone is gated by full structural inverse in proposed CI.
  Tests hold pressure below1060MiB: original no-path tryAcquire denies and releases,
  dedicated clone succeeds without changing exact process heap/disk counters,
  refuses nested busy and releases normally. No reflection in runtime selection.
  At that exact branch, call existing
  Lease.reserveForRecovery(path, weight), which admits the same1536MiB disk
  maintenance envelope and uses unchanged JournalHeapBudget (actual heap/cgroup,
  other active leases, non-journal floor, existing reclaim attempt). Fallback
  external-sort uses exactly1060MiB. Startup recovery and all other gate clients
  unmodified. No double-counting reserved memory. Default OFF calls original
  full gate acquisition, then no branch-specific extra reservation.
* Max encoded frame is recorded only after the actual appendEncoded full
  write/flush and eventCount update. The original constructor CREATE_NEW spool
  is rebuilt on every recovery; raw, recovered, grouped, and external-sort
  writers all share this one private append path. No new history list or scan.
  New read check before readNBytes refuses any frame larger than the tracked
  successful append maximum; original 64MiB length bound, exact byte read, CRC,
  all decode validation, trailing-byte, offset/count and sequence checks remain.
  Fields are spool-local and protected by original owning journal lock or
  exclusive recovery; no record identity or persistent bytes are changed.
* Admission failure *before any checkpoint/marker/rotation I/O* is wrapped
  only as a private IOException subtype (original message and cause), and the
  original automatic-compaction catch retains its prior non-latching behavior
  for that refusal. Busy gate null still outside catch. No broader permanent
  halt for transient no-space/heap. Genuine compaction/rotation IOException
  or invalid tracked invariant still sets the original automatic latch.
  All existing finally releases retained; no failure is swallowed or retried.
* Exact helper refuses invalid max/count agreement, bounds max<=64MiB and
  computes min(old1060MiB, 64MiB+64*actualMaxFrameBytes) only on ordinary
  HotSpot alignment8..16; unknown/wider geometry retains old cap. For the
  actual243901 B max frame the candidate estimate is82718528 B (~78.89MiB).
  This is a conservative source-derived **candidate estimate**, not a universal
  allocation proof or permission to exceed actual budget. Large frames revert
  to original legacy cap, not an unlimited admission.

## Memory lifetime reasoning and what is not proved yet

The eligible original path does not external-sort or allocate a full checkpoint
list. The old spool output is flushed and the existing 8 KiB buffered input
reads one length-bounded frame at a time; readNBytes may briefly retain chunks and
the aggregate payload (allow 2x frame). CRC32C uses that byte array. ByteArrayInput
and DataInput wrappers then decode one event before synchronous validation and
write, and neither source nor writer retains that event after the callback.
Original compression has fixed64KiB deflater buffer +64KiB buffered payload,
fixed-size DigestInputStream transfer buffer, SHA256, fixed64KiB publish-copy
buffer and tiny header/trailer/marker. Native deflater memory remains part of
unchanged cgroup accounting, not added to the JVM heap cap.

Placement decode length limits are checked (max2M block writes,2M physics,
65536 block entities/65536 entity spawns; max state64KiB, payload/string1MiB).
Malformed CRC-valid short records can allocate ArrayList backing arrays before EOF.
With worst8-byte reference, the four maximum count arrays total
(2M+2M+65536+65536)*8=33048576 B, plus headers; fixed64MiB includes this,
per-string/decoder staging, fixed writer/digest buffers and margin.
For a valid record, each encoded intent needs at least its primitive coordinate/type
and length prefix (block write>=18B, physics>=13B, block entity>=22B,
entity>=57B). Under checked object alignment<=16, reference8, the record objects,
their list backing and copy arrays, immutable cloned payload arrays, UTF8 decoder
buffers/UTF16 chars, UUIDs, temporary per-record BE/UUID uniqueness HashSets
plus resize tables and validation/write clones consume a conservative multiple
of encoded length; 64x gives substantial margin, with old cap for large records.
No new cross-event retention, map/cache, or old-spool duplication. Existing
disk reconcile uses non-retaining file-tree traversal and per-store aggregate
map; no whole-file byte array or unbounded record list is introduced. Existing
process-wide reservations account for other concurrently admitted holders.
This is source-based envelope reasoning and a benchmarkable hypothesis,
not an exact JVM-object allocation bound for every JDK input/library/version.
Need actual target-JDK live heap/cgroup/GC and largest legal frames/fanout;
no universal availability/throughput claim. Strict decode/format and actual
admission checks are still authoritative, and real pathological memory pressure
can refuse safely without changing WAL authority. Compaction itself may take
time and does not guarantee smoother foreground play.

## Proposed tests and gates (not yet run as Java25)

The build workflow independently downloads exact actual Stage703 kit/core and
adapter, transforms actual pinned classes with frozen core ASM, checks the exact
instruction/label/frame/handler/debug inverse and other method/class inventory,
reconstructs deterministic JAR twice, verifies unchanged bytes/modes of every
other entry, link verifies. Separate actual Java25 OFF/ON contracts exercise
real bound journal, canonical snapshot with 240KB payload and mixed intents,
actual pressure leaving256MiB (old1060 denied, new smaller candidate admissible),
direct original automatic method under its normal lock (no synthetic event
counter/watermark), exact compressed checkpoint-byte parity, WAL rotation,
same-copy cold state/ACK/digest/sequence, recovered spool max. Explicit
24MiB pressure must refuse without mutating authority/setting permanent latch.
Real bound duplicate ACK and unbound legacy must still request the original cap.
Busy gate must not latch, actual scratch CRC corruption after successful
admission must latch without publishing checkpoint/marker. Corrupt length before
allocation, CRC-valid malformed count and non-ASCII 65536 physics-list roundtrip
test original semantic reader and conservative envelope. Source Java21 parser
checked all three Java texts (syntax only); local environment lacks Java25 compiler,
so actual compile/link/inverse/runtime contracts remain proposed CI, not a result.

After Java25 build contracts and independent review, next separate record-only
replay of exact archived r512 WAL + actual receipt on an isolated copy: independently
verify all450021 CRC32C frames, event identities/sequence and all1405 ACK,
recover exact spool/derived indexes via original bound policy, observe actual
canonical marker with tracked maximum and actual admission, complete checkpoint
rotation and exact logical cold replay with same receipt/ACK and logical records,
record peak heap/cgroup/GC. The archived actual LevelDB is missing, so this is
**not** a same-world native cold or block/terrain-receipt proof. Only after that
test, separate finite native repeat on identical Stage703/712 fixture with exact
new class overlay, original3209 targets radius512 and145min cutoff (red retained),
all prior common raw/ACK, physical CRC, and original actual two-client saved-area
motion gate unchanged. No Nexuz/phone/production claim. Do not select or deliver
the benchmark candidate before these gates.
