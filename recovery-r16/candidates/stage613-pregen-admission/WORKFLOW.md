# Stage613 isolated native A/B workflow

`.github/workflows/p121-pregen-admission.yml` is a distinct workflow, not a
replacement for Stage608 or the strict unassisted acceptance. The workflow
checks out the exact native parent 3ee2c699f31d021621f9e33386379a03215007d1 in
its disposable runner after copying and verifying all seven exact Stage613
source/driver/contract blobs from object 5ad2531a9686c8a67c04f5c3e9446db21c365bfa.
The Stage608 native source build commands are unchanged; parent includes the exact single-record stdout telemetry repair only, no native algorithm change. Frozen ready core and
adapter JAR hashes remain unchanged. Exact Stage352 overlay preimages and pinned
Pregen plugin branch commit 7b9292a765c7c6a5800f8daf2f2e70004d2bd253 are verified
before Java 25 plugin compilation and pure contracts. No ref or live server
changes are performed by the workflow.

Two counterbalanced paired seeds (999 and 20261228), target 3 CPUs, 6 GiB,
no swap, heap3328 as actual Stage608 control, same native flags and lazy pages
off in both arms. Both use the same Stage352 near corridor setting. The only
arm change is PNX_PLUGIN_ASSIST=0|1; the optional on arm sends explicit travel
start at actual motion barrier, after both unassisted first joins. No spawn
spiral or hidden prewarm; cold plugin remains idle.

A separate always-run plugin-entry evidence step writes
stage613-entry-verdict.json. Off must have zero native entry/status, no malformed
markers and no cold/pre-motion entry. On must have positive actual native
request entry timestamp within completed motion window plus sampled status,
native outstanding count <=2. If zero, explicit INCONCLUSIVE failure; no
workload override to manufacture assistance. Missing result also inconclusive.
The pre-existing full native evidence/recovery/raw-equivalence validation step
still runs on failure, and writes separate strict unassisted and assisted gate
results. Strict unassisted red cannot be exchanged for assisted success.
No published fixture JAR; exact hashes, contracts and disposable logs/results
uploaded as test evidence. Compilation and native execution await the actual
GitHub Actions run; no success or speed claim.
