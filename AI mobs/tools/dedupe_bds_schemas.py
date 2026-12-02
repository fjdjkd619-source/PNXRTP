#!/usr/bin/env python3
"""Deduplicate BDS JSON schemas by $id, preferring server schemas for server-side pack data."""
import hashlib, json, posixpath, shutil
from urllib.parse import unquote
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "bds-audit/schema-root/metadata/json_schemas"
DST = ROOT / "bds-audit/schema-root-deduped/metadata/json_schemas"

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def normalize_id(value):
    try:
        decoded = unquote(value)
    except Exception:
        decoded = value
    slashes = decoded.replace("\\", "/")
    if not slashes.startswith("/"):
        slashes = "/" + slashes
    return posixpath.normpath(slashes).lower()

def priority(path):
    p = path.as_posix().lower()
    if "/server/" in p: return 0
    if "/client_server/" in p: return 1
    if "/client/" in p: return 2
    if "/protocol/" in p: return 3
    return 4

def main():
    if not SRC.is_dir():
        (ROOT / "bds-audit/schema-dedupe-summary.txt").write_text("schema source directory missing\n")
        return
    root_dst = ROOT / "bds-audit/schema-root-deduped"
    if root_dst.exists():
        shutil.rmtree(root_dst)
    DST.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    no_id = []
    invalid = 0
    all_files = sorted(SRC.rglob("*.json"))
    for path in all_files:
        try:
            obj = json.loads(path.read_text(encoding="utf-8-sig"))
            schema_id = obj.get("$id") if isinstance(obj, dict) else None
        except Exception:
            invalid += 1
            schema_id = None
        if isinstance(schema_id, str) and schema_id:
            groups[normalize_id(schema_id)].append(path)
        else:
            no_id.append(path)
    kept = []
    duplicate_groups = identical_groups = conflict_groups = 0
    for schema_id, paths in groups.items():
        ordered = sorted(paths, key=lambda p: (priority(p), len(p.as_posix()), p.as_posix()))
        chosen = ordered[0]
        hashes = {digest(p) for p in paths}
        if len(paths) > 1:
            duplicate_groups += 1
            if len(hashes) == 1: identical_groups += 1
            else: conflict_groups += 1
        rel = chosen.relative_to(SRC)
        target = DST / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(chosen, target)
        kept.append(target)
    for path in no_id:
        rel = path.relative_to(SRC)
        target = DST / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        kept.append(target)
    root_src = ROOT / "bds-audit/schema-root"
    if (root_src / "exist.json").is_file():
        shutil.copy2(root_src / "exist.json", root_dst / "exist.json")
    contents = sorted(p.relative_to(DST).as_posix() for p in kept)
    (root_dst / "contents.txt").write_text("\n".join(contents) + "\n", encoding="utf-8")
    summary = [
        "source_schema_files={}".format(len(all_files)),
        "unique_schema_ids={}".format(len(groups)),
        "duplicate_id_groups={}".format(duplicate_groups),
        "identical_duplicate_groups={}".format(identical_groups),
        "conflicting_duplicate_groups={}".format(conflict_groups),
        "schemas_without_id={}".format(len(no_id)),
        "invalid_json_schemas={}".format(invalid),
        "kept_schema_files={}".format(len(kept)),
        "selection_priority=server,client_server,client,protocol,other",
    ]
    (ROOT / "bds-audit/schema-dedupe-summary.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary))

if __name__ == "__main__":
    main()
