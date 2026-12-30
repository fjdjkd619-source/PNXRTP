#!/usr/bin/env python3
"""Package only three changed project classes plus one bounded helper into a fresh private fixture JAR."""
import argparse,hashlib,json,re,subprocess,zipfile
from pathlib import Path
PREFIX=('org/powernukkitx/level/Level','org/powernukkitx/level/generator/ChunkGenerationManager','org/powernukkitx/level/generator/Generator');HELP='org/powernukkitx/level/generator/ViewRequestPriority.class';BASE='85b7aaaae54c35804ec39d04bd978e0f1eb95d8fefbfb6c61743aa2962bcf496'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dis(root,name):
 s=subprocess.check_output(['javap','-p','-s','-c','-classpath',str(root),name],text=True);return re.sub(r'#\d+', '#REF',s)
def run(a):
 old,bc,mc,out,j=[x.resolve() for x in (a.base,a.base_classes,a.modified_classes,a.new_jar,a.report)]
 if sha(old)!=BASE or out.exists() or j.exists():raise ValueError('wrong/reused output')
 changed={};equiv=[]
 with zipfile.ZipFile(old) as z,zipfile.ZipFile(out,'x') as x:
  names=z.namelist();assert len(names)==len(set(names))==44295 and HELP not in names
  for n in names:
   if any(n==k+'.class' or n.startswith(k+'$') and n.endswith('.class') for k in PREFIX):
    assert (bc/n).read_bytes()==z.read(n);new=(mc/n).read_bytes()
    if n==next((k+'.class' for k in PREFIX if n==k+'.class'),None):changed[n]=new;assert new!=z.read(n)
    elif new!=z.read(n):
     cname=n[:-6].replace('/','.');assert dis(old,cname)==dis(mc,cname),n;equiv.append(n)
  assert len(changed)==3
  for i in z.infolist():x.writestr(i,changed[i.filename] if i.filename in changed else z.read(i))
  i=zipfile.ZipInfo(HELP,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;x.writestr(i,(mc/HELP).read_bytes())
 with zipfile.ZipFile(out) as x,zipfile.ZipFile(old) as b:
  assert x.testzip() is None and len(x.namelist())==44296 and set(x.namelist())-set(b.namelist())=={HELP};assert {n for n in b.namelist() if b.read(n)!=x.read(n)}==set(changed)
 j.write_text(json.dumps({'base':BASE,'candidate':sha(out),'updated':{n:hashlib.sha256(v).hexdigest() for n,v in changed.items()},'added':{HELP:sha(mc/HELP)},'nestedBytecodeEquivalentCanonicalMembersRetained':equiv,'unchangedAllOtherJarMembers':44292,'members':44296},indent=2)+'\n');print(sha(out))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('base','base_classes','modified_classes','new_jar','report'):p.add_argument(n,type=Path)
 run(p.parse_args())
