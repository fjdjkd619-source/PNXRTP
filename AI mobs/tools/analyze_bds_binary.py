#!/usr/bin/env python3
import hashlib,json,os,re,shutil,subprocess,zipfile
from pathlib import Path
root=Path(os.environ.get("GITHUB_WORKSPACE",".")).resolve()
arc=root/"reference/BDS/bedrock-server-1.26.66.1.zip"
out=root/"bds-audit"; ex=out/"extracted"; ex.mkdir(parents=True,exist_ok=True)
L=[]
def w(x=""):L.append(str(x))
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def run(a,t=180):
 try:
  r=subprocess.run(a,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=t);return r.returncode,r.stdout
 except Exception as e:return -1,str(e)
out.mkdir(exist_ok=True)
w("# BDS 1.26.66.1 — automated binary audit")
if not arc.is_file():w("ERROR: archive missing");(out/"BDS_BINARY_AUDIT_RESULTS.md").write_text("\n".join(L));raise SystemExit(2)
w("- ZIP size: {:,} bytes".format(arc.stat().st_size));w("- ZIP SHA-256: "+sha(arc));w("")
with zipfile.ZipFile(arc) as z:
 items=z.infolist();w("## ZIP inventory");w("- Entries: {}".format(len(items)));w("| Path | Size | CRC32 |");w("|---|---:|---|")
 for i in items:w("| {} | {:,} | {:08x} |".format(i.filename.replace("|","/"),i.file_size,i.CRC))
 bins=[i for i in items if not i.is_dir() and (Path(i.filename).name.lower() in ("bedrock_server.exe","bedrock_server") or Path(i.filename).suffix.lower() in (".exe",".dll",".so"))]
 pdbs=[i for i in items if not i.is_dir() and Path(i.filename).suffix.lower()==".pdb"]
 w("");w("- Executable/library candidates: {}".format(len(bins)));w("- Embedded PDB files: {}".format(len(pdbs)))
 for i in bins+pdbs:
  p=ex/Path(i.filename).name
  with z.open(i) as a,p.open("wb") as b:shutil.copyfileobj(a,b)
w("");w("## Executable metadata")
results=[]
for p in sorted(ex.iterdir()):
 if not p.is_file():continue
 head=p.read_bytes()[:4];fmt="PE" if head[:2]==b"MZ" else "ELF" if head==b"\x7fELF" else "other"
 d={"name":p.name,"size":p.stat().st_size,"sha256":sha(p),"format":fmt}
 w("### "+p.name);w("- Size: {:,}".format(d["size"]));w("- SHA-256: "+d["sha256"]);w("- Format: "+fmt)
 if fmt=="PE":
  try:
   import pefile
   pe=pefile.PE(str(p))
   d.update(machine=hex(pe.FILE_HEADER.Machine),timestamp=pe.FILE_HEADER.TimeDateStamp,image_base=hex(pe.OPTIONAL_HEADER.ImageBase),entry_rva=hex(pe.OPTIONAL_HEADER.AddressOfEntryPoint))
   w("- Machine: {}; timestamp: {}".format(d["machine"],d["timestamp"]));w("- Image base: {}; entry RVA: {}".format(d["image_base"],d["entry_rva"]))
   w("- Sections:")
   for s in pe.sections:w("  - {} RVA={} virtual={} raw={} entropy={:.3f}".format(s.Name.rstrip(b"\0").decode(errors="replace"),hex(s.VirtualAddress),s.Misc_VirtualSize,s.SizeOfRawData,s.get_entropy()))
   d["imports"]=[]
   for x in getattr(pe,"DIRECTORY_ENTRY_IMPORT",[]):
    names=[a.name.decode(errors="replace") if a.name else "ordinal:"+str(a.ordinal) for a in x.imports]
    d["imports"].append({"dll":x.dll.decode(errors="replace"),"symbols":names})
   w("- Imports:")
   for x in d["imports"]:w("  - {}: {}".format(x["dll"],len(x["symbols"])))
   d["rsds"]=[]
   for x in getattr(pe,"DIRECTORY_ENTRY_DEBUG",[]):
    cv=getattr(x,"entry",None)
    if cv and getattr(cv,"Signature",b"")==b"RSDS":
     name=getattr(cv,"PdbFileName",b"");name=name.decode(errors="replace") if isinstance(name,bytes) else str(name)
     r={"pdb":name,"guid":str(getattr(cv,"Guid",None)),"age":getattr(cv,"Age",None)}
     d["rsds"].append(r);w("- RSDS: {}; GUID={}; Age={}".format(name,r["guid"],r["age"]))
  except Exception as e:w("- PE parser error: "+str(e))
 elif fmt=="ELF":
  rc,s=run(["readelf","-h","-l","-S","-n","-d","-Ws","-p",".comment","-p",".gnu_debuglink",str(p)])
  (out/(p.name+".readelf.txt")).write_text(s,encoding="utf-8",errors="replace")
  rc,defined=run(["nm","-D","--defined-only",str(p)])
  rc2,undefined=run(["nm","-D","--undefined-only",str(p)])
  (out/(p.name+".dynamic-defined.txt")).write_text(defined,encoding="utf-8",errors="replace")
  (out/(p.name+".dynamic-undefined.txt")).write_text(undefined,encoding="utf-8",errors="replace")
  w("- ELF metadata saved; dynamic symbols: {} defined, {} undefined.".format(len(defined.splitlines()),len(undefined.splitlines())))
 results.append((p,d));w("")
