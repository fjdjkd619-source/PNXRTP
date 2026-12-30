# Stage73 strict terrain serialization failure propagation
Found the historical native Chunk.batchProcess catches and logs RuntimeException
inside its terrain callback. A synchronous generation checkpoint could otherwise
return normally with a partially staged batch despite the new strict actor path.
Actual marked six-chunk native fixture: real Chunk, real serializer, controlled
WriteBatchHelper exception after tile and first terrain key; no DB write attempted
by the test itself. Old overlay15a0cbc9… swallowed injected failure; new overlay
ee1af3f334e49b6ad5861e40af8fd3fbc3ff15a27811c92231c75fc80111bd81 rethrows exact
exception after releasing chunk locks. Both actual isolated child137, raw old 6/6
unchanged. This is a staged-batch fault contract, not power-loss during DB commit.
The enclosing synchronous/group storage code already aborts batch and marks
participants/dictionary dirty on exception. Ordinary nonstrict callback remains
unchanged; its failure handling requires separate audit.

Reproduce with run-strict-terrain-fault.py on marked stopped Stage72 native seed
and exact pinned old/new Core artifacts. Canonical patch73 (after exact Stage72
standalone baseline) applies and compares byte-identical; clean CI pending.
