#!/usr/bin/env python3
"""Count MCB documents restored to JSON without listing individual file names."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INVENTORY = ROOT / "bds-audit/packs/pack-inventory.json"
EXTRACTED = ROOT / "bds-audit/packs/extracted"
OUT = ROOT / "bds-audit/mcb-restore-summary.txt"

def main():
    totals = {"mcb_documents": 0, "restored_json": 0, "still_binary": 0, "changed_non_json": 0, "missing": 0}
    if not INVENTORY.is_file():
        OUT.write_text("pack inventory missing; MCB restore count unavailable\n", encoding="utf-8")
        return
    data = json.loads(INVENTORY.read_text(encoding="utf-8"))
    for archive in data.get("archives", []):
        for entry in archive.get("entries", []):
            if not entry.get("mcb"):
                continue
            totals["mcb_documents"] += 1
            path = EXTRACTED / entry["output"]
            if not path.is_file():
                totals["missing"] += 1
                continue
            raw = path.read_bytes()
            if raw.startswith(b"\x7fMCB"):
                totals["still_binary"] += 1
                continue
            try:
                json.loads(raw.decode("utf-8-sig"))
                totals["restored_json"] += 1
            except Exception:
                totals["changed_non_json"] += 1
    lines = ["{}={}".format(k, v) for k, v in totals.items()]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
