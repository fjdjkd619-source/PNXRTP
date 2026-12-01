#!/usr/bin/env python3
"""Verify the generated OrigenBoundsCatalog inside the exact adapter JAR."""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

REQUIRED_FANTASY = {
    "fantasy_ancient_city",
    "fantasy_ancient_sanctuary",
    "fantasy_castle_keep",
    "fantasy_crystal_cluster",
    "fantasy_floating_island",
    "fantasy_homestead",
    "fantasy_lake",
    "fantasy_ruined_watchtower",
    "fantasy_underground_crypt",
    "fantasy_underground_hall",
    "fantasy_underground_catacombs",
    "fantasy_village",
    "fantasy_water_bridge",
}

PROBE = r"""
import java.lang.reflect.Method;
import java.util.Map;
public final class CatalogJarProbe {
  public static void main(String[] args) throws Exception {
    Class<?> catalog = Class.forName(
      "org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog");
    Method all = catalog.getMethod("allProfiles");
    Object value = all.invoke(null);
    if (!(value instanceof Map<?, ?> profiles))
      throw new IllegalStateException("allProfiles() did not return a Map");
    System.out.println("COUNT\t" + profiles.size());
    for (Object profile : profiles.values()) {
      Class<?> type = profile.getClass();
      String id = (String) type.getMethod("structureId").invoke(profile);
      String evidence = (String) type.getMethod("evidence").invoke(profile);
      System.out.println("PROFILE\t" + id + "\t" + evidence.replace('\t', ' '));
    }
  }
}
"""

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter-jar", required=True, type=Path)
    ap.add_argument("--inventory", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--minimum", type=int, default=228)
    args = ap.parse_args()

    for item in (args.adapter_jar, args.inventory):
        if not item.is_file() or item.stat().st_size == 0:
            raise SystemExit(f"missing/empty input: {item}")
    inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
    roots = set()
    for feature in inventory.get("features", []):
        ids = feature.get("structure_ids", [])
        if isinstance(ids, list):
            roots.update(x.strip().casefold() for x in ids if isinstance(x, str) and x.strip())
    if len(roots) < args.minimum:
        raise SystemExit(f"post-migration inventory has {len(roots)} roots; need {args.minimum}")
    missing_inventory = sorted(REQUIRED_FANTASY - roots)
    if missing_inventory:
        raise SystemExit("inventory missing fantasy roots: " + ", ".join(missing_inventory))

    with tempfile.TemporaryDirectory(prefix="terra-catalog-jar-") as tmp:
        tmp_path = Path(tmp)
        source = tmp_path / "CatalogJarProbe.java"
        source.write_text(PROBE, encoding="utf-8")
        subprocess.run(["javac", "-cp", str(args.adapter_jar), str(source)],
                       check=True, capture_output=True, text=True)
        run = subprocess.run(
            ["java", "-cp", f"{tmp}:{args.adapter_jar}", "CatalogJarProbe"],
            check=True, capture_output=True, text=True)
    profiles = {}
    count = None
    for line in run.stdout.splitlines():
        fields = line.split("\t", 2)
        if fields[0] == "COUNT":
            count = int(fields[1])
        elif fields[0] == "PROFILE" and len(fields) == 3:
            key = fields[1].casefold()
            if key in profiles:
                raise SystemExit(f"duplicate profile in JAR: {key}")
            profiles[key] = fields[2]
    if count is None or count != len(profiles):
        raise SystemExit("JAR catalog probe returned an inconsistent profile count")
    if count < args.minimum:
        raise SystemExit(f"JAR contains {count} profiles; need {args.minimum}")
    missing = sorted(roots - set(profiles))
    extra = sorted(set(profiles) - roots)
    if missing:
        raise SystemExit("JAR catalog omits inventory roots: " + ", ".join(missing[:30]))
    if extra:
        raise SystemExit("JAR catalog contains roots absent from post-migration inventory: " + ", ".join(extra[:30]))
    if count != len(roots):
        raise SystemExit(f"JAR profile count {count} does not match inventory root count {len(roots)}")
    non_static = sorted(
        root for root in REQUIRED_FANTASY
        if "generated static interval proof" not in profiles.get(root, "").casefold()
        or "runtime_bounded_fallback" in profiles.get(root, "").casefold()
    )
    if non_static:
        raise SystemExit("fantasy roots lack static interval proof: " + ", ".join(non_static))

    result = {
        "result": "PASS",
        "adapter_jar": str(args.adapter_jar.resolve()),
        "adapter_jar_sha256": __import__("hashlib").sha256(args.adapter_jar.read_bytes()).hexdigest(),
        "post_migration_inventory_roots": len(roots),
        "jar_profile_count": count,
        "fantasy_roots_required": sorted(REQUIRED_FANTASY),
        "fantasy_static_interval_proofs": 13,
        "placeholder_catalog_rejected": True,
        "profiles": sorted(profiles),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "profiles"}, sort_keys=True))

if __name__ == "__main__":
    main()
