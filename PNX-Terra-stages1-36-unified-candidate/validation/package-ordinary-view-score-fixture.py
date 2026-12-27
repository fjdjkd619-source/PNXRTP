#!/usr/bin/env python3
"""Package a local diagnostics-only scheduler build. Requires exact canonical binary/classes and separately compiled optional Core patch. Never changes the source JAR."""
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path
KEY='org/powernukkitx/level/generator/ChunkGenerationManager'
ORIGINAL='85b7aaaae54c35804ec39d04bd978e0f1eb95d8fefbfb6c61743aa2962bcf496'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(s):return hashlib.sha256(s).hexdigest()
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for name in ('canonical_core','canonical_classes','modified_classes','new_jar','new_report'):ap.add_argument(name,type=Path)
 a=ap.parse_args()
 if sha(a.canonical_core)!=ORIGINAL or a.new_jar.exists() or a.new_report.exists():raise ValueError('wrong or non-new destination')
 changed={}
 with zipfile.ZipFile(a.canonical_core) as src,zipfile.ZipFile(a.new_jar,'x') as out:
  names=src.namelist();assert len(names)==len(set(names))==44295
  mgr=[n for n in names if n.startswith(KEY) and n.endswith('.class')];assert len(mgr)==8
  for n in mgr:
   old=src.read(n);assert old==(a.canonical_classes/n).read_bytes();new=(a.modified_classes/n).read_bytes()
   if new!=old:changed[n]=[digest(old),digest(new)]
  assert KEY+'.class' in changed
  for z in src.infolist():out.writestr(z,(a.modified_classes/z.filename).read_bytes() if z.filename in changed else src.read(z))
 with zipfile.ZipFile(a.canonical_core) as aa,zipfile.ZipFile(a.new_jar) as bb:
  assert bb.testzip() is None and aa.namelist()==bb.namelist()
  assert {n for n in aa.namelist() if digest(aa.read(n))!=digest(bb.read(n))}==set(changed)
 checks={}
 for n in changed:
  if '$' not in n:continue
  name=n[:-6].replace('/','.'); disasm=lambda jar:subprocess.check_output(['javap','-c','-p','-classpath',str(jar),name])
  checks[n]=disasm(a.canonical_core)==disasm(a.new_jar);assert checks[n]
 doc={'originalJar':ORIGINAL,'fixtureJar':sha(a.new_jar),'totalEntries':len(names),'onlyDifferentMembers':changed,'innerDisassembliesEqualIgnoringSourceLineTables':checks}
 a.new_report.write_text(json.dumps(doc,indent=2)+'\n');print(doc['fixtureJar'])
if __name__=='__main__':main()
