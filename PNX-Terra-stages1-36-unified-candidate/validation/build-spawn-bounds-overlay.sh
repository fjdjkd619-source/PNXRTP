#!/usr/bin/env bash
# Compile a one-class, BENCH-ONLY overlay. Does not change a runtime JAR.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BASE_JAR="${1:?usage: build-spawn-bounds-overlay.sh EXACT_ADAPTER_JAR OUTPUT_DIRECTORY}"
OUT="${2:?usage: build-spawn-bounds-overlay.sh EXACT_ADAPTER_JAR OUTPUT_DIRECTORY}"
mkdir -p "$OUT/classes"
python3 - "$BASE_JAR" <<'PY'
import hashlib, sys, zipfile
expected = {
    "org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.class":
        "716d97650bdd99b592e1f2df3ef42a79a0c5cd1f845f591a4b8622297c13e73a",
    "org/powernukkitx/terra/crosschunk/bounds/ScriptBoundsProfile.class":
        "0e96cf1122b2341344a932e9bbcf8542f8943f399424ef05e6936022f939de4f",
    "org/powernukkitx/terra/delegate/PNXServerWorld.class":
        "b320edd370203ccb3cb197acd7cf301c95c628db8950af9d0e6afc8a71ca1d52",
}
with zipfile.ZipFile(sys.argv[1]) as z:
    for name, digest in expected.items():
        if hashlib.sha256(z.read(name)).hexdigest() != digest:
            raise SystemExit(f"STOP incompatible {name}; use the audited adapter or re-audit")
print("PASS exact shipped catalog/profile/caller identity")
PY
python3 "$ROOT/tools/audit_spawn_village_bounds.py" > "$OUT/audit.json"
javac --release 21 -Xlint:all -Werror -cp "$BASE_JAR" -d "$OUT/classes" \
    "$ROOT/source/org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.java"
javac --release 21 -Xlint:all -Werror -cp "$BASE_JAR" -d "$OUT/probe" \
    "$ROOT/validation/BoundsCatalogSnapshot.java"
java -cp "$OUT/probe:$BASE_JAR" BoundsCatalogSnapshot > "$OUT/catalog-before.tsv"
java -cp "$OUT/classes:$OUT/probe:$BASE_JAR" BoundsCatalogSnapshot > "$OUT/catalog-after.tsv"
javap -public -classpath "$BASE_JAR" org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog \
    > "$OUT/api-before.txt"
javap -public -classpath "$OUT/classes:$BASE_JAR" org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog \
    > "$OUT/api-after.txt"
cmp "$OUT/api-before.txt" "$OUT/api-after.txt"
python3 - "$BASE_JAR" "$OUT" <<'PY'
import hashlib, json, sys, zipfile
from pathlib import Path
base, out = Path(sys.argv[1]), Path(sys.argv[2])
a, b = [
    dict(line.split("\t", 1) for line in (out / name).read_text().splitlines())
    for name in ("catalog-before.tsv", "catalog-after.tsv")
]
changed = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
if changed != ["fantasy_spawn_village", "fantasy_village"]:
    raise SystemExit(f"STOP unexpected catalog delta: {changed}; re-audit before use")
name = "org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.class"
data = (out / "classes" / name).read_bytes()
archive = out / "spawn-audited-bounds-overlay.BENCH-ONLY.zip"
info = zipfile.ZipInfo(name, (2026, 12, 28, 0, 0, 0))
info.compress_type = zipfile.ZIP_DEFLATED
with zipfile.ZipFile(archive, "w") as z:
    z.writestr(info, data)
manifest = {
    "kind": "BENCH-ONLY one-class overlay; not a complete adapter or deployment",
    "baseJarSha256": hashlib.sha256(base.read_bytes()).hexdigest(),
    "class": name, "classSha256": hashlib.sha256(data).hexdigest(),
    "overlaySha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
    "changedProfileIds": changed,
    "unchangedOriginalProfileCount": len(a) - 3 - 1,
    "fallbackSingletonReachUnchanged": True, "publicApiUnchanged": True,
    "nativeGenerationTestedByThisBuild": False,
}
(out / "provenance.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(json.dumps(manifest, indent=2))
PY
