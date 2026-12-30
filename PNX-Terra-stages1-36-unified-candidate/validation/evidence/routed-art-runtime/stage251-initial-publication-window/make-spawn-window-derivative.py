#!/usr/bin/env python3
import hashlib,sys,pathlib,subprocess,shutil,zipfile
base,out,classes,jdk=map(pathlib.Path,sys.argv[1:]);assert not out.exists()
with base.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='5c0ac9cf66a955a516c1da882509e75e9895afc7947cf4f5485332096b7c2172'
root='org/powernukkitx/level/PlayerChunkManager';names=tuple(sorted(q.relative_to(classes).as_posix() for q in (classes/'org/powernukkitx/level').glob('PlayerChunkManager*.class')));assert root+'.class' in names
# ZipFile copies exact uncompressed entry bytes; jar uf rewrites module-info.
with zipfile.ZipFile(base) as src,zipfile.ZipFile(out,'w') as dst:
 assert set(names)<=set(src.namelist())
 dst.comment=src.comment
 for i in src.infolist():dst.writestr(i,(classes/i.filename).read_bytes() if i.filename in names else src.read(i))
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b:
 assert len(a.namelist())==len(set(a.namelist())) and set(a.namelist())==set(b.namelist()) and b.testzip() is None
 changed={n for n in a.namelist() if a.read(n)!=b.read(n)}
 assert root+'.class' in changed and changed<=set(names),changed
 for n in names:assert b.read(n)==(classes/n).read_bytes()
with out.open('rb') as f:print(hashlib.file_digest(f,'sha256').hexdigest())
