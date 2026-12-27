"""Offline persistence acceptance: compare actual block states + 3D biomes."""
import csv
import hashlib
import json
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace/bench-results")
def read(name):
    with (root / "snapshots" / (name + ".tsv")).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))

before, after = read("canonical-before"), read("canonical-after")
assert len(before) == len(after) == 9, "Expected exactly 9 target chunks"
changed = []
for a, b in zip(before, after):
    assert (a["x"], a["z"]) == (b["x"], b["z"]), "Coordinate mismatch"
    assert a["state"] in {"NEEDS_CFRD", "NEEDS_LIGHTING", "COMPLETE"}
    # Runtime generation-tree state is explicitly transient. A stored DONE chunk
    # is initialized at NEEDS_CFRD/NEEDS_LIGHTING to restore runtime neighbours/light,
    # without rerunning terrain or Terra population.
    assert b["state"] in {"NEEDS_CFRD", "NEEDS_LIGHTING", "COMPLETE"}
    assert a["finalization"] == b["finalization"] == "DONE"
    assert int(a["nonAir"]) > 0 and int(b["nonAir"]) > 0
    comparable = [k for k in a if k != "state"]
    if any(a[k] != b[k] for k in comparable):
        changed.append({"x": a["x"], "z": a["z"],
                        "fields": [k for k in comparable if a[k] != b[k]]})
text = (root / "canonical-after.log").read_text()
assert "PROBE gen start" not in text, "Regeneration command invalidates the reload proof"
assert "PROBE snapshot canonical-after valid=9/9" in text
assert "Anchor population durably completed" not in text, "Unexpected generation on reload"
assert "Cross-chunk target prepared" not in text, "Unexpected generation on reload"
assert not changed, f"Content changed after restart: {changed}"
same_map = (root / "map-canonical-before.png").read_bytes() == (root / "map-after-restart.png").read_bytes()
result = {
    "passed": True,
    "targets": 9,
    "persisted_done_nonempty": 9,
    "runtime_states_after_reload": sorted({a["state"] for a in after}),
    "block_state_and_biome_hash_matches": 9,
    "non_air_total": sum(int(a["nonAir"]) for a in after),
    "surface_min": min(int(a["minSurface"]) for a in after),
    "surface_max": max(int(a["maxSurface"]) for a in after),
    "map_identical_after_restart": same_map,
    "generation_requested_on_restart": False,
    "y_range_inclusive": [-64, 319],
    "note": "Canonical block identifier + sorted named NBT state properties, both layers, all 384 Y levels and per-block 3D biome IDs. Entities/light/extra NBT excluded. Runtime tree state is transient, persisted finalization must remain DONE.",
}
(root / "persistence-verification.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
