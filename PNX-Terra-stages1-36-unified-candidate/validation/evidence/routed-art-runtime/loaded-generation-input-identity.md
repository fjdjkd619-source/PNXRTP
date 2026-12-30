# Actual platform-loaded generation input attestation (opt-in)

Clean CI 52434102607 on 40ad418ef9f7a4b2651baf024b2539cacdd7b064 SUCCESS.
Artifact 18109321116 ZIP SHA256
4e3d4b9687cd245acabdc73b875d894fbfb8678a04c3878be8d5e9ab3ac0308b;
all 1630 member checksums verified. Core5c6feb78e6e9b372b5e4dbfa95a9fde157f180c3e45712c8ce900a799363fbdc
adapter bd70ee0b44d63237ef027e1909e76b1d51bd2e7daa34c63f7f370d572fa41efa,
exact current Study11 content74ba49f7… . Actual canonical scoped grouped
recovery passed the complete clean workflow, including new contract.

Next P0 source change adds explicit diagnostic
-Dpnx.terra.captureGenerationIdentity=true. Ordinary startup, reach,
stable-base selection and journal open policy are unchanged. The actual
PNXPlatform bootstrap captures input files before/after effective config,
addon and pack loading, binds only the exact loaded FolderLoader pack
object, requires sole OVERWORLD folder, and exact Core+adapter JAR code
sources. SHA of full source files, all folder files and directory/inode/ctime
stamp detects same-byte replacements. Raw file hashing now has the same
no-symlink/canonical checks and bounded reads. Evidence is valid only after
explicit boundary revalidation; never queried per chunk. Reload invalidates
the old pack object and cannot re-attest replaced addons or JARs without
actual engine reload. A changed world config/seed/preset and fresh-world
lifecycle proof are still separate required controls; this is not a full
generation-policy receipt or a guarantee of byte provenance before the JVM
class initially loaded.

Local actual native PNXPlatform.getInstance() and actual reload used a
class-only source diagnostic adapter JAR (10 class entries) on real clean
Core. Final diagnostic adapter d323cbe75d41eb923c09f515155be314838879018e54fce03614ba4292e61cbb.
Exact loaded pack74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8,
addons7b715a1f03928d0e8d28df71329d45a7bf74a4061b34b50e977d4fd752d6ce9a,
test config c0e458789be1b2ce7a960e82b7936b18cd19bda503068a18831df118cd8044d0,
engine semantics93f1618d0e67f6461939e6b836518379c9a59477695d9505c3593f241c100ae6.
Actual pack and config same-byte replacement invalidated prior attestation;
real reload creates new pack object and re-attests only if loaded addons
and engine unchanged. Addon same-byte replacement stayed rejected after
ordinary reload. Old prototype e5a33e0b… incorrectly re-attested an engine
same-byte replacement after reload (real negative assertion), final code
keeps initial engine observation and explicit test refused before and after
reload. Engine replacement was only on isolated copied executable, not CI
artifact or user world. Single-file fingerprint contract (stable, identical
replacement, different bytes, symlink) and full 1591-file exact manifest
passed. New clean CI step performs both real load/reload control processes
on disposable copies. Clean result for this new source still pending.

No bound production policy, no user world, no live Nexuz, no authenticated
Bedrock client. Next use this exact loaded evidence in explicit new-world
lifecycle proof + atomic WAL/policy publication; enforce world config and
generator semantics, do not migrate old worlds via a Boolean flag.

Clean CI 52436000168 on b937b67c… compiled Terra/Core/adapter successfully,
then the strict staged-source provenance audit correctly rejected missing
candidate-owned LoadedGenerationInputs.java (90 matches, 1 unexpected).
Fixed the explicit identity helper staging loop in apply-stages1-48.sh to
install/cmp that exact file alongside the existing two. Independent local
install/cmp of all three passes; no relaxation of the provenance audit.
New full clean CI required.
