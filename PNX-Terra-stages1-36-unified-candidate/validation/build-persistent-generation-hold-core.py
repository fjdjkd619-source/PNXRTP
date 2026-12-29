#!/usr/bin/env python3
"""Build a narrow native hold diagnostic overlay from the exact clean ee2f0b2 Core.
No changes to production artifacts or worlds. Every unrelated JAR entry must
remain byte-identical.
"""
import argparse,hashlib,pathlib,subprocess,tempfile,zipfile
CORE='fb31257c6754ce837e4f287517490376318cb6bf50102f403b35ce3eca568c6c'
LOMBOK='85477a4655ebb2c074a9099cfb749be454449fee564d4282610df1b85f7c508b'
FAMILIES=('org/powernukkitx/level/Level','org/powernukkitx/level/format/Chunk',
          'org/powernukkitx/level/format/GenerationPublicationHold',
          'org/powernukkitx/level/format/leveldb/LevelDBProvider',
          'org/powernukkitx/level/format/leveldb/LevelDBStorage',
          'org/powernukkitx/level/generator/ChunkGenerationManager')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('core','source','jdk','lombok','output'):p.add_argument(n,type=pathlib.Path)
    a=p.parse_args();core,src,jdk,lombok,out=(getattr(a,n).resolve() for n in ('core','source','jdk','lombok','output'))
    assert sha(core)==CORE and sha(lombok)==LOMBOK and not out.exists()
    with tempfile.TemporaryDirectory(prefix='pnx-hold-core-') as tmp:
        cl=pathlib.Path(tmp)
        subprocess.run([str(jdk/'bin/javac'),'--release','25','-J-XX:ActiveProcessorCount=2','-cp',f'{core}:{lombok}','-processorpath',str(lombok),'-d',str(cl),*(str(src/'src/main/java'/(n+'.java')) for n in FAMILIES)],check=True)
        changed={f.relative_to(cl).as_posix():f.read_bytes() for f in cl.rglob('*.class')}
        assert all(any(n==p+'.class' or n.startswith(p+'$') for p in FAMILIES) for n in changed)
        with zipfile.ZipFile(core) as old,zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as new:
            existing=set(old.namelist());assert len(existing)==len(old.namelist())
            for info in old.infolist():new.writestr(info,changed.get(info.filename,old.read(info.filename)))
            for n in sorted(set(changed)-existing):
                info=zipfile.ZipInfo(n,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;new.writestr(info,changed[n])
        with zipfile.ZipFile(core) as old,zipfile.ZipFile(out) as new:
            assert set(new.namelist())==set(old.namelist())|set(changed)
            assert all(old.read(n)==new.read(n) for n in old.namelist() if n not in changed)
            assert all(new.read(n)==v for n,v in changed.items())
    print('PERSISTENT_GENERATION_HOLD_CORE',sha(out),'class family',len(changed))
if __name__=='__main__':main()
