#!/usr/bin/env python3
"""Redact string literals and raw string values from Ghidra AI/trade outputs."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GHIDRA = ROOT / "bds-audit/ghidra"

def category(value):
    s = value.lower()
    if any(token in s for token in ("villager", "trade", "profession", "merchant")):
        return "villager-trade"
    if any(token in s for token in ("spawn", "population", "despawn", "herd")):
        return "spawn-population"
    if any(token in s for token in ("brain", "behavior", "behaviour", "goal", "navigation", "sensor", "poi", "memory")):
        return "mob-ai-navigation"
    return "other"

def main():
    summaries = []
    if not GHIDRA.is_dir():
        print("No Ghidra output directory.")
        return
    for folder in sorted(path for path in GHIDRA.iterdir() if path.is_dir()):
        xrefs = folder / "string-xrefs.tsv"
        if xrefs.is_file():
            rows = xrefs.read_text(encoding="utf-8", errors="replace").splitlines()
            safe_rows = ["function_entry\tfunction_name\tscore\tcategory"]
            for row in rows[1:]:
                cols = row.split("\t", 3)
                if len(cols) == 4:
                    safe_rows.append("\t".join(cols[:3] + [category(cols[3])]))
            (folder / "string-xrefs-sanitized.tsv").write_text(
                "\n".join(safe_rows) + "\n", encoding="utf-8"
            )
            summaries.append("{}: categorized_xrefs={}".format(folder.name, len(safe_rows)-1))
        decomp = folder / "relevant-decompilations.c"
        if decomp.is_file():
            text = decomp.read_text(encoding="utf-8", errors="replace")
            text = re.sub(r'"(?:\\.|[^"\\])*"', '"<string>"', text)
            lines = [
                line for line in text.splitlines()
                if not re.search(r'/(?:trading|items?)/|\.json\b|_trades\b', line, re.I)
            ]
            (folder / "relevant-decompilations-sanitized.c").write_text(
                "\n".join(lines) + "\n", encoding="utf-8"
            )
            summaries.append("{}: sanitized_decomp_lines={}".format(folder.name, len(lines)))
    (ROOT / "bds-audit/ghidra-sanitizer-summary.txt").write_text(
        "\n".join(summaries) + "\n", encoding="utf-8"
    )
    print("\n".join(summaries))

if __name__ == "__main__":
    main()
