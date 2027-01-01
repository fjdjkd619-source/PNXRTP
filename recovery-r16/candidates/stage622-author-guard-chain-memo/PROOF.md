# Stage622: bounded exact native guard-chain memo (test-only)

## Evidence and scope

Stage618 seed20261228 job 164414847652 native full startup: native initialization
event 9.58–9.95s; owner snapshots repeatedly in the native TerraScriptAddon
parallel load and AuthorGuardCompactor.parseGroup Matcher.lookingAt regex
(including 14–19 top-stack observations in the sampled processes). This is
wall-sampling attribution, not an exclusive CPU percentage. The prior
seed999 Stage618 stationary reconnect failed and is not accepted. The
optimization targets startup only, never the active chunk correctness or
structure content.

Frozen ready ref e52f4b9e89b86e69b62479a8feeeaef1f7767076 contains exactly 151
author scripts and the Terra-structure-terrascript-loader addon:
Git blob dd6b27c6f389d76f7ff9f896fa0bf9eeefcd5df3, 686967 bytes,
SHA-256 42db739d500a4282805300e307f70e9efd6d6efcfe34bf39b967af27dd34686e.
The archived AuthorGuardCompactor source at
PNX-Terra-stages1-36-unified-candidate/validation/evidence/routed-art-runtime/stage261-floating-airborne/AuthorGuardCompactor.java
(blob 434674ae263bc980667f3a0a181b419196370b66) describes exactly the
private native parseGroup as a grammar- and context-independent String
parser: repeated comparison literals in a bounded chain, no pack parameter,
no seed, coordinates, world, settings, or mutable lookup. Classfile
inspection of the actual frozen addon independently found the private static
parseGroup(String):Set method using Pattern.matcher, Matcher.region,
lookingAt, LinkedHashSet, Set.of and Set.copyOf. Actual native class
SHA-256 16645d1add47e8f3b470b7b3a24a9aac5d0dd2fa20ea55623b275130e3aad88b;
native classfile major 65. The candidate does not recompile that source,
rewrite its regex grammar or claim a source-only equivalence.

## Exact candidate

ASM pins both entire native addon and actual class SHA. Only the single
actual compact → parseGroup INVOKESTATIC call is retargeted to a new helper;
the original private parseGroup bytecode/access remains intact. A new
package-private straight-line bridge forwards to that original method.
Independent classfile parser verifies all unchanged raw method bytes,
compact instructions differ exactly at that single INVOKESTATIC target,
same stack/locals/metadata, and the bridge exactly loads String, invokes
original parseGroup, and returns it. The original Stage622 builds (jobs
164433050314 and 164433050558) failed closed at the raw compact-Code equality
assertion; the ASM donor was not deployed or executed (both donor SHA-256
 a056c9899b693d972036efe90ddfa32d9284f1d3462023890a9f3436027a9a25).
It is not known which part of the composite assertion failed. This correction
retains that exact raw-Code assertion and additionally proves entire original
method raw bytes unchanged except the unique same-width invokestatic operand.
ASM supplies only appended constant-pool bytes (original pool independently
byte-identical) and the validated new bridge. The final compact and every
other original method are copied from the exact frozen original class;
class header, fields, interfaces and trailing class attributes are copied and
independently compared. The original ASM donor compact body is never used.
The correction remains untested until its new CI run; no speed claim. The entire addon archive comparison
requires every other original entry byte-for-byte unchanged and only the
two helper classes added.

Both arms run the exact same candidate jar; disabled default/test control
calls the original native parser for every request. Candidate uses an
AtomicReferenceArray with fixed 128 direct-mapped slots; each admitted key
is the complete String (length <= 16384 chars, already the original line
bound), entire exact String equality, not hash identity. Each value is the
original immutable native Set.copyOf result, with size 2–64. Miss, malformed,
single-member, oversized and collision inputs remain original native calls;
negative results are never cached. No file, script, pack instance, world,
context or actor data retained; the pure grammar is pinned in the same class,
so same exact input always yields same membership even across different
scripts/packs in the isolated process. Atomic immutable entry publication
allows benign slot races; no synchronization of native parsing. Process
restart clears memory. Maximum retained key text 128*16384 UTF-16 code units
plus immutable bounded group members/entries (actual native grammar ASCII).
Native comparison on hit 1 and every 8192th hit in tracing fixture;
any mismatch fails closed. Sparse cumulative markers use atomic counters
and single PrintStream writes; report independent lower bounds, not exact
totals extrapolated from observations.

## Verification

CI builds against the exact frozen native addon, verifies original vs
patched-off vs patched-on all 151 actual source files, using native
AuthorGuardCompactor.compact and identical input SHA, output SHA, ordered
canonical membership group digest, count of compacted rows and exact
preflight cutoff for each file. No pack edits or dropped scripts. Native
direct contracts check malformed, maximum and oversized group input,
full-key collisions, immutable membership, and 9000 concurrent actual
requests against the exact original parser. The previous Stage618 startup
phase instrumentation is reused equally (timing enabled for both, owner
stack sampling disabled for both); only memo flag differs. Native logs
require actual positive memo calls in each startup, on actual bypass and
native shadow witness, off zero hits/bypass/shadows. Report real fresh,
frontier cold and stationary cold pack/initialization phase timings;
no claim until actual runs finish.

Preserve the Stage610 direct dual login, both seed 999/20261228 actual
3CPU/6GiB/no-swap/3328MiB Java25 pair, native strict motion/near/TPS,
raw fixed-coordinate and ACK equality, real saved-region/warm/cold, identity,
inventory, and unchanged prior ACK/raw proofs. Full identity hashing is
never bypassed; candidate addon bytes (identical for both arms) are included
in the real native fingerprint. No existing user or Nexuz world is used and
no release selection follows from startup alone. If this candidate fails
any exact gate, it is not admitted.

Local read-only audit: the actual GitHub base64 addon was decoded and ZIP
class extracted; native class SHA and descriptors/constant-pool evidence
verified with Python. All new Python files compile and workflow YAML parses.
Full Java compile, addon bytecode verification, 151-script exact contracts
and actual paired CI remain pending; no locally measured speed claim.
