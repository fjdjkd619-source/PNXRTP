#!/usr/bin/env python3
"""Build the exact receipt-bound immutable startup diagnostic from the pinned clean CI artifact.
No grouped WAL or native-derived replacement, no production deployment.
"""
import argparse,hashlib,subprocess,tempfile,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCES=('org/powernukkitx/terra/TerraGenerator','org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime','org/powernukkitx/terra/crosschunk/journal/PlacementJournal','org/powernukkitx/terra/crosschunk/identity/GenerationPolicyReceipt')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser()
    for n in ('core','adapter','jdk','lombok','output'):p.add_argument(n,type=Path)
    a=p.parse_args(); assert sha(a.core)=='84867ac7440a250ae897dc9115df08aae9d377b6910eecced937587dee46ed6a'
    assert sha(a.adapter)=='b04814c7db83bc9a5a44e70145c690de6b86716508242c9357d883fd81dc72f5'
    assert sha(a.lombok)=='85477a4655ebb2c074a9099cfb749be454449fee564d4282610df1b85f7c508b'
    assert not a.output.exists()
    with tempfile.TemporaryDirectory() as t:
        classes=Path(t);cp=':'.join(str(x.resolve()) for x in (a.core,a.adapter,a.lombok))
        subprocess.run([str(a.jdk.resolve()/'bin/javac'),'--release','21','-J-XX:ActiveProcessorCount=2','-Xlint:all,-try,-removal','-Werror','-cp',cp,'-processorpath',str(a.lombok.resolve()),'-d',str(classes),*[str(HERE.parent/'source'/(n+'.java')) for n in SOURCES]],check=True)
        overlay={f.relative_to(classes).as_posix():f.read_bytes() for f in classes.rglob('*.class')}
        assert all(any(n==p+'.class' or n.startswith(p+'$') for p in SOURCES) for n in overlay)
        with zipfile.ZipFile(a.adapter) as base,zipfile.ZipFile(a.output,'x') as out:
            for i in base.infolist():out.writestr(i,overlay.pop(i.filename,base.read(i)))
            assert not overlay,overlay
    with zipfile.ZipFile(a.output) as out:assert out.testzip() is None
    print('BOUND_IMMUTABLE_OVERLAY',sha(a.output))
if __name__=='__main__':main()
