#!/usr/bin/env python3
"""Full 151-profile successor with provenance-pinned pass23 city geometry."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import compose_quality_pass22_inhabited_details as previous
import compose_initial_author_overlay as initial
import quality_pass23_city_extensions as details

PREVIOUS_COMPOSER_GIT_BLOB = "950e755c30e40fa2e62c83666ee0bc75d7ac0c7b"
DETAILS_GIT_BLOB = "a23176e32911ee404cd0368ee623e24c55f34ffa"
ENHANCERS = {
    "nimbus_hollow_flying_district": ("nimbus_hollow_flying_district", details.nimbus),
    "gloamvault_undercity": ("gloamvault_undercity", details.gloamvault),
}


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def configure():
    previous.configure()
    prior_blob = initial.git_blob_sha1(Path(previous.__file__).read_bytes())
    require(prior_blob == PREVIOUS_COMPOSER_GIT_BLOB, "pass22 composer pin drift")
    overlay_blob = initial.git_blob_sha1(Path(details.__file__).read_bytes())
    require(overlay_blob == DETAILS_GIT_BLOB, "pass23 geometry overlay pin drift")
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
    chain = manifest.get("author_geometry_overlay_chain", [])
    if isinstance(chain, dict):
        chain = [chain]
    chain.append({
        "pass": 23,
        "prior_composer_path": Path(previous.__file__).relative_to(initial.REPO).as_posix(),
        "prior_composer_git_blob_sha1": PREVIOUS_COMPOSER_GIT_BLOB,
        "overlay_path": Path(details.__file__).relative_to(initial.REPO).as_posix(),
        "overlay_git_blob_sha1": DETAILS_GIT_BLOB,
        "overlay_profiles": sorted(ENHANCERS),
        "source_profile_manifest_sha256": previous.previous.PROFILE_SHA256,
        "author_loot_registry_sha256": previous.previous.REGISTRY_SHA256,
        "meaning": "original source_blob_sha1 fields identify the immutable input modules; pass22 and pass23 geometry are applied by the separately pinned overlay chain",
    })
    manifest["author_geometry_overlay_chain"] = chain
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
        print("R16_QUALITY_PASS23_PINNED", len(ENHANCERS), "profiles preserved", flush=True)
        return
    require(all((args.base, args.output, args.proof)), "base/output/proof required")
    compose(args.base, args.output, args.proof, args.archive)


if __name__ == "__main__":
    main()
