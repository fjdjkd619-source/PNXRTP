#!/usr/bin/env python3
"""Offline BENCH-ONLY comparison; does not run or recover the server."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

COLUMNS = ["x", "z", "state", "finalization", "nonAir",
           "blockStatesSHA256", "biomesSHA256", "minSurface", "maxSurface"]
FIELDS = ["nonAir", "blockStatesSHA256", "biomesSHA256",
          "minSurface", "maxSurface"]
TRANSIENT_STATES = {"NEEDS_CFRD", "NEEDS_LIGHTING", "COMPLETE"}


def targets():
    """Independently enumerate chunk centres in the radius-100 block circle."""
    return {(x, z) for x in range(-7, 7) for z in range(-7, 7)
            if (16 * x + 8) ** 2 + (16 * z + 8) ** 2 <= 10000}


def read(path):
    result = {}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"{path.name}: unexpected columns")
        for row in reader:
            if None in row:
                raise ValueError(f"{path.name}: excess columns")
            coordinate = (int(row["x"]), int(row["z"]))
            if coordinate in result:
                raise ValueError(f"{path.name}: duplicate coordinate {coordinate}")
            result[coordinate] = row
    return result


def verify(before_path, after_path):
    before, after = read(before_path), read(after_path)
    required = targets()
    if len(required) != 120:
        raise ValueError("Invalid target enumeration")
    for name, rows in [("before", before), ("after", after)]:
        if not required <= rows.keys():
            raise ValueError(f"{name}: missing required targets")
        for coordinate in sorted(required):
            row = rows[coordinate]
            prefix = f"{name} {coordinate}"
            if row["state"] not in TRANSIENT_STATES:
                raise ValueError(f"{prefix}: unexpected runtime state")
            if row["finalization"] != "DONE":
                raise ValueError(f"{prefix}: finalization is not DONE")
            if int(row["nonAir"]) <= 0:
                raise ValueError(f"{prefix}: empty target")
            for field in ["blockStatesSHA256", "biomesSHA256"]:
                if not re.fullmatch(r"[0-9a-f]{64}", row[field] or ""):
                    raise ValueError(f"{prefix}: invalid {field}")
            low, high = int(row["minSurface"]), int(row["maxSurface"])
            if not -64 <= low <= high <= 319:
                raise ValueError(f"{prefix}: invalid surface bounds")
    for coordinate in sorted(required):
        for field in FIELDS:
            if before[coordinate][field] != after[coordinate][field]:
                raise ValueError(f"{coordinate}: changed {field}")
    return {
        "passed": True,
        "scope": "BENCH-ONLY PNXRTP 1.5.2 history-v3; offline TSV comparison",
        "target_rule": "(16*x+8)^2+(16*z+8)^2 <= 10000",
        "targets": len(required),
        "done_before_and_after": len(required),
        "matching_content_targets": len(required),
        "minimum_non_air": min(int(after[c]["nonAir"]) for c in required),
        "surface_min": min(int(after[c]["minSurface"]) for c in required),
        "surface_max": max(int(after[c]["maxSurface"]) for c in required),
        "outside_target_rows_not_accepted": {
            "before": len(before.keys() - required),
            "after": len(after.keys() - required),
        },
        "input_sha256": {
            "before.tsv": hashlib.sha256(before_path.read_bytes()).hexdigest(),
            "after.tsv": hashlib.sha256(after_path.read_bytes()).hexdigest(),
        },
        "separate_recovery_tested_by_this_cli": False,
        "full_square_png_identical": False,
        "nexuz_tested": False,
    }


if __name__ == "__main__":
    directory = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    try:
        print(json.dumps(verify(directory / "before.tsv", directory / "after.tsv"),
                         indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(f"FAIL: {exc}")
