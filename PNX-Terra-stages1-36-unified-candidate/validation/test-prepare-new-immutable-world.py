#!/usr/bin/env python3
"""Offline provisioner must reject pre-existing world data/lock/receipt and mismatched policy."""
import argparse,json,subprocess,tempfile
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--java',default='java');p.add_argument('--core',required=True,type=Path);p.add_argument('--adapter',required=True,type=Path)
a=p.parse_args()
main='org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld'
def invoke(root,mode='new-world-immutable-base-v1',seed='42'):
    return subprocess.run([a.java,'-cp',str(a.core.resolve())+':'+str(a.adapter.resolve()),main,mode,str(root),seed],capture_output=True,text=True,timeout=30)
with tempfile.TemporaryDirectory(prefix='immutable-provision-negative-') as tmp:
    root=Path(tmp).resolve()
    for name in ('db','stray','lock','receipt','seed','policy','mode','extra-world'):
        d=root/name;w=d/'worlds/world';w.mkdir(parents=True)
        preset={'pack':'overworld','structures':True,'generation-policy':'immutable-base-v1'}
        if name=='policy':preset['generation-policy']='legacy-mutable-v1'
        cfg={'format':'leveldb','enable':True,'generators':{'0':{'name':'terra','seed':42,'dimensionData':{'dimensionId':0,'minHeight':-64,'maxHeight':319},'preset':preset}}}
        (w/'config.json').write_text(json.dumps(cfg))
        (d/'engine').mkdir();(d/'engine/powernukkitx.jar').write_bytes(b'not-a-real-jar')
        terra=d/'plugins/PNX-Terra';terra.mkdir(parents=True);(d/'plugins/PNX-Terra-1.0.0.jar').write_bytes(b'not-a-real-adapter')
        before=None;expected='exact explicit versioned new-world config required'
        if name=='db':(w/'db').mkdir();expected='existing world data refused'
        elif name=='stray':(w/'untracked.dat').write_bytes(b'preserve');expected='existing world data refused'
        elif name=='lock':(d/'server.lock').write_bytes(b'preserve');expected='existing path refused'
        elif name=='receipt':(terra/'journal').mkdir();before=terra/'journal/existing.receipt';before.write_bytes(b'preserve');expected='existing path refused'
        elif name=='mode':expected='new-world-immutable-base-v1 canonical-server-root expected-seed'
        elif name=='extra-world':(d/'worlds/other-world').mkdir();expected='existing world data refused'
        r=invoke(d,'unknown' if name=='mode' else 'new-world-immutable-base-v1','43' if name=='seed' else '42')
        assert r.returncode!=0 and expected in r.stderr,(name,r.returncode,r.stdout,r.stderr)
        assert not list(d.rglob('*.wal')),name
        if before:assert before.read_bytes()==b'preserve'
        else:assert not (terra/'journal').exists(),name
        print('REFUSED',name,expected)
print('PREPARE_NEW_IMMUTABLE_WORLD_NEGATIVE_PASS 8/8')
