#!/usr/bin/env python3
"""Fail-closed alignment check for R16 authoring geometry and companion loot.

Run from any directory: python recovery-r16/art/validate_source_profiles.py
This is an authoring consistency check only; it does not compile TerraScript,
place structures naturally, exercise PNX actors, or provide artistic acceptance.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ART = Path(__file__).resolve().parent
REPO = ART.parents[1]
PROFILE_PATH = ART / "source_profiles.v1.json"


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + bytes([0]) + data).hexdigest()


def load_module(source: Path, key: str):
    if str(ART) not in sys.path:
        sys.path.insert(0, str(ART))
    name = "r16_author_profile_" + key
    spec = importlib.util.spec_from_file_location(name, source)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load authoring source: {source}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def validate() -> list[str]:
    errors: list[str] = []
    data = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    if data.get("schema") != "pnxterra.r16.authoring-source-profiles" or data.get("schemaVersion") != 1:
        return ["unsupported source-profile schema"]
    profiles = data.get("profiles")
    if not isinstance(profiles, list) or not profiles:
        return ["profiles must be a non-empty list"]
    seen_ids: set[str] = set()
    seen_paths: set[str] = set()
    chest_total = 0
    for p in profiles:
        pid = p.get("profileId")
        source_rel = p.get("sourcePath")
        loot_rel = p.get("lootCompanionPath")
        if not isinstance(pid, str) or not pid or pid in seen_ids:
            errors.append(f"{pid!r}: missing or duplicate profileId")
            continue
        seen_ids.add(pid)
        if source_rel in seen_paths:
            errors.append(f"{pid}: duplicate sourcePath {source_rel}")
            continue
        seen_paths.add(source_rel)
        source = REPO / source_rel
        loot_path = REPO / loot_rel
        if not source.is_file():
            errors.append(f"{pid}: source missing: {source_rel}")
            continue
        if not loot_path.is_file():
            errors.append(f"{pid}: loot companion missing: {loot_rel}")
            continue
        raw = source.read_bytes()
        actual_blob = git_blob_sha1(raw)
        if actual_blob != p.get("gitBlobSha1"):
            errors.append(f"{pid}: stale gitBlobSha1 (manifest={p.get('gitBlobSha1')}, actual={actual_blob}); refresh profile after source edit")
        try:
            module = load_module(source, pid)
            chests = getattr(module, "CHESTS")
            if not isinstance(chests, dict):
                raise TypeError("CHESTS is not a dict")
            source_chests = {tuple(pos): payload[0] for pos, payload in chests.items()}
            loot = json.loads(loot_path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{pid}: cannot inspect source/companion: {type(exc).__name__}: {exc}")
            continue
        feature_root = p.get("featureRootId")
        if loot.get("structure", {}).get("id") != feature_root:
            errors.append(f"{pid}: companion structure.id does not match profile featureRootId {feature_root!r}")
        if len(source_chests) != p.get("expectedChestCount"):
            errors.append(f"{pid}: source CHESTS count {len(source_chests)} != profile {p.get('expectedChestCount')}")
        tables = loot.get("tables")
        if not isinstance(tables, list):
            errors.append(f"{pid}: companion tables must be an array")
            continue
        if len(tables) != len(source_chests):
            errors.append(f"{pid}: source CHESTS count {len(source_chests)} != companion table count {len(tables)}")
        transformed = p.get("customNameTransform")
        expected: dict[tuple[int, int, int], str] = {}
        for pos, name in source_chests.items():
            if transformed == "ascii-apostrophe-to-curly":
                name = name.replace("'", "’")
            elif transformed != "none":
                errors.append(f"{pid}: unsupported customNameTransform {transformed!r}")
                break
            expected[pos] = name
        actual: dict[tuple[int, int, int], str] = {}
        table_ids: set[str] = set()
        for table in tables:
            chest = table.get("chest", {})
            try:
                pos = tuple(int(v) for v in chest["pos"])
            except (KeyError, TypeError, ValueError):
                errors.append(f"{pid}: malformed chest position in table {table.get('id')!r}")
                continue
            if len(pos) != 3:
                errors.append(f"{pid}: chest position must contain exactly 3 coordinates")
                continue
            name = chest.get("name")
            if pos in actual:
                errors.append(f"{pid}: duplicate companion chest position {pos}")
            actual[pos] = name
            tid = table.get("id")
            if not isinstance(tid, str) or tid in table_ids:
                errors.append(f"{pid}: missing or duplicate companion table id {tid!r}")
            table_ids.add(tid)
            marker = table.get("nativeMarker", {})
            if not isinstance(marker.get("Table"), str) or not isinstance(marker.get("Entries"), list):
                errors.append(f"{pid}: table {tid!r} lacks nativeMarker Table/Entries")
            elif len(marker["Entries"]) != len(table.get("entries", [])):
                errors.append(f"{pid}: table {tid!r} marker entry count differs from authoring entries")
        for pos in sorted(set(expected) | set(actual)):
            if expected.get(pos) != actual.get(pos):
                errors.append(f"{pid}: chest identity mismatch at {pos}: source={expected.get(pos)!r}, companion={actual.get(pos)!r}")
        chest_total += len(source_chests)
    print(f"SOURCE_PROFILE_RESULT profiles={len(profiles)} chests={chest_total} errors={len(errors)}")
    for error in errors:
        print("ERROR", error)
    return errors


if __name__ == "__main__":
    raise SystemExit(1 if validate() else 0)
