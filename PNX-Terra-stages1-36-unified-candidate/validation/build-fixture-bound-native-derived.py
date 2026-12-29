#!/usr/bin/env python3
"""Build a separate receipt-bound V9-derived diagnostic from the latest clean CI.
The current canonical receipt/lease implementations stay intact; the patch is
explicitly staged only here. No production source or deployment is changed.
"""
import argparse,hashlib,subprocess,tempfile,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
PKG='org/powernukkitx/terra/crosschunk/journal/'
SOURCES={PKG+'PlacementJournal.java':'b05f2694c3bf7139a09eca8725aa660b0d09dc5d4dbb7520eba42e734e471d94',PKG+'JournalShardedIndex.java':'a8914ae198ecbd1490d0bc9342874a3a9b27cbfe2922522514b1b9d47fd081ab',PKG+'JournalEventSpool.java':'1c532f8b4e782e963d6aa3c14a755c0485d8f2dd91619c1f5395644944bc1485',PKG+'FixtureGroupedLevelDbDerivedIndex.java':'58020d464a5a02cb31aa7b685640f1c5b93ae9131e8b0a06b578516aa8341716','org/powernukkitx/terra/TerraGenerator.java':'de4bf418cfa6518ad2286db146121bcaeea6de3803e5af01015829a741496be4'}
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('core','adapter','jdk','lombok','output'):p.add_argument(n,type=Path)
    a=p.parse_args(); assert (sha(a.core),sha(a.adapter)) in {
        ('84867ac7440a250ae897dc9115df08aae9d377b6910eecced937587dee46ed6a',
         '22057151c38b9722ed63171ec682a3cfaf308a7422a6b35d6469d095150da12d'),
        ('15a0cbc9a96d65a95ca6f907a3db85e2f5c63cfc246392cda0a24ce8a004532b',
         'c6eb8904a0e2198435e83f3f5c6e533b91e38df84ade52246b828fd5a8d3df33'),
        ('ee1af3f334e49b6ad5861e40af8fd3fbc3ff15a27811c92231c75fc80111bd81',
         'c6eb8904a0e2198435e83f3f5c6e533b91e38df84ade52246b828fd5a8d3df33'),
    }, 'unreviewed Core/adapter identity'
    assert sha(a.lombok)=='85477a4655ebb2c074a9099cfb749be454449fee564d4282610df1b85f7c508b'
    assert not a.output.exists()
    with tempfile.TemporaryDirectory() as t:
        t=Path(t);classes=t/'classes';classes.mkdir();src=[]
        for n,digest in SOURCES.items():
            source=HERE/Path(n).name if n.endswith('FixtureGroupedLevelDbDerivedIndex.java') else HERE.parent/'source'/n
            assert sha(source)==digest,n
            dest=t/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(source.read_bytes());src.append(str(dest))
        subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'fixture-bound-native-derived.patch')],cwd=t,check=True)
        cp=':'.join(str(x.resolve()) for x in (a.core,a.adapter,a.lombok))
        subprocess.run([str(a.jdk.resolve()/'bin/javac'),'--release','21','-J-XX:ActiveProcessorCount=2','-Xlint:all,-try,-removal','-Werror','-cp',cp,'-processorpath',str(a.lombok.resolve()),'-d',str(classes),*src],check=True)
        delta={f.relative_to(classes).as_posix():f.read_bytes() for f in classes.rglob('*.class')}
        allowed=tuple(n[:-5] for n in SOURCES)
        assert all(any(n==p+'.class' or n.startswith(p+'$') for p in allowed) for n in delta)
        with zipfile.ZipFile(a.adapter) as base,zipfile.ZipFile(a.output,'x') as out:
            for i in base.infolist():out.writestr(i,delta.pop(i.filename,base.read(i)))
            for n,data in sorted(delta.items()):
                i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;out.writestr(i,data)
        with zipfile.ZipFile(a.output) as out,zipfile.ZipFile(a.adapter) as base:
            assert out.testzip() is None
            assert set(base.namelist()) <= set(out.namelist())
            changes={n for n in out.namelist() if n not in base.namelist() or out.read(n)!=base.read(n)}
            assert all(any(n==p+'.class' or n.startswith(p+'$') for p in allowed) for n in changes)
    print('BOUND_NATIVE_DERIVED_OVERLAY',sha(a.output),'changedClasses',len(changes))
if __name__=='__main__':main()
