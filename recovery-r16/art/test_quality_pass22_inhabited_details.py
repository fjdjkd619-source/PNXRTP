#!/usr/bin/env python3
"""Deterministic author-geometry regression for the six pass22 models."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
from pathlib import Path
import sys

ART = Path(__file__).resolve().parent
if str(ART) not in sys.path:
    sys.path.insert(0, str(ART))

from architecture import metrics
from compose_natural_draft import check_geometry
from preview import render, route_audit
from terrain_clearance import clear_supported_paths
from validate_source_profiles import git_blob_sha1, validate
import compose_quality_pass22_inhabited_details as composer

CASES = {
    "cloudbarley_pass": ("cloudbarley_pass", "cloudbarley", 18, 0),
    "moonrift_cliff_sanctuary": ("moonrift_sanctuary", "moonrift", 17, 77),
    "sunring_trials": ("sunring_trials", "sunring", 24, 0),
    "silversong_lyric_house": ("silversong_lyric_house", "silversong", 17, 0),
    "deepglass_mine_exchange": ("deepglass_mine_exchange", "deepglass", 16, 0),
    "tidebreak_harbour": ("tidebreak_harbour", "tidebreak", 25, 2256),
}


def rows(v):
    return "".join(f"{x}\t{y}\t{z}\t{m}\n" for x,y,z,m in sorted(v.entries()))


def make(key):
    function, enhancer, goal_count, expected_water = CASES[key]
    module = importlib.import_module("flagship_" + key)
    v = getattr(module, function)()
    getattr(__import__("quality_pass22_inhabited_details"), enhancer)(v)
    clear = clear_supported_paths(v)
    assert clear["applied"] and not clear["failed"], (key, clear)
    geometry = check_geometry(v)
    routes = route_audit(v)
    assert len(routes["goals"]) == goal_count
    assert all(g["walkable"] and g["reachable"] for g in routes["goals"]), key
    assert geometry["connected_components_6"] == 1, (key, geometry)
    assert geometry["water_cells"] == expected_water, (key, geometry)
    assert geometry["exposed_below_or_horizontal_water_faces"] == 0, (key, geometry)
    bound = metrics(v)["bounds_nonair"]
    assert max(abs(bound[i]) for i in (0, 2, 3, 5)) <= 65, (key, bound)
    for pos in module.CHESTS:
        assert v.names[v.at(*pos)] == "chest", (key, pos)
    return v, routes, geometry


def main(output: Path | None = None):
    assert not validate(), "source profile/pin validation failed"
    composer.configure()
    if output is not None:
        output.mkdir(parents=True, exist_ok=False)
    result = {}
    for key in CASES:
        v, routes, geometry = make(key)
        rendered = rows(v)
        repeat, _, _ = make(key)
        assert rows(repeat) == rendered, key
        record = {
            "dimensions": metrics(v)["dimensions"],
            "occupied_nonair": metrics(v)["occupied_nonair"],
            "route_goals_reachable": sum(g["walkable"] and g["reachable"] for g in routes["goals"]),
            "water_cells": geometry["water_cells"],
            "water_faces_open": geometry["exposed_below_or_horizontal_water_faces"],
            "voxel_rows_sha256": hashlib.sha256(rendered.encode()).hexdigest(),
            "source_blob_sha1": git_blob_sha1(Path(importlib.import_module("flagship_" + key).__file__).read_bytes()),
            "overlay_code_blob_sha1": composer.DETAILS_GIT_BLOB,
            "prior_composer_blob_sha1": composer.PREVIOUS_COMPOSER_GIT_BLOB,
            "source_profile_manifest_sha256": composer.previous.PROFILE_SHA256,
            "author_loot_registry_sha256": composer.previous.REGISTRY_SHA256,
            "acceptance_scope": "synthetic author geometry only; no Terra/native/site/client acceptance",
        }
        result[key] = record
        if output is not None:
            folder=output/key;folder.mkdir()
            (folder/(key+".tsv")).write_text(rendered, encoding="utf-8")
            render(v, folder/(key+".png"))
            render(v, folder/(key+"-opposite.png"), angle=2)
            (folder/"metrics.json").write_text(json.dumps(record, indent=2)+"\n", encoding="utf-8")
        print("PASS22_AUTHOR_GEOMETRY", key, record["dimensions"], record["occupied_nonair"], record["route_goals_reachable"], record["voxel_rows_sha256"])
    if output is not None:
        (output/"manifest.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--output", type=Path);args=parser.parse_args();main(args.output)
