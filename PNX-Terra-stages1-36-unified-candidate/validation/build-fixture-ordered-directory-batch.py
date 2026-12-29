#!/usr/bin/env python3
"""Unselected two-class ordered directory barrier experiment.
The canonical production source and its per-placement force policy are untouched.
"""
import argparse,hashlib,subprocess,tempfile,zipfile,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
SUB=HERE.parent.name
PKG='org/powernukkitx/terra/crosschunk/journal/'
SOURCES={'JournalShardedIndex':'a8914ae198ecbd1490d0bc9342874a3a9b27cbfe2922522514b1b9d47fd081ab','PlacementJournal':'94e65efa2b1c067b5bfa4a475327ae27eb2f58329d366e987e788198949dd306'}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser()
 for n in ('core','adapter','jdk','output'):p.add_argument(n,type=Path)
 a=p.parse_args()
 assert sha(a.core)=='84867ac7440a250ae897dc9115df08aae9d377b6910eecced937587dee46ed6a'
 assert sha(a.adapter)=='b04814c7db83bc9a5a44e70145c690de6b86716508242c9357d883fd81dc72f5'
 assert not a.output.exists()
 with tempfile.TemporaryDirectory() as t:
  t=Path(t);sources=[]
  for name,h in SOURCES.items():
   source=HERE.parent/'source'/PKG/(name+'.java');assert sha(source)==h
   dst=t/SUB/'source'/PKG/(name+'.java');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dst);sources.append(dst)
  subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'fixture-ordered-directory-batch.patch')],cwd=t,check=True)
  classes=t/'classes';classes.mkdir()
  subprocess.run([str(a.jdk.resolve()/'bin/javac'),'--release','21','-J-XX:ActiveProcessorCount=1','-proc:none','-Xlint:all,-try','-Werror','-cp',str(a.core.resolve())+':'+str(a.adapter.resolve()),'-d',str(classes),*map(str,sources)],check=True)
  overlay={f.relative_to(classes).as_posix():f for f in classes.rglob('*.class')}
  assert all(n.startswith(tuple(PKG+k for k in SOURCES)) for n in overlay)
  with zipfile.ZipFile(a.adapter) as base,zipfile.ZipFile(a.output,'x') as out:
   for i in base.infolist():out.writestr(i,overlay.pop(i.filename).read_bytes() if i.filename in overlay else base.read(i))
   for n,f in sorted(overlay.items()):
    i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;out.writestr(i,f.read_bytes())
  with zipfile.ZipFile(a.adapter) as base,zipfile.ZipFile(a.output) as out:
   delta={n for n in out.namelist() if n not in base.namelist() or out.read(n)!=base.read(n)}
   assert all(n.startswith(tuple(PKG+k for k in SOURCES)) for n in delta)
   print('ORDERED_DIRECTORY_EXPERIMENT',sha(a.output),'delta_classes',len(delta))
if __name__=='__main__':main()
