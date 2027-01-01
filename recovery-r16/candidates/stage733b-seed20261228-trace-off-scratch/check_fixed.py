#!/usr/bin/env python3
"""Pin the exact green Stage725 artifacts; never rebuild or alter the adapter/addon."""
from pathlib import Path
import hashlib,io,json,sys,zipfile
p=Path(sys.argv[1]);out=Path(sys.argv[2]);seed=int(sys.argv[3])
pins={999:('64fc63761921128cd5e0932fb878fc722fd61a78c2092d934328017ca9ea3e33','35b8b2c9398adec25451dae7a685e17bbdba3c7f781ca03f79289a306cc3b21c',18430840040),
20261228:('554493fd19380d78ec69418e690cc0775444a9a99f7a3f3e2a22954e98a68574','490f66d7e44e65d355c4a7ad30b40878ef05bd010ddfe1679858e2dfb3d674d2',18430081291)}
assert seed==20261228,'exploratory subset excludes seed999'
zsha,proofsha,aid=pins[seed]
def sha(b):return hashlib.sha256(b).hexdigest()
raw=p.read_bytes();assert sha(raw)==zsha
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    assert z.testzip() is None
    proof=z.read('pair-evidence/stage725-paired-proof.json');assert sha(proof)==proofsha
    report=json.loads(proof)
    assert report['functionalPaired'] and not report['issues'] and not report['productionAcceptance']
    assert all(v['common']==12 and not v['mismatches'] for v in report['fixedEquivalence'].values())
    overlay=report['stage725ParentOverlay']
    assert overlay['newAdapter']=='4dc7f9f9a3a0391a61253dc6fc04cae5b85769432b5ebaa64291b228ee50491d' and overlay['unchangedNoiseAddon']=='e005aa8292ea7d1fa924494a0e236b842e5607cb0a59ba32fa0fd0676a3d6181'
    for arm in ('off','on'):
        assert report['arms'][arm]['driver']['seed']==seed
        for phase in ('fresh','cold'):
            rows=report['actualWitness'][arm][phase]
            assert rows['verifyMarkers']>0 and len(rows['workerTraceLowerBounds'])==2
            for v in rows['workerTraceLowerBounds'].values():
                assert v['eligible']==v['calls']>0 and v['unknown']==v['overflow']==0
                assert (v['used']==v['eligible'] and v['maxDepth']>=2) if arm=='on' else v['used']==0
    adapter=z.read('stage711-output/PNX-Terra-Stage725-CLOUD-TEST-ONLY.jar')
    prior=z.read('stage711-output/PNX-Terra-Stage711b-CLOUD-TEST-ONLY.jar')
    addon=z.read('stage711-output/Terra-config-noise-function-Stage711-TEST.jar')
    assert sha(adapter)==overlay['newAdapter'] and sha(prior)==overlay['sourceAdapter'] and sha(addon)==overlay['unchangedNoiseAddon']
    with zipfile.ZipFile(io.BytesIO(prior)) as a,zipfile.ZipFile(io.BytesIO(adapter)) as b:
        assert {n for n in a.namelist() if a.read(n)!=b.read(n)}==set(overlay['modifiedClasses'])=={'com/dfsek/paralithic/util/DynamicClassLoader.class'}
        assert set(b.namelist())-set(a.namelist())==set(overlay['newHelpers']) and len(overlay['newHelpers'])==5 and not set(a.namelist())-set(b.namelist())
        assert all(sha(b.read(n))==h for n,h in overlay['newHelpers'].items())
        cert='org/powernukkitx/terra/crosschunk/bounds/P121ReachCertificate.class'
        ch='org/powernukkitx/terra/crosschunk/bounds/Stage711bAddonIdentity.class'
        assert a.read(cert)==b.read(cert) and sha(b.read(cert))=='d5154135122e9f378215ebcf8d12d3c33165eee9ba4f1b03a66c269a4bf098af'
        assert a.read(ch)==b.read(ch) and sha(b.read(ch))==overlay['certificateHelper']
    (out/'725-adapter.jar').write_bytes(adapter);(out/'725-noise-addon.jar').write_bytes(addon)
    (out/'stage725-fixed-proof.json').write_bytes(proof)
    (out/'725-adapter-sha.txt').write_text(sha(adapter)+'\n')
    print('P121_STAGE733_EXACT_STAGE725 seed=%d artifact=%d zip=%s adapter=%s addon=%s' %(seed,aid,zsha,sha(adapter),sha(addon)))