w("## PDB files")
for p in ex.glob("*.pdb"):
 w("- {} size={} SHA256={}".format(p.name,p.stat().st_size,sha(p)))
 rc,s=run(["llvm-pdbutil","dump","-summary",str(p)])
 if rc==0:w(s[:10000])
for p,d in results:
 for r in d.get("rsds",[]):
  name=Path(r["pdb"].replace("\\","/")).name
  if not (ex/name).exists():
   guid=re.sub("[^0-9A-Fa-f]","",r["guid"]).upper()
   age=r["age"]
   w("- PDB symbol-server check: {} GUID={} Age={}".format(name,guid,age))
   if guid and age is not None:
    target=out/name;url="https://msdl.microsoft.com/download/symbols/{}/{}/{}".format(name,guid+format(int(age),"x"),name)
    rc,s=run(["curl","-fL","--max-time","30","-o",str(target),url],45)
    if rc==0 and target.exists() and target.stat().st_size:w("  - Candidate downloaded: size={} SHA256={}".format(target.stat().st_size,sha(target)))
    else:target.unlink(missing_ok=True);w("  - No matching PDB returned or request failed.")
w("");w("## Targeted strings")
rx=re.compile(r"villager|trade|recipe|profession|merchant|entity|mob|spawn|population|despawn|behavior|behaviour|goal|navigation|pathfind|sensor|schedule|workstation|bed|brain|tick|golem|breed|memory|inventory|actor",re.I)
for p,d in results:
 if d["format"] not in ("PE","ELF"):continue
 rc,s=run(["strings","-a","-n","5",str(p)],240);(out/(p.name+".strings.txt")).write_text(s,encoding="utf-8",errors="replace")
 hits=[x for x in s.splitlines() if rx.search(x) and "/" not in x and not x.lower().endswith(".json") and not x.lower().endswith("_trades")]
 w("### {}: {} strings, {} relevant matches".format(p.name,len(s.splitlines()),len(hits)))
 for x in hits[:1000]:w("- "+x[:260].replace("|","/"))
 w("- Full strings output is in the audit artifact.");w("")
w("## Disassembly")
for p,d in results:
 if d["format"] in ("PE","ELF"):
  if d["format"]=="ELF":
   _,hdr=run(["readelf","-h",str(p)])
   m=re.search(r"Entry point address:\s*(0x[0-9a-fA-F]+)",hdr)
   start=int(m.group(1),16) if m else 0
   stop=start+0x8000
   rc,s=run(["objdump","-d","-C","--no-show-raw-insn","--start-address="+hex(start),"--stop-address="+hex(stop),str(p)],120)
  else:
   rc,s=run(["objdump","-d","-C","--no-show-raw-insn",str(p)],300)
  (out/(p.name+".disasm.txt")).write_text(s,encoding="utf-8",errors="replace")
  w("- {}: GNU objdump disassembly captured ({} chars).".format(p.name,len(s)))
summary={"archive":{"size":arc.stat().st_size,"sha256":sha(arc)},"binaries":[x[1] for x in results]}
(out/"binary-summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
w("");w("## Limits");w("- Static metadata, strings and disassembly are leads, not proof of AI/trade semantics.")
w("- A PDB is valid only when its GUID and Age match the executable RSDS record.")
w("- Function decompilation and runtime behavior require Ghidra/IDA and controlled BDS tests.")
(out/"BDS_BINARY_AUDIT_RESULTS.md").write_text("\n".join(L)+"\n",encoding="utf-8")
print("BDS audit complete")
