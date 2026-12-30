#!/usr/bin/env python3
"""Compose the six author-only high-detail upgrades over the frozen pass21 pack.

This does not change model profiles, biome routes, chest tables, or native
admission. It is an auditable geometry successor; native Terra checks remain a
separate gate owned by the integration workflow.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import compose_quality_cloudbarley_moonrift_sunring_author_overlay as previous
import compose_initial_author_overlay as initial
import quality_pass22_inhabited_details as details

PREVIOUS_COMPOSER_GIT_BLOB = "4db5d76275bf3fee9e85e0bdf7381bb06f663975"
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
    return composer.compose(base, output, proof, archive)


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
