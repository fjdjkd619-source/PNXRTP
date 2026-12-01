#!/usr/bin/env python3
"""Capture or verify reproducible provenance for the R16 Terra artifact set."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

EXPECTED = {
    "pnx": "c57499365737654eca32df008751ef6bca5af142",
    "terra": "016961c19c41c2501737599175937ae40699beb1",
    "adapter": "74318b4a1eae95322550f12d5eb8a76d92a93731",
    "config": "445848bc9f9f28fab1d760f01f9a552d93944681",
}

def git_head(path: Path) -> str:
    return subprocess.check_output(
        ["git", "-C", str(path), "rev-parse", "HEAD"], text=True
    ).strip()

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def files_under(root: Path, paths: list[str]) -> dict[str, str]:
    result = {}
    for relative in paths:
        path = root / relative
        if path.is_file():
            result[relative] = sha256(path)
        elif path.is_dir():
            for child in sorted(p for p in path.rglob("*") if p.is_file()):
                result[child.relative_to(root).as_posix()] = sha256(child)
    return result

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("capture", "verify"))
    ap.add_argument("--candidate", required=True, type=Path)
    ap.add_argument("--pnx", required=True, type=Path)
    ap.add_argument("--terra", required=True, type=Path)
    ap.add_argument("--adapter", required=True, type=Path)
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--artifacts", required=True, type=Path)
    ap.add_argument("--manifest", required=True, type=Path)
    ap.add_argument("--expected-candidate-head", required=True)
    args = ap.parse_args()

    repos = {
        "candidate": args.candidate, "pnx": args.pnx, "terra": args.terra,
        "adapter": args.adapter, "config": args.config,
    }
    for name, path in repos.items():
        if not (path / ".git").exists():
            raise SystemExit(f"{name} checkout has no .git metadata: {path}")
    if not args.artifacts.is_dir():
        raise SystemExit(f"artifact directory missing: {args.artifacts}")

    heads = {name: git_head(path) for name, path in repos.items()}
    for name, expected in EXPECTED.items():
        if heads[name] != expected:
            raise SystemExit(f"{name} HEAD mismatch: expected {expected}, got {heads[name]}")
    if heads["candidate"] != args.expected_candidate_head:
        raise SystemExit("candidate HEAD mismatch: expected " + args.expected_candidate_head + ", got " + heads["candidate"])

    source_files = files_under(args.candidate, [
        "PNX-Terra-stages1-36-unified-candidate/source",
        "PNX-Terra-stages1-36-unified-candidate/tools",
        "PNX-Terra-stages1-36-unified-candidate/validation/acceptance",
        "PNX-Terra-stages1-36-unified-candidate/apply-stages1-48.sh",
    ])
    overlay_files = {
        "pnx": files_under(args.pnx, ["src/main/java", "src/main/resources"]),
        "terra_build_configuration": files_under(args.terra, [
            "buildSrc/src/main/kotlin/DependencyConfig.kt",
            "buildSrc/build.gradle.kts",
        ]),
        "adapter": files_under(args.adapter, ["src/main/java", "src/main/resources"]),
    }
    configpack_files = files_under(args.config, [
        "pack.yml", "meta.yml", "customization.yml", "biomes",
        "features", "structures", "biome-distribution",
    ])
    jar_files = {
        p.relative_to(args.artifacts).as_posix(): sha256(p)
        for p in sorted(args.artifacts.rglob("*.jar")) if p.is_file()
    }
    artifact_metadata = files_under(args.artifacts, ["content-pack", "deployment", "acceptance"])
    artifact_metadata.pop("acceptance/provenance.json", None)
    required_jars = {
        "pnx/powernukkitx.jar",
        "adapter/PNX-Terra-1.0.0.jar",
    }
    if not required_jars.issubset(jar_files):
        raise SystemExit("artifact set is missing required JAR(s): " +
                         ", ".join(sorted(required_jars - set(jar_files))))
    manifest = {
        "format": "pnxrtp-terra-provenance-v1",
        "candidate_head": heads["candidate"],
        "upstream_heads": {k: heads[k] for k in EXPECTED},
        "source_sha256": source_files,
        "overlay_sha256": overlay_files,
        "configpack_sha256": configpack_files,
        "artifact_metadata_sha256": artifact_metadata,
        "jar_sha256": jar_files,
        "jar_count": len(jar_files),
    }
    if args.mode == "capture":
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                                 encoding="utf-8")
        print(json.dumps({"result": "CAPTURED", "source_files": len(source_files),
                          "jars": len(jar_files), "candidate_head": heads["candidate"]}))
        return

    if not args.manifest.is_file():
        raise SystemExit(f"provenance manifest missing: {args.manifest}")
    recorded = json.loads(args.manifest.read_text(encoding="utf-8"))
    if recorded != manifest:
        raise SystemExit("provenance manifest differs from current checkout/artifacts")
    print(json.dumps({"result": "PASS", "source_files": len(source_files),
                      "jars": len(jar_files), "candidate_head": heads["candidate"]}))

if __name__ == "__main__":
    main()
