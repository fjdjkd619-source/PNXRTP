#!/usr/bin/env python3
"""Reproduce the Terra 6.6.1 ConfigPack migration represented by candidate R4.

The pinned upstream checkout is immutable at the Git ref level, but its working tree
is migrated in-place before pack audit, bounds analysis, and artifact assembly.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ATTRIBUTE_HEADER = re.compile(r"^(?P<indent>[ \t]*)attributes\s*:(?:[ \t]*#.*)?$")
NONEMPTY = re.compile(r"^(?P<indent>[ \t]*)(?P<body>.*)$")


def strip_attributes(path: Path, root: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    kept: list[str] = []
    removed: list[str] = []
    index = 0
    while index < len(lines):
        match = ATTRIBUTE_HEADER.match(lines[index].rstrip("\r\n"))
        if not match:
            kept.append(lines[index])
            index += 1
            continue

        indent = len(match.group("indent").expandtabs(8))
        start = index
        index += 1
        while index < len(lines):
            line = lines[index].rstrip("\r\n")
            if not line.strip() or line.lstrip().startswith("#"):
                index += 1
                continue
            child = NONEMPTY.match(line)
            child_indent = len(child.group("indent").expandtabs(8))
            if child_indent <= indent:
                break
            index += 1
        removed.append("".join(lines[start:index]))
    if removed:
        normalized_lines = []
        for line in kept:
            has_newline = line.endswith(("\\n", "\\r"))
            clean = line.rstrip(" \\t\\r\\n")
            normalized_lines.append(clean + ("\\n" if has_newline else ""))
        normalized = "".join(normalized_lines).rstrip("\\r\\n")
        path.write_text(normalized + ("\\n" if normalized else ""), encoding="utf-8")
    return removed


def migrate(root: Path) -> dict:
    pack = root / "pack.yml"
    meta = root / "meta.yml"
    if not pack.is_file() or not meta.is_file():
        raise SystemExit(f"Not a TerraOverworldConfig root: {root}")

    pack_text = pack.read_text(encoding="utf-8")
    replacements = {
        'biome-provider-pipeline: "3.+"': 'biome-provider-pipeline-v2: "1.+"',
        'biome-provider-extrusion: "2.+"': 'biome-provider-extrusion: "1.+"',
    }
    for old, new in replacements.items():
        if old in pack_text:
            pack_text = pack_text.replace(old, new, 1)
    pack_text = re.sub(r"(?m)^\s*(?:config-attributes|minecraft-attributes):[^\n]*\n", "", pack_text)
    if "biome-provider-pipeline-v2: \"1.+\"" not in pack_text:
        raise SystemExit("Terra 6.6.1 addon biome-provider-pipeline-v2 is missing")
    if re.search(r"(?m)^\s*biome-provider-pipeline:", pack_text):
        raise SystemExit("Unsupported Terra 7 biome-provider-pipeline dependency remains")
    pack.write_text(pack_text, encoding="utf-8")

    meta_text = meta.read_text(encoding="utf-8")
    if "floating-island-max-y:" not in meta_text:
        match = re.search(r"(?m)^top-y:\s*(\d+)\s*$", meta_text)
        if not match:
            raise SystemExit("meta.yml top-y is missing; cannot derive floating island ceiling")
        ceiling = int(match.group(1)) - 24
        meta_text = meta_text[:match.end()] + f"\nfloating-island-max-y: {ceiling} # top-y - 24; Terra 6.6.1 meta resolver" + meta_text[match.end():]
        meta.write_text(meta_text, encoding="utf-8")

    compat_path = root / "compat" / "unsupported-attributes.yml"
    compat_path.parent.mkdir(parents=True, exist_ok=True)
    existing_files: dict = {}
    if compat_path.is_file():
        try:
            import yaml
            loaded = yaml.safe_load(compat_path.read_text(encoding="utf-8")) or {}
            existing_files = loaded.get("files", {}) if isinstance(loaded, dict) else {}
        except Exception as error:
            raise SystemExit(f"Cannot read existing compatibility archive {compat_path}: {error}")

    removed_count = 0
    for path in sorted(root.rglob("*.yml")):
        if ".git" in path.parts or path == compat_path:
            continue
        removed = strip_attributes(path, root)
        if removed:
            key = path.relative_to(root).as_posix()
            existing_files.setdefault(key, []).extend(removed)
            removed_count += len(removed)

    import yaml
    compat_data = {
        "notice": "Original Terra 7+ biome attributes removed from active Terra 6.6.1 configs; preserved verbatim pending platform-specific replacements.",
        "files": existing_files,
    }
    compat_path.write_text(yaml.safe_dump(compat_data, sort_keys=True, allow_unicode=True, width=120), encoding="utf-8")

    active_attributes = []
    for path in root.rglob("*.yml"):
        if ".git" in path.parts or path == compat_path:
            continue
        if ATTRIBUTE_HEADER.search(path.read_text(encoding="utf-8")):
            active_attributes.append(path.relative_to(root).as_posix())
    if active_attributes:
        raise SystemExit("Active unsupported attributes remain: " + ", ".join(active_attributes[:20]))

    report = {
        "migration": "terra-6.6.1-r4-compatible",
        "configpack_id": "OVERWORLD",
        "removed_attribute_blocks_this_run": removed_count,
        "preserved_attribute_files": len(existing_files),
        "active_unsupported_attribute_sections": 0,
        "addons": {
            "biome-provider-pipeline-v2": "1.+",
            "biome-provider-extrusion": "1.+",
        },
        "floating_island_max_y": int(re.search(r"(?m)^floating-island-max-y:\s*(\d+)", meta_text).group(1)),
    }
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    report = migrate(root)
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
