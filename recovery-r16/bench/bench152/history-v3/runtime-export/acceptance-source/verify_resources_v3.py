"""Combine actual r100 generation resources and separate public journal recovery."""
from pathlib import Path
import csv
import json
import re
import sys

root = Path(sys.argv[1])
assert json.loads((root/"verification.json").read_text())["passed"] is True
assert json.loads((root/"run-result.json").read_text())["success"] is True
commands = [json.loads(s) for s in (root/"commands.jsonl").read_text().splitlines()]
stops = [e for e in commands if e["event"] == "stopped"]
assert len(stops) == 3
assert {e["phase"] for e in stops} == {"interrupted", "generation", "readback"}
assert all(e["exit_code"] == 0 for e in stops)
for phase in ("interrupted", "generation", "readback"):
    text = re.sub(r"\x1b\[[0-9;]*m", "", (root/f"{phase}.log").read_text())
    for failure in (
        "WAL retained-index capacity reached", "Terra population failed",
        "Placement scopes must close LIFO", "OutOfMemoryError", "PROBE failed",
        "monitor failure", "NoSuchMethodError", "NoClassDefFoundError", "LinkageError",
        "Generation diagnostic severity=ERROR", "DuplicateEntryException",
    ):
        assert failure not in text, (phase, failure)
with (root/"resources.tsv").open() as stream:
    rows = list(csv.DictReader(stream, delimiter="\t"))
java = [r for r in rows if int(r["rss_kib"]) > 0]
assert len(java) >= 2
assert max(int(r["rss_kib"]) for r in java) < 12*1024*1024
assert min(int(r["available_memory_kib"]) for r in rows) > 2*1024*1024
assert min(int(r["free_disk_bytes"]) for r in rows) > 1024**3
recovery = json.loads((root/"recovery-public/recovery-result.json").read_text())
assert recovery["public_constructor_recovery_passed"] is True
assert recovery["synthetic_self_test"] is False
assert recovery["primary_events"] > 450000
assert recovery["full_backend_identities_match_authoritative_primary"] is True
assert recovery["primary_bytes_unchanged"] is True
assert recovery["actual_jvm_exit"] == 0
with (root/"recovery-public/resources.tsv").open() as stream:
    recovery_rows = list(csv.DictReader(stream, delimiter="\t"))
assert recovery_rows
assert max(int(r["rss_kib"]) for r in recovery_rows) < 12*1024*1024
assert min(int(r["available_memory_kib"]) for r in recovery_rows) > 2*1024*1024
assert min(int(r["free_disk_bytes"]) for r in recovery_rows) > 1024**3
result = dict(
    passed=True, actual_public_constructor_recovery=True,
    recovered_events=recovery["primary_events"],
    recovered_unique_identities=recovery["backend_unique_identities"],
    constructor_wall_seconds=recovery["constructor_wall_seconds"],
    constructor_proc_hwm_kib=recovery["constructor_hwm_kib"],
    constructor_io_delta=recovery["constructor_io_delta"],
    clean_game_jvm_exits={e["phase"]:e["exit_code"] for e in stops},
    standalone_recovery_jvm_exit=recovery["actual_jvm_exit"],
    resource_samples=len(rows), game_sample_interval_seconds=5,
    game_peak_observed_rss_kib=max(int(r["rss_kib"]) for r in java),
    game_peak_proc_hwm_kib=max(int(r["hwm_kib"]) for r in java),
    harness_peak_proc_hwm_kib=max(int(r["harness_hwm_kib"]) for r in rows),
    game_minimum_available_memory_kib=min(int(r["available_memory_kib"]) for r in rows),
    game_peak_journal_logical_bytes=max(int(r["journal_bytes"]) for r in rows),
    game_peak_world_logical_bytes=max(int(r["world_bytes"]) for r in rows),
    game_minimum_filesystem_free_bytes=min(int(r["free_disk_bytes"]) for r in rows),
    recovery_peak_sampled_rss_kib=max(int(r["rss_kib"]) for r in recovery_rows),
    recovery_minimum_available_memory_kib=min(int(r["available_memory_kib"]) for r in recovery_rows),
    recovery_minimum_filesystem_free_bytes=min(int(r["free_disk_bytes"]) for r in recovery_rows),
    concurrent_load="Fresh actor diagnostic game JVM ran on a different world/WAL during recovery; no isolated performance claim.",
    limitations="Observed RSS/HWM and logical sizes, not live heap/allocated blocks. BENCH-ONLY heap opt-in; production cgroup admission unverified.",
)
(root/"resource-verification.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
