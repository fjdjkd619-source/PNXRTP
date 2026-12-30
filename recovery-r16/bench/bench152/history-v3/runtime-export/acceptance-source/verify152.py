"""Read-only acceptance for actual commands, futures and persisted target chunks."""
from pathlib import Path
import collections
import csv
import json
import re
import struct
import sys
import tarfile
import tempfile

from verify_disk_records import load, relevant

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace/bench152")
radius = int(sys.argv[2]) if len(sys.argv) > 2 else 100
assert radius in {16, 100}
expected = {
    (x, z) for x in range(-7, 8) for z in range(-7, 8)
    if (x * 16 + 8) ** 2 + (z * 16 + 8) ** 2 <= radius ** 2
}
count = 4 if radius == 16 else 120
assert len(expected) == count

def events(name):
    return [line.split("\t") for line in (root / f"telemetry-{name}.tsv").read_text().splitlines()]

generation = events("generation")
submissions = [e for e in generation if e[1] == "submit"]
completed = [e for e in generation if e[1] == "complete"]
coords = lambda rows: [(int(e[2]), int(e[3])) for e in rows]
assert len(submissions) == len(completed) == count
assert set(coords(submissions)) == set(coords(completed)) == expected
assert all(n == 1 for n in collections.Counter(coords(submissions)).values())
assert all(e[4:] == ["COMPLETE/DONE", "OK"] for e in completed)
metrics = [dict(re.findall(r"(\w+)=([-\w]+)", e[2])) for e in generation if e[1] == "metrics"]
assert max(int(m["pending"]) for m in metrics) == 1
assert all(int(m["rejected"]) == 0 for m in metrics)
assert metrics[-1]["generating"] == "false" and metrics[-1]["pending"] == "0"
assert int(metrics[-1]["finished"]) == count
assert generation[-1][1] == "metrics"
final_stop = next(e for e in generation[generation.index(submissions[-1]):]
                  if e[1] == "metrics" and "generating=false" in e[2])
assert int(final_stop[0]) >= int(completed[-1][0]), "Early radius completion"
interrupted = events("interrupted")
first_interrupted = next(e for e in interrupted if e[1] == "submit")
assert coords([first_interrupted]) == coords([submissions[0]]) == [(0, 0)]
for name in ["checkpoint-before-shutdown.txt", "checkpoint-after-shutdown.txt"]:
    lines = (root / name).read_text().splitlines()
    assert lines[:3] == ["0", "0", "0"] and lines[-1] == "complete-future-v1"
assert ((root / "checkpoint-before-shutdown.txt").read_bytes()
        == (root / "checkpoint-after-shutdown.txt").read_bytes())
drain = (root / "run-result.json").read_text()
assert json.loads(drain)["success"] is True
stopped = json.loads(drain)["stopped_phase_telemetry"]
assert stopped.count("\tsubmit\t") == stopped.count("\tcomplete\t") == 1
assert "\tcomplete\t0\t0\tCOMPLETE/DONE\tOK" in stopped
assert re.search(r"generating=false pending=1", stopped)

def plain(name):
    return re.sub(r"\x1b\[[0-9;]*m", "", (root / name).read_text(errors="replace"))

interrupted_log = plain("interrupted.log")
gen_log = plain("generation.log")
after_log = plain("readback.log")
assert interrupted_log.count("Дождись завершения COMPLETE-запросов") >= 4
assert gen_log.count("Дождись завершения COMPLETE-запросов") >= 1
assert "generationStages=13 dependencyReach=256" in gen_log
assert "RTPGen reached configured radius." in gen_log
assert int((root / "checkpoint-radius-finished.txt").read_text().splitlines()[7]) == radius
for forbidden in ["PROBE gen start", "Anchor population durably completed",
                  "Cross-chunk target prepared", "Generation started:"]:
    assert forbidden not in after_log, f"Unexpected generation on reload: {forbidden}"
assert "DuplicateEntryException" not in interrupted_log + gen_log + after_log

def snapshot(name):
    with (root / name).open() as f:
        return {(int(r["x"]), int(r["z"])): r for r in csv.DictReader(f, delimiter="\t")}

a, b = snapshot("before.tsv"), snapshot("after.tsv")
for key in expected:
    aa, bb = a[key], b[key]
    assert aa["finalization"] == bb["finalization"] == "DONE", key
    assert int(aa["nonAir"]) > 0 and int(bb["nonAir"]) > 0
    assert {k: v for k, v in aa.items() if k != "state"} == {
        k: v for k, v in bb.items() if k != "state"
    }, key
assert (root / "surface-before.png").read_bytes() == (root / "surface-after.png").read_bytes()

with tempfile.TemporaryDirectory() as tmp:
    datasets = []
    for i, name in enumerate(["world-before-restart.tar.gz", "world-after-restart.tar.gz"]):
        dest = Path(tmp) / str(i)
        with tarfile.open(root / name) as tf:
            tf.extractall(dest, filter="data")
        datasets.append(load(dest / "world/db"))
    old, new = datasets
rows = []
for x, z in sorted(expected):
    aa = {k: v for k, v in old.items() if relevant(k, x, z)}
    bb = {k: v for k, v in new.items() if relevant(k, x, z)}
    tags = collections.Counter(k[8] for k in aa)
    assert tags[0x2f] > 0 and tags[0x2b] == tags[0x36] == 1
    assert struct.unpack("<i", aa[struct.pack("<iiB", x, z, 0x36)])[0] == 2
    assert aa == bb, (x, z)
    rows.append(dict(x=x, z=z, records=len(aa), subchunks=tags[0x2f], byte_identical=True))
(root / "disk-record-verification.json").write_text(json.dumps(rows, indent=2))
summary = dict(
    passed=True, radius=radius, exact_unique_complete_targets=count,
    plugin_owned_max_pending=1, request_failures=0,
    stopped_request_drains_without_new_submission=True,
    geometry_changes_denied_while_pending=True,
    interrupted_checkpoint_revisited=True,
    radius_finished_only_after_last_future=True,
    readback_without_generation=True,
    all_block_state_and_3d_biome_hashes_match=count,
    byte_identical_persisted_done_chunks=count,
    records_compared=sum(r["records"] for r in rows),
    subchunks_compared=sum(r["subchunks"] for r in rows),
    non_air_total=sum(int(b[k]["nonAir"]) for k in expected),
    surface_range=[min(int(b[k]["minSurface"]) for k in expected),
                   max(int(b[k]["maxSurface"]) for k in expected)],
    target_x_range=[min(x for x, z in expected), max(x for x, z in expected)],
    target_z_range=[min(z for x, z in expected), max(z for x, z in expected)],
    surface_map_identical=True,
    exclusions="Bedrock client, entities, lighting, scheduled ticks, crash/power loss; BENCH-ONLY adapter memory admission, not production cgroup validation",
)
(root / "verification.json").write_text(json.dumps(summary, indent=2))
(root / "target-coordinates.tsv").write_text("x\tz\n" + "".join(f"{x}\t{z}\n" for x, z in sorted(expected)))
print(json.dumps(summary, indent=2))
