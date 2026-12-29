#!/usr/bin/env python3
"""Build a separate native private-group storage diagnostic from CI52477270159."""
import argparse,hashlib,pathlib,subprocess,tempfile,zipfile
CORE='235aba80e99b6ba82cf951a0fccacb3d4e82b402b09be442dd8b5de1ba79ad93'
LOMBOK='85477a4655ebb2c074a9099cfb749be454449fee564d4282610df1b85f7c508b'
FAMILIES=('LevelDBStorage','LevelDBProvider','LevelChunkMetaDataDictionary','LevelDBChunkSerializer')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('core','source','jdk','lombok','output'):p.add_argument(n,type=pathlib.Path)
    a=p.parse_args();core,source,jdk,lombok,out=(getattr(a,n).resolve() for n in ('core','source','jdk','lombok','output'))
    assert sha(core)==CORE and sha(lombok)==LOMBOK and not out.exists()
    root=source/'src/main/java/org/powernukkitx/level/format/leveldb'
    with tempfile.TemporaryDirectory(prefix='pnx-private-group-') as tmp:
        cl=pathlib.Path(tmp)
        subprocess.run([str(jdk/'bin/javac'),'--release','21','-cp',f'{core}:{lombok}','-processorpath',str(lombok),'-d',str(cl),*(str(root/(name+'.java')) for name in FAMILIES)],check=True)
        changed={f.relative_to(cl).as_posix():f.read_bytes() for f in cl.rglob('*.class')}
        prefix='org/powernukkitx/level/format/leveldb/'
        assert all(n.startswith(prefix) and any(n[len(prefix):].split('$')[0].removesuffix('.class')==name for name in FAMILIES) for n in changed)
        with zipfile.ZipFile(core) as old,zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as new:
            assert len(old.namelist())==len(set(old.namelist()))
            existing=set(old.namelist())
            for info in old.infolist():new.writestr(info,changed.get(info.filename,old.read(info.filename)))
            for n in sorted(set(changed)-existing):
                info=zipfile.ZipInfo(n,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;new.writestr(info,changed[n])
        with zipfile.ZipFile(core) as old,zipfile.ZipFile(out) as new:
            assert set(new.namelist())==set(old.namelist())|set(changed)
            assert all(old.read(n)==new.read(n) for n in old.namelist() if n not in changed)
            assert all(new.read(n)==v for n,v in changed.items())
    print('PRIVATE_GROUP_STORAGE_DIAGNOSTIC',sha(out),'class family',len(changed))
if __name__=='__main__':main()
