#!/usr/bin/env python3
"""Fail-closed syntax and manifest validation for the R16 repository inputs."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import tomllib
import xml.etree.ElementTree as ET

import yaml
from yaml.constructor import ConstructorError


class UniqueKeyLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate explicit mapping keys."""


def construct_unique_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode, deep: bool = False):
    explicit_keys = []
    for key_node, _value_node in node.value:
        if key_node.tag == "tag:yaml.org,2002:merge":
            continue
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in explicit_keys
        except TypeError as exc:
            raise ConstructorError(
                "while constructing a mapping", node.start_mark,
                "found an unhashable mapping key", key_node.start_mark,
            ) from exc
        if duplicate:
            raise ConstructorError(
                "while constructing a mapping", node.start_mark,
                f"found duplicate key {key!r}", key_node.start_mark,
            )
        explicit_keys.append(key)
    loader.flatten_mapping(node)
    return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_unique_mapping
)


def reject_duplicate_json_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def validate_yaml(paths: list[pathlib.Path]) -> int:
    for path in paths:
        with path.open("r", encoding="utf-8") as stream:
            list(yaml.load_all(stream, Loader=UniqueKeyLoader))
    return len(paths)


def validate_json(paths: list[pathlib.Path]) -> int:
    for path in paths:
        json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicate_json_pairs)
    return len(paths)


def validate_python(paths: list[pathlib.Path]) -> int:
    for path in paths:
        source = path.read_text(encoding="utf-8")
        compile(source, str(path), "exec")
    return len(paths)


def validate_manifest(candidate: pathlib.Path) -> dict:
    pack = candidate / "content-pack" / "fantasy"
    manifest_path = pack / "manifest.json"
    manifest = json.loads(
        manifest_path.read_text(encoding="utf-8"),
        object_pairs_hook=reject_duplicate_json_pairs,
    )

    features = manifest.get("features")
    structures = manifest.get("structures")
    biomes = manifest.get("biomes")
    if not isinstance(features, list) or len(features) != 150 or len(set(features)) != 150:
        raise ValueError("fantasy manifest must contain exactly 150 unique feature roots")
    if not isinstance(structures, list) or len(structures) != 150 or len(set(structures)) != 150:
        raise ValueError("fantasy manifest must contain exactly 150 unique structure scripts")
    if not isinstance(biomes, list) or len(biomes) != 15 or len(set(biomes)) != 15:
        raise ValueError("fantasy manifest must contain exactly 15 unique biome definitions")
    if manifest.get("version") != "0.9.49":
        raise ValueError(f"fantasy manifest version drift: expected 0.9.49, got {manifest.get('version')!r}")
    if manifest.get("terra_runtime") != "6.6.1":
        raise ValueError("fantasy manifest does not target Terra 6.6.1")
    if manifest.get("base_pack") != "PolyhedralDev/TerraOverworldConfig@445848bc9f9f28fab1d760f01f9a552d93944681":
        raise ValueError("fantasy manifest base ConfigPack pin does not match the pinned upstream revision")

    feature_dir = pack / "features" / "fantasy"
    for feature_id in features:
        if not isinstance(feature_id, str) or not re.fullmatch(r"FANTASY_[A-Z0-9_]+", feature_id):
            raise ValueError(f"invalid fantasy feature id: {feature_id!r}")
        file_name = feature_id.removeprefix("FANTASY_").lower() + ".yml"
        path = feature_dir / file_name
        if not path.is_file():
            raise ValueError(f"manifest feature {feature_id} has no file: {path}")
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
        if not isinstance(data, dict) or data.get("id") != feature_id:
            raise ValueError(f"feature file ID does not match manifest: {path}")

    structure_dir = pack / "structures" / "fantasy"
    for structure_id in structures:
        if not isinstance(structure_id, str) or not re.fullmatch(r"fantasy_[a-z0-9_]+", structure_id):
            raise ValueError(f"invalid fantasy structure id: {structure_id!r}")
        path = structure_dir / f"{structure_id}.tesf"
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"manifest structure script is missing or empty: {path}")

    biome_dir = pack / "biomes"
    biome_file_overrides = {
        "FANTASY_WHISPERING_PLAINS": "whispering_plains.yml",
        "FANTASY_WHISPERING_VALLEYS": "whispering_valleys.yml",
    }
    for biome_id in biomes:
        if not isinstance(biome_id, str) or not re.fullmatch(r"[A-Z0-9_]+", biome_id):
            raise ValueError(f"invalid fantasy biome id: {biome_id!r}")
        path = biome_dir / biome_file_overrides.get(biome_id, f"{biome_id.lower()}.yml")
        if not path.is_file():
            raise ValueError(f"manifest biome definition is missing: {path}")
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
        if not isinstance(data, dict) or data.get("id") != biome_id:
            raise ValueError(f"biome file ID does not match manifest: {path}")

    return {
        "version": manifest["version"],
        "features": len(features),
        "structures": len(structures),
        "biomes": len(biomes),
    }


def validate_referenced_patches(candidate: pathlib.Path) -> int:
    referenced: set[str] = set()
    for path in list(candidate.glob("apply-stages*.sh")) + [
        candidate / "content-pack" / "apply-fantasy-pack.sh"
    ]:
        source = path.read_text(encoding="utf-8")
        referenced.update(re.findall(r"(?:patches/|\$PATCH/|\$PATCH_DIR/)([A-Za-z0-9_.-]+\.patch)", source))
    missing = sorted(name for name in referenced if not (candidate / "patches" / name).is_file())
    if missing:
        raise ValueError("patch runners reference missing patch files: " + ", ".join(missing))
    return len(referenced)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=pathlib.Path, required=True)
    args = parser.parse_args()
    repo = args.repo_root.resolve()
    candidate = repo / "PNX-Terra-stages1-36-unified-candidate"
    if not candidate.is_dir():
        raise ValueError(f"candidate directory not found: {candidate}")

    yaml_paths = sorted(
        path for path in repo.rglob("*")
        if path.is_file() and path.suffix.lower() in {".yml", ".yaml"}
        and ".git" not in path.parts
    )
    json_paths = sorted(
        path for path in repo.rglob("*.json")
        if path.is_file() and ".git" not in path.parts
    )
    python_paths = sorted(
        path for path in repo.rglob("*.py")
        if path.is_file() and ".git" not in path.parts
    )
    toml_paths = sorted(
        path for path in repo.rglob("*.toml")
        if path.is_file() and ".git" not in path.parts
    )
    xml_paths = sorted(
        path for path in repo.rglob("*.xml")
        if path.is_file() and ".git" not in path.parts
    )

    yaml_count = validate_yaml(yaml_paths)
    json_count = validate_json(json_paths)
    python_count = validate_python(python_paths)
    for path in toml_paths:
        tomllib.loads(path.read_text(encoding="utf-8"))
    for path in xml_paths:
        ET.parse(path)

    manifest = validate_manifest(candidate)
    patch_count = validate_referenced_patches(candidate)

    print(
        "R16_INPUT_VALIDATION=PASS "
        f"yaml={yaml_count} json={json_count} python={python_count} "
        f"toml={len(toml_paths)} xml={len(xml_paths)} "
        f"runner_patch_refs={patch_count} "
        f"manifest={manifest['version']} "
        f"features={manifest['features']} structures={manifest['structures']} "
        f"biomes={manifest['biomes']}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"R16_INPUT_VALIDATION=FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
