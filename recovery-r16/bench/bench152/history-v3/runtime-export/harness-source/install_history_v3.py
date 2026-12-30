"""Full unchanged CI core; full CI adapter plus ONLY two accepted BENCH guard classes."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

inputs = Path("/workspace/bench152/history-v3-inputs")
out = Path("/workspace/bench152/history-v3")
server = Path("/workspace/srv152history3")
bench = Path("/workspace/bench-results/PNX-Terra-1.0.0-BENCH-ONLY.jar")
base = Path("/workspace/bench152/history-v2-inputs/PNX-Terra-production-original.jar")
core = inputs / "powernukkitx-permanent-journal-fix.jar"
adapter = inputs / "PNX-Terra-paged-journal-fix.jar"
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(core) == "223f6ecbc18aec985d68cc7f2768dcb26fa3d1f41cb1b23ca18f589cc8c430c8"
assert sha(adapter) == "9540bb4567c61ae1346a189da3b9aae953f79c6367cb0d0cc71739ea10ac90ff"
assert sha(bench) == "4565d38998b05ba4a7940207349d1e7c30c87bddfd8f7b6cb7109e10e87f2bd1"
assert sha(base) == "d0c69956fd676269186a8c1ab711c874e11770e3565ba38de12a5d01fc5ea99c"
assert not (server / "worlds/world/db").exists()
prefix = "org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget"
keys = {prefix + ".class", prefix + "$Lease.class"}
destination = out / "PNX-Terra-1.0.0-BENCH-ONLY-PAGED-V3.jar"
marker = "META-INF/PNX-TERRA-BENCH-ONLY-v3.txt"
with zipfile.ZipFile(base) as old, zipfile.ZipFile(bench) as guard, zipfile.ZipFile(adapter) as ci:
    assert {n for n in ci.namelist() if n.startswith(prefix)} == keys
    assert all(ci.read(key) == old.read(key) for key in keys)
    assert all(guard.read(key) != ci.read(key) for key in keys)
    with zipfile.ZipFile(destination, "w") as patched:
        for info in ci.infolist():
            patched.writestr(info, guard.read(info.filename) if info.filename in keys else ci.read(info.filename))
        patched.writestr(marker, "BENCH ONLY. DO NOT DEPLOY. Exact full CI adapter, only accepted heap-only opt-in guard classes overlaid. Production cgroup admission is NOT tested.\n")
with zipfile.ZipFile(adapter) as ci, zipfile.ZipFile(destination) as patched:
    assert set(patched.namelist()) == set(ci.namelist()) | {marker}
    assert all(ci.read(name) == patched.read(name) for name in ci.namelist() if name not in keys)
shutil.copy2(core, server / "powernukkitx.jar")
shutil.copy2(destination, server / "plugins/PNX-Terra-1.0.0-BENCH-ONLY.jar")
result = dict(
    full_gradle_ci_run=52201134071,
    source_commit="cd2499f24de3cdf9b713ff5d97fb2783d9504e55",
    regression_test_head="10f5624dfcecf6c02d91be019a9521b0023b2a8e",
    core_sha256=sha(server / "powernukkitx.jar"), core_byte_identical_to_ci=True,
    raw_ci_adapter_sha256=sha(adapter), bench_adapter_sha256=sha(destination),
    pnxrtp_sha256=sha(server / "plugins/PNXRTP-1.5.2.jar"),
    changed_ci_entries=sorted(keys), added_entry=marker,
    all_other_ci_adapter_entries_byte_identical=True,
    production_guard_bytes_match_original_baseline=True,
    bench_guard_bytes_match_accepted_bench=True,
    production_cgroup_memory_admission_tested=False,
)
(out / "installed-inputs.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
