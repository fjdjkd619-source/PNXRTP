#!/usr/bin/env python3
"""Extract BDS behavior-pack brarchive containers with bounds/path validation."""
import hashlib, json, shutil, struct, zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "reference/BDS/bedrock-server-1.26.66.1.zip"
OUT = ROOT / "bds-audit/packs"
RAW = OUT / "raw"
EXTRACTED = OUT / "extracted"
MAGIC = 0x267052A0B125277D
MCB_MAGIC = b"\x7fMCB"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def safe_name(name):
    p = PurePosixPath(name)
    return bool(name) and not p.is_absolute() and all(part not in ("", ".", "..") for part in p.parts)

def decode_archive(data, archive_name, pack_root):
    if len(data) < 16:
        raise ValueError("archive shorter than 16-byte header")
    magic, count, version = struct.unpack_from("<QII", data, 0)
    if magic != MAGIC:
        raise ValueError("unexpected brarchive magic: " + data[:8].hex())
    if version != 1:
        raise ValueError("unsupported brarchive version: {}".format(version))
    table_end = 16 + count * 256
    if table_end > len(data):
        raise ValueError("entry table exceeds archive length")
    parts = list(PurePosixPath(archive_name).parts)
    try:
        idx = parts.index("__brarchive")
    except ValueError:
        raise ValueError("archive path has no __brarchive segment")
    logical = PurePosixPath(*parts[:idx], *parts[idx + 1:]).with_suffix("")
    dest_dir = pack_root / Path(*logical.parts)
    records = []
    for i in range(count):
        off = 16 + i * 256
        name_len = data[off]
        if name_len > 247:
            raise ValueError("entry {} has invalid name length {}".format(i, name_len))
        name = data[off + 1:off + 1 + name_len].decode("utf-8", "strict")
        content_offset, content_len = struct.unpack_from("<II", data, off + 248)
        if not safe_name(name):
            raise ValueError("entry {} has unsafe path {!r}".format(i, name))
        start = table_end + content_offset
        end = start + content_len
        if start < table_end or end > len(data):
            raise ValueError("entry {} content range is outside archive".format(i))
        payload = data[start:end]
        target = dest_dir / Path(*PurePosixPath(name).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        if content_len:
            target.write_bytes(payload)
        records.append({
            "name": name, "size": content_len, "sha256": sha(payload),
            "empty_stub": content_len == 0, "mcb": payload.startswith(MCB_MAGIC),
            "output": str(target.relative_to(pack_root)).replace("\\", "/")
        })
    return {"count": count, "version": version, "entries": records}

def main():
    if not ARCHIVE.is_file():
        raise SystemExit("BDS ZIP missing: " + str(ARCHIVE))
    if OUT.exists():
        shutil.rmtree(OUT)
    RAW.mkdir(parents=True)
    EXTRACTED.mkdir(parents=True)
    inventory = []
    totals = {"archives": 0, "entries": 0, "empty_stubs": 0, "mcb": 0, "errors": 0, "loose_json": 0}
    with zipfile.ZipFile(ARCHIVE) as z:
        names = z.namelist()
        archive_names = [n for n in names if n.startswith("behavior_packs/") and "/__brarchive/" in n and n.endswith(".brarchive")]
        for name in archive_names:
            info = z.getinfo(name)
            data = z.read(name)
            raw_path = RAW / Path(*PurePosixPath(name).parts)
            raw_path.parent.mkdir(parents=True, exist_ok=True)
            raw_path.write_bytes(data)
            try:
                result = decode_archive(data, name, EXTRACTED / "behavior_packs")
                row = {
                    "path": name, "zip_size": info.file_size,
                    "zip_crc32": "{:08x}".format(info.CRC), "sha256": sha(data),
                    "header_magic": data[:8].hex(), "entry_count": result["count"],
                    "format_version": result["version"], "entries": result["entries"]
                }
                totals["archives"] += 1
                totals["entries"] += result["count"]
                totals["empty_stubs"] += sum(x["empty_stub"] for x in result["entries"])
                totals["mcb"] += sum(x["mcb"] for x in result["entries"])
            except Exception as e:
                row = {"path": name, "zip_size": info.file_size, "sha256": sha(data), "error": str(e)}
                totals["errors"] += 1
            inventory.append(row)
        for name in names:
            if not name.startswith("behavior_packs/") or "__brarchive" in name or not name.endswith(".json"):
                continue
            info = z.getinfo(name)
            if info.is_dir() or info.file_size > 5_000_000:
                continue
            payload = z.read(name)
            target = EXTRACTED / Path(*PurePosixPath(name).parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
            totals["loose_json"] += 1
    (OUT / "pack-inventory.json").write_text(json.dumps({"totals": totals, "archives": inventory}, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = [
        "# BDS 1.26.66.1 behavior-pack archive inventory", "",
        "Extracted from the exact committed BDS ZIP. All behavior-pack version layers are retained separately; they are not silently merged.", "",
        "| Metric | Count |", "|---|---:|",
        "| brarchive containers parsed | {} |".format(totals["archives"]),
        "| Entries | {} |".format(totals["entries"]),
        "| Zero-length stubs | {} |".format(totals["empty_stubs"]),
        "| MCB binary documents | {} |".format(totals["mcb"]),
        "| Loose JSON files | {} |".format(totals["loose_json"]),
        "| Archive parse errors | {} |".format(totals["errors"]), "",
        "Raw containers are under raw/. Decoded entry files are under extracted/behavior_packs/. MCB documents remain binary until exact-version schemas are generated.", "",
        "## Containers"
    ]
    for row in inventory:
        lines.append("- {} — {} bytes, {} entries{}".format(
            row["path"], row["zip_size"], row.get("entry_count", "?"),
            ", parse error: " + row["error"] if "error" in row else ""
        ))
    (OUT / "pack-analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(totals, ensure_ascii=False))

if __name__ == "__main__":
    main()
