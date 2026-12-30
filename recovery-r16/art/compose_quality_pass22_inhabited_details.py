#!/usr/bin/env python3
"""Compose the six author-only high-detail upgrades over the frozen pass21 pack.

This does not change model profiles, biome routes, chest tables, or native
admission. It is an auditable geometry successor; native Terra checks remain a
separate gate owned by the integration workflow.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import compose_quality_cloudbarley_moonrift_sunring_author_overlay as previous
import compose_initial_author_overlay as initial
import quality_pass22_inhabited_details as details

PREVIOUS_COMPOSER_GIT_BLOB = "4db5d76275bf3fee9e85e0bdf7381bb06f663975"
DETAILS_GIT_BLOB = "8c9a7db13fefc782a550056d50e9d90f9a0d2642"
ENHANCERS = {
    "cloudbarley_pass": ("cloudbarley_pass", details.cloudbarley),
    "moonrift_cliff_sanctuary": ("moonrift_sanctuary", details.moonrift),
    "sunring_trials": ("sunring_trials", details.sunring),
    "silversong_lyric_house": ("silversong_lyric_house", details.silversong),
    "deepglass_mine_exchange": ("deepglass_mine_exchange", details.deepglass),
    "tidebreak_harbour": ("tidebreak_harbour", details.tidebreak),
}


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def configure():
    previous.configure()
    blob = initial.git_blob_sha1(Path(previous.__file__).read_bytes())
    require(blob == PREVIOUS_COMPOSER_GIT_BLOB, "pass21 composer pin drift")
    overlay_blob = initial.git_blob_sha1(Path(details.__file__).read_bytes())
    require(overlay_blob == DETAILS_GIT_BLOB, "pass22 geometry overlay pin drift")
    original_loader = initial.load_module

    def load_module(source: Path, key: str):
        module = original_loader(source, key)
        if key in ENHANCERS:
            name, enhance = ENHANCERS[key]
            original = getattr(module, name)

            def authored_successor(*args, **kwargs):
                voxels = original(*args, **kwargs)
                enhance(voxels)
                return voxels

            setattr(module, name, authored_successor)
        return module

    initial.load_module = load_module
    return initial


def compose(base: Path, output: Path, proof: Path, archive: Path | None = None):
    composer = configure()
    result = composer.compose(base, output, proof, archive)
    manifest_path = proof.resolve()/"manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["author_geometry_overlay_chain"] = {
        "pass": 22,
        "prior_composer_path": Path(previous.__file__).relative_to(initial.REPO).as_posix(),
        "prior_composer_git_blob_sha1": PREVIOUS_COMPOSER_GIT_BLOB,
        "overlay_path": Path(details.__file__).relative_to(initial.REPO).as_posix(),
        "overlay_git_blob_sha1": DETAILS_GIT_BLOB,
        "overlay_profiles": sorted(ENHANCERS),
        "source_profile_manifest_sha256": previous.PROFILE_SHA256,
        "author_loot_registry_sha256": previous.REGISTRY_SHA256,
        "meaning": "historical source_blob_sha1 fields remain exact original inputs; pass22 geometry is applied by the separately pinned overlay above",
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-registry", action="store_true")
    for name in ("base", "output", "proof"):
        parser.add_argument(name, type=Path, nargs="?")
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    configure()
    if args.check_registry:
        print("R16_QUALITY_PASS22_PINNED", len(ENHANCERS), "profiles preserved", flush=True)
        return
    require(all((args.base, args.output, args.proof)), "base/output/proof required")
    compose(args.base, args.output, args.proof, args.archive)


if __name__ == "__main__":
    main()
