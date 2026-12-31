# Stage444 actual cold reconnect root cause (2026-12-31)

Run [52957368137](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/52957368137), job 163961538718, artifact 18328056249. Artifact ZIP SHA256 `a7ff94badadcc62bf2b55d7c8c4322aff9668dd1639af3abad1e8aedacc8f08d` independently verified. Native local fixture only; no Nexuz or actual Android client.

Fresh dual native motion was functional, joint spawn72.179s, but strict red. During cold the composite opened epoch5, sealed100575 records in 49.921ms. Both clients authenticated and retained their exact distinct identities. Client A received26 chunks, B28; both remained below spawn threshold56. The test correctly rejected cold reconnect/combined acceptance (even though server exit0 and original summary error matcher did not detect this error).

Exact first failure from original cold server log:

- Native Terra feature `DENSE_SEAGRASS`, anchor (-16,-5), 11:40:19 UTC. Native placement commit threw: `Process-wide journal heap admission denied (requested=1111490560, available=1084338047)`.
- Actual stack: `JournalHeapBudget.reserveWithSamples → JournalMaintenanceGate.tryAcquireInternal → PlacementJournal.rolloverCompositeInPlaceForFixture → ensureEventCapacity`.
- Native `Durable target persistence failed` and `applied acknowledgement withheld` followed. Shutdown later reported owned lifecycle resource failed to drain, with same maintenance heap denial. No false COMPLETE/ACK or raw hash mismatch observed.
- Prior actual retained full-memory weight18,793,704 bytes, while admitted cap64MiB +8MiB scratch (72MiB retained envelope). At failure the maintenance reservation lacked27,152,513 bytes. This makes excess *unused retained* budget a plausible and directly addressable contributor, not a proven sole source of all delays.

Stage453 candidate: exact typed heap admission denial, trim independent envelope only to actual retained weight plus1MiB growth spare and8MiB scratch, future cap reduced accordingly; exact original disk spill if still pressured. Optional early rotation may defer briefly (250ms), but hard 80MiB/native event limits and all original quota predicates remain. Failure during spill poisons the old journal until reopen, no completion bypass. Stronger actual diagnostic filters include native Terra population, target persistence, and lifecycle errors. Stage454 separately exercises actual maintenance under competing independently admitted heap reservation, then verifies exact native cold state.

This candidate is not yet accepted. Earlier full metadata crash/cold synthetic tests proved correctness of their specific group interstice and final raw COW roots, but the actual terrain cold failure remains open pending corrected native tests.
