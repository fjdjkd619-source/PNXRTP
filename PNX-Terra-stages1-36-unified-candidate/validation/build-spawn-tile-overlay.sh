#!/usr/bin/env bash
# A narrow, metadata-preserving BENCH candidate. Never writes to a running server.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ADAPTER="${1:?usage: build-spawn-tile-overlay.sh CI_ADAPTER CI_CORE OUTPUT_DIRECTORY}"
CORE="${2:?usage: build-spawn-tile-overlay.sh CI_ADAPTER CI_CORE OUTPUT_DIRECTORY}"
OUT="${3:?usage: build-spawn-tile-overlay.sh CI_ADAPTER CI_CORE OUTPUT_DIRECTORY}"
: "${LOMBOK_JAR:?Set LOMBOK_JAR to the local Lombok annotation-processor JAR}"
[[ -s "$LOMBOK_JAR" ]] || { echo "Missing Lombok JAR: set LOMBOK_JAR to an existing file" >&2; exit 2; }
python3 - "$ADAPTER" "$CORE" <<'PY'
import hashlib, pathlib, sys
for path, expected in zip(sys.argv[1:], (
    "9540bb4567c61ae1346a189da3b9aae953f79c6367cb0d0cc71739ea10ac90ff",
    "223f6ecbc18aec985d68cc7f2768dcb26fa3d1f41cb1b23ca18f589cc8c430c8",
)):
    actual = hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
    if actual != expected:
        raise SystemExit(f"STOP: wrong CI artifact {path}: {actual}; use CI run 52201134071 or re-audit")
print("PASS unmodified GREEN CI run 52201134071 pair")
PY
python3 "$ROOT/tools/audit_spawn_village_bounds.py" > /dev/null
mkdir -p "$OUT"
CLASSES="$(mktemp -d)"
trap 'rm -rf "$CLASSES"' EXIT
CP="$ADAPTER:$CORE"
S="$ROOT/source/org/powernukkitx/terra"
# Core is Java 25, adapter target remains Java 21. Preserve Gradle parameter/debug metadata.
# The existing native APIs emit removal warnings; no runtime protection is suppressed.
javac --release 21 -g -parameters -Xlint:all,-removal,-processing -Werror \
    -cp "$CP:$LOMBOK_JAR" -processorpath "$LOMBOK_JAR" -d "$CLASSES" \
    "$S/delegate/PNXServerWorld.java" \
    "$S/crosschunk/finalize/PnxChunkHandle.java" \
    "$S/crosschunk/finalize/PnxDurableProjectionReadback.java" \
    "$S/crosschunk/bounds/OrigenBoundsCatalog.java" > "$OUT/compile.txt" 2>&1
javac --release 21 -g -parameters -Xlint:all -Werror -proc:none -cp "$CP" \
    -d "$CLASSES" "$ROOT/validation/BoundsCatalogSnapshot.java"
java -cp "$CLASSES:$CP" BoundsCatalogSnapshot > "$OUT/catalog-after.tsv"
java -cp "$CP:$CLASSES" BoundsCatalogSnapshot > "$OUT/catalog-before.tsv"
for NAME in org.powernukkitx.terra.delegate.PNXServerWorld \
            org.powernukkitx.terra.crosschunk.finalize.PnxChunkHandle \
            org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog; do
    javap -public -classpath "$CP" "$NAME" > "$OUT/${NAME##*.}-api-before.txt"
    javap -public -classpath "$CLASSES:$CP" "$NAME" > "$OUT/${NAME##*.}-api-after.txt"
    cmp "$OUT/${NAME##*.}-api-before.txt" "$OUT/${NAME##*.}-api-after.txt"
done
python3 - "$ADAPTER" "$CORE" "$CLASSES" "$OUT" "$ROOT" <<'PY'
import hashlib, json, pathlib, subprocess, sys, zipfile
adapter, core, classes, out, root = map(pathlib.Path, sys.argv[1:])
digest = lambda b: hashlib.sha256(b).hexdigest()
world = "org/powernukkitx/terra/delegate/PNXServerWorld"
world_entries = sorted(str(p.relative_to(classes)) for p in classes.rglob("*.class")
                       if str(p.relative_to(classes)).startswith(world))
helper_prefix = "org/powernukkitx/terra/crosschunk/finalize/PnxDurableProjectionReadback"
helper_entries = sorted(str(p.relative_to(classes)) for p in classes.rglob("*.class")
                        if str(p.relative_to(classes)).startswith(helper_prefix))
handle = "org/powernukkitx/terra/crosschunk/finalize/PnxChunkHandle.class"
diagnostic_entries = [handle, *helper_entries]
entries = [*world_entries, *diagnostic_entries, "org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.class"]
with zipfile.ZipFile(adapter) as baseline:
    original_world = sorted(n for n in baseline.namelist()
                            if n.startswith(world) and n.endswith(".class"))
    if world_entries != original_world:
        raise SystemExit(f"STOP unexpected world-adapter nest delta: {world_entries} vs {original_world}")
    changes = {n: {"before": (None if n in helper_entries and n not in baseline.namelist() else digest(baseline.read(n))),
                   "after": digest((classes/n).read_bytes())}
               for n in entries}
before, after = [dict(line.split("\t", 1) for line in (out/name).read_text().splitlines())
                 for name in ("catalog-before.tsv", "catalog-after.tsv")]
changed_profiles = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
if changed_profiles != ["fantasy_spawn_village", "fantasy_village"]:
    raise SystemExit(f"STOP unexpected bounds delta: {changed_profiles}")
def archive(path, names):
    with zipfile.ZipFile(path, "w") as z:
        for name in names:
            info = zipfile.ZipInfo(name, (2026, 12, 28, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, (classes/name).read_bytes())
candidate = out/"spawn-tile-staging-candidate.BENCH-ONLY.zip"
diagnostic = out/"tile-conflict-diagnostic-CIv3.BENCH-ONLY.zip"
archive(candidate, entries)
archive(diagnostic, diagnostic_entries)
manifest = {
    "kind": "BENCH-ONLY generation candidate, not a deployment or native acceptance",
    "baseCiRun": 52201134071,
    "baseAdapterSha256": digest(adapter.read_bytes()), "baseCoreSha256": digest(core.read_bytes()),
    "sourceHead": subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip(),
    "sourceDirty": bool(subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"], text=True).strip()),
    "compiler": "JDK25 --release21 -g -parameters",
    "classDelta": changes, "changedProfileIds": changed_profiles,
    "publicApiUnchanged": True, "unchangedOriginalProfileCount": 371,
    "scopeLifecycleAndJournalClassesReplaced": False,
    "heapGuardClassesReplaced": False, "coreEntriesReplaced": False,
    "overlaySha256": digest(candidate.read_bytes()), "diagnosticSha256": digest(diagnostic.read_bytes()),
    "diagnosticReplacesOnly": handle, "diagnosticAdditionalSupportClasses": helper_entries, "nativeWorldVerified": False,
}
(out/"provenance.json").write_text(json.dumps(manifest, indent=2)+"\n")
print(json.dumps(manifest, indent=2))
PY
