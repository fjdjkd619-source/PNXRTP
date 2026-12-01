#!/usr/bin/env python3
"""Extract and fingerprint Bedrock behavior-pack archives relevant to AI, spawning and villager trading."""
import bz2, gzip, hashlib, json, lzma, re, zipfile
from pathlib import Path

root=Path(__file__).resolve().parents[3]
archive=root/"reference/BDS/bedrock-server-1.26.66.1.zip"
out=root/"bds-audit"/"packs"
out.mkdir(parents=True,exist_ok=True)
prefixes=(
 "behavior_packs/vanilla/__brarchive/",
 "behavior_packs/experimental_villager_trade/__brarchive/",
 "behavior_packs/experimental_y_2026_drop_4/__brarchive/",
)
manifest_names={
 "behavior_packs/vanilla/manifest.json",
 "behavior_packs/experimental_villager_trade/manifest.json",
 "behavior_packs/experimental_y_2026_drop_4/manifest.json",
}
keywords=re.compile(rb"villager|trade|economy_trade|trade_table|profession|workstation|behavior|brain|goal|sensor|navigation|spawn|density|despawn|herd|gossip|resupply|merchant|poi",re.I)
def sha(b):return hashlib.sha256(b).hexdigest()
def printable(b):
 return [x.decode("utf-8","replace") for x in re.findall(rb"[\x20-\x7e]{5,}",b)]
def decompressors(data):
 methods=[]
 candidates=[]
 for name,fn in [
  ("zlib",lambda d:__import__("zlib").decompress(d)),
  ("gzip",gzip.decompress),("bz2",bz2.decompress),("lzma",lzma.decompress),
 ]:
  try:
   v=fn(data)
   if v and v!=data:candidates.append((name,v))
  except Exception:pass
 try:
  import lz4.frame
  v=lz4.frame.decompress(data)
  if v and v!=data:candidates.append(("lz4-frame",v))
 except Exception:pass
 try:
  import lz4.block
  v=lz4.block.decompress(data)
  if v and v!=data:candidates.append(("lz4-block",v))
 except Exception:pass
 try:
  import zstandard
  v=zstandard.ZstdDecompressor().decompress(data)
  if v and v!=data:candidates.append(("zstd",v))
 except Exception:pass
 return candidates
rows=[]
with zipfile.ZipFile(archive) as z:
 names=[n for n in z.namelist() if n in manifest_names or n.startswith(prefixes)]
 for name in names:
  info=z.getinfo(name)
  if info.is_dir() or info.file_size>5_000_000:continue
  data=z.read(name)
  dest=out/name
  dest.parent.mkdir(parents=True,exist_ok=True)
  dest.write_bytes(data)
  row={"path":name,"size":len(data),"sha256":sha(data),"first32":data[:32].hex(),"crc32":f"{info.CRC:08x}"}
  rows.append(row)
  if name.endswith(".brarchive"):
   strings=printable(data)
   matches=[s for s in strings if keywords.search(s.encode("utf-8","replace"))]
   (dest.with_suffix(dest.suffix+".strings.txt")).write_text("\n".join(strings)+"\n",encoding="utf-8")
   row["printable_strings"]=len(strings)
   row["topic_matches"]=len(matches)
   row["matches"]=matches[:300]
   decoded=decompressors(data)
   row["decompressions"]=[]
   for method,payload in decoded:
    row["decompressions"].append({"method":method,"size":len(payload),"sha256":sha(payload)})
    q=dest.with_suffix(dest.suffix+"."+method+".decompressed.bin")
    q.write_bytes(payload)
    ps=printable(payload)
    q.with_suffix(q.suffix+".strings.txt").write_text("\n".join(ps)+"\n",encoding="utf-8")
report=["# BDS behavior-pack binary inventory","",
        "Extracted from the exact committed BDS 1.26.66.1 ZIP. These are compiled pack data archives, not native executable code.",
        ""]
for r in rows:
 report.append("## "+r["path"])
 report.append("- Size: {} bytes; SHA-256: {}; ZIP CRC32: {}".format(r["size"],r["sha256"],r["crc32"]))
 report.append("- First 32 bytes: "+r["first32"])
 if "printable_strings" in r:
  report.append("- Printable strings: {}; AI/trading/spawn keyword matches: {}".format(r["printable_strings"],r["topic_matches"]))
  report.append("- Decompression attempts: "+(", ".join(x["method"]+" ("+str(x["size"])+" bytes)" for x in r["decompressions"]) if r["decompressions"] else "no standard codec succeeded"))
  for s in r["matches"]:report.append("  - "+s[:300])
 report.append("")
(out/"pack-inventory.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding="utf-8")
(out/"pack-analysis.md").write_text("\n".join(report)+"\n",encoding="utf-8")
print("Pack archive analysis complete:",len(rows),"files")
