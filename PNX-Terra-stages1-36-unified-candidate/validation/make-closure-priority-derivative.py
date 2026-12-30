#!/usr/bin/env python3
import hashlib,sys,pathlib,subprocess,shutil,zipfile
base,out,classes,jdk=map(pathlib.Path,sys.argv[1:]);assert not out.exists()
with base.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='5c0ac9cf66a955a516c1da882509e75e9895afc7947cf4f5485332096b7c2172'
root='org/powernukkitx/level/generator/ScopedViewReadinessPriority';names=(root+'.class',root+'$Snapshot.class');shutil.copyfile(base,out)
subprocess.run([str(jdk/'bin/jar'),'uf',str(out),*sum((['-C',str(classes),n] for n in names),[])],check=True)
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b:
 assert len(a.namelist())==len(set(a.namelist())) and set(a.namelist())==set(b.namelist()) and b.testzip() is None
 changed={n for n in a.namelist() if a.read(n)!=b.read(n)}
 assert changed==set(names),changed
 for n in names:assert b.read(n)==(classes/n).read_bytes()
with out.open('rb') as f:print(hashlib.file_digest(f,'sha256').hexdigest())
