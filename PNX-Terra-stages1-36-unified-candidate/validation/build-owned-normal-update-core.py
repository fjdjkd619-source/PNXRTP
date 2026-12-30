#!/usr/bin/env python3
"""Separate exact trace-Core fixture for owned direct normal updates.
Never activates a release artifact or modifies a source JAR.
"""
import argparse,hashlib,pathlib,subprocess,tempfile,zipfile
TRACE_SHA='4608c8f474ba4c3e17fac610d5701ca6f03be3dbb6aa7b2e13a0c33c1bbe155d'
LOMBOK_SHA='85477a4655ebb2c074a9099cfb749be454449fee564d4282610df1b85f7c508b'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('core','source','jdk','lombok','output'):p.add_argument(n,type=pathlib.Path)
    a=p.parse_args();core,source,jdk,lombok,out=(getattr(a,n).resolve() for n in ('core','source','jdk','lombok','output'))
    assert sha(core)==TRACE_SHA and sha(lombok)==LOMBOK_SHA and not out.exists()
    root=source/'src/main/java/org/powernukkitx/level'
    with tempfile.TemporaryDirectory(prefix='pnx-owned-normal-core-') as tmp:
        cl=pathlib.Path(tmp)
        subprocess.run([str(jdk/'bin/javac'),'--release','21','-cp',f'{core}:{lombok}','-processorpath',str(lombok),'-d',str(cl),
                        str(root/'Level.java'),str(root/'OwnedNormalUpdateBatch.java')],check=True)
        changed={f.relative_to(cl).as_posix():f.read_bytes() for f in cl.rglob('*.class')}
        assert len(changed)==13 and all(n.startswith(('org/powernukkitx/level/Level','org/powernukkitx/level/OwnedNormalUpdateBatch')) for n in changed)
        with zipfile.ZipFile(core) as old,zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as new:
            assert len(old.namelist())==len(set(old.namelist()))
            existing=set(old.namelist())
            for info in old.infolist():new.writestr(info,changed.get(info.filename,old.read(info.filename)))
            for n in sorted(set(changed)-existing):
                info=zipfile.ZipInfo(n,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;new.writestr(info,changed[n])
        with zipfile.ZipFile(core) as old,zipfile.ZipFile(out) as new:
            assert set(new.namelist())==set(old.namelist())|set(changed)
            assert all(old.read(n)==new.read(n) for n in old.namelist() if n not in changed)
            assert all(new.read(n)==value for n,value in changed.items())
    print('OWNED_NORMAL_UPDATE_TRACE_FIXTURE_ONLY',sha(out),'class family',len(changed))
if __name__=='__main__':main()
