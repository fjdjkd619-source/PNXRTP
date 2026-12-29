#!/usr/bin/env python3
"""One-class diagnostic overlay, exact bound V9 adapter and source only."""
import argparse,hashlib,subprocess,tempfile,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
NAME='org/powernukkitx/terra/crosschunk/finalize/ChunkFinalizationCoordinator'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('core','adapter','jdk','output'):p.add_argument(n,type=Path)
    a=p.parse_args();assert sha(a.core)=='4608c8f474ba4c3e17fac610d5701ca6f03be3dbb6aa7b2e13a0c33c1bbe155d'
    assert sha(a.adapter)=='8e9008ac4a625b54fd716b25fef44986401f90e8d7151a78b3c60db712b5c0f3'
    source=HERE.parent/'source'/(NAME+'.java');assert sha(source)=='e5a4731009d96cd40d9f65079909ab741501706e619130375309d1608d058719';assert not a.output.exists()
    with tempfile.TemporaryDirectory() as t:
        t=Path(t);classes=t/'classes';classes.mkdir();dst=t/(NAME+'.java');dst.parent.mkdir(parents=True);dst.write_bytes(source.read_bytes())
        subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'fixture-bound-after-east-ack.patch')],cwd=t,check=True)
        subprocess.run([str(a.jdk.resolve()/'bin/javac'),'--release','21','-J-XX:ActiveProcessorCount=1','-proc:none','-Xlint:all,-try','-Werror','-cp',str(a.core.resolve())+':'+str(a.adapter.resolve()),'-d',str(classes),str(dst)],check=True)
        delta={f.relative_to(classes).as_posix():f.read_bytes() for f in classes.rglob('*.class')}
        assert all(n==NAME+'.class' or n.startswith(NAME+'$') for n in delta)
        # Nested declarations are untouched; preserve their original bytecode/debug metadata.
        delta={NAME+'.class':delta[NAME+'.class']}
        with zipfile.ZipFile(a.adapter) as base,zipfile.ZipFile(a.output,'x') as out:
            for i in base.infolist():out.writestr(i,delta.pop(i.filename,base.read(i)))
            assert not delta,delta
        with zipfile.ZipFile(a.output) as out,zipfile.ZipFile(a.adapter) as base:
            assert out.testzip() is None and set(out.namelist())==set(base.namelist())
            changes={n for n in out.namelist() if out.read(n)!=base.read(n)}
            assert changes=={NAME+'.class'},changes
    print('BOUND_AFTER_EAST_ACK_OVERLAY',sha(a.output))
if __name__=='__main__':main()
