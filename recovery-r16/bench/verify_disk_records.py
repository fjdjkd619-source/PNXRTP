"""Read-only verification of copied, closed Bedrock LevelDB files; no service calls.

LevelDB log/table reader based on the project's existing bench ldb.py.
Comparison is exact bytes for version, persisted finalization, every subchunk,
and height/3D biome records, independent of transient Java object iteration order.
"""
from pathlib import Path
import collections
import hashlib
import json
import struct
import sys
import tarfile
import tempfile
import zlib

def varint(b, p):
    r = s = 0
    while True:
        c = b[p]; p += 1; r |= (c & 127) << s; s += 7
        if c < 128:
            return r, p

def log_records(b):
    out = b""; p = 0
    while p + 7 <= len(b):
        left = 32768 - p % 32768
        if left < 7:
            p += left; continue
        n, t = struct.unpack_from("<HB", b, p + 4)
        if t == 0:
            p += left; continue
        if p + 7 + n > len(b):
            break
        d = b[p+7:p+7+n]; p += 7 + n
        if t == 1: yield d
        elif t == 2: out = d
        elif t == 3: out += d
        elif t == 4: yield out + d
        else: raise ValueError(f"Unexpected log record type {t}")

def batch(r):
    seq, n = struct.unpack_from("<QI", r); p = 12
    for i in range(n):
        t = r[p]; size, p = varint(r, p+1); key = r[p:p+size]; p += size
        v = None
        if t:
            size, p = varint(r, p); v = r[p:p+size]; p += size
        yield key, seq+i, v

def block(b, offset, size):
    d = b[offset:offset+size]; compression = b[offset+size]
    if compression == 2: d = zlib.decompress(d)
    elif compression == 4: d = zlib.decompress(d, -15)
    elif compression: raise ValueError(f"Unsupported compression {compression}")
    end = len(d) - 4 - 4 * struct.unpack("<I", d[-4:])[0]; p = 0; key = b""
    while p < end:
        shared, p = varint(d, p); unshared, p = varint(d, p); n, p = varint(d, p)
        key = key[:shared] + d[p:p+unshared]; p += unshared
        yield key, d[p:p+n]; p += n

def table(b):
    footer = b[-48:]; _, p = varint(footer, 0); _, p = varint(footer, p)
    offset, p = varint(footer, p); size, p = varint(footer, p)
    for _, handle in block(b, offset, size):
        offset, p = varint(handle, 0); size, p = varint(handle, p)
        for key, value in block(b, offset, size):
            suffix = struct.unpack("<Q", key[-8:])[0]
            yield key[:-8], suffix >> 8, (value if suffix & 255 else None)

def load(directory):
    best = {}
    for path in sorted(Path(directory).iterdir()):
        if path.suffix not in {".log", ".ldb", ".sst"}: continue
        b = path.read_bytes()
        records = (entry for r in log_records(b) for entry in batch(r)) if path.suffix == ".log" else table(b)
        for key, seq, value in records:
            if key not in best or seq > best[key][0]: best[key] = (seq, value)
    return {key: value for key, (_, value) in best.items() if value is not None}

def relevant(key, x, z):
    return (len(key) in {9, 10} and key[:8] == struct.pack("<ii", x, z)
            and key[8] in {0x2b, 0x2c, 0x2f, 0x36, 0x76})

def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace/bench-results")
    with tempfile.TemporaryDirectory() as tmp:
        datasets = []
        for i, name in enumerate(["world-after-first-stop.tar.gz", "world-after-restart.tar.gz"]):
            dest = Path(tmp) / str(i)
            with tarfile.open(root / name) as tf:
                tf.extractall(dest, filter="data")
            datasets.append(load(dest / "world/db"))
        a, b = datasets
    rows = []
    for x in range(-1, 2):
        for z in range(-1, 2):
            aa = {k: v for k, v in a.items() if relevant(k, x, z)}
            bb = {k: v for k, v in b.items() if relevant(k, x, z)}
            assert aa and bb, f"No saved chunk {x},{z}"
            tags = collections.Counter(k[8] for k in aa)
            assert tags[0x2f] > 0 and tags[0x2b] == 1 and tags[0x36] == 1, tags
            identical = aa == bb
            changed = [k.hex() for k in aa.keys() | bb.keys() if aa.get(k) != bb.get(k)]
            finalized = struct.unpack("<i", aa[struct.pack("<iiB", x, z, 0x36)])[0]
            # ChunkFinalizationState.DONE has persisted storage value 2.
            assert finalized == 2, f"Chunk {x},{z} is not durably DONE"
            rows.append({"x": x, "z": z, "records": len(aa), "subchunks": tags[0x2f],
                         "finalization_storage_value": finalized,
                         "byte_identical": identical, "changed_keys": changed})
    result = {"passed": all(r["byte_identical"] for r in rows), "chunks": rows,
              "compared_tags_hex": ["2b", "2c", "2f", "36", "76"],
              "method": "Exact stored block subchunks, height+3D biome data, version and persisted finalization; two cleanly closed databases, no regenerated chunks.",
              "exclusions": "Entities, lighting, scheduled ticks, other extra-data tags. Table/log checksums are not revalidated by this lightweight reader."}
    (root / "disk-record-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    assert result["passed"], "Stored chunk records changed"

if __name__ == "__main__":
    main()
