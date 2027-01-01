"""Replace just one verified class and add a single private helper family on the exact Stage680 adapter."""
import hashlib,runpy,zipfile,json,subprocess
from pathlib import Path
src=Path('stage687-input/plugins/PNX-Terra-1.0.0.jar')
out=Path('stage687-output/PNX-Terra-Stage687-RAW-TEST.jar')
helper=Path('recovery-r16/candidates/stage671-nexuz-hardware-kit/overlay-core.py')
assert subprocess.check_output(['git','hash-object',str(helper)],text=True).strip()=='9240e1c7774c8ad4fb0356d880361fd4427fea11'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(src.read_bytes())=='0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74'
assert sha(Path('stage687-input/powernukkitx.jar').read_bytes())=='4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569'
p='org/powernukkitx/terra/crosschunk/finalize/'
c=p+'PnxDurableProjectionReadback.class'
new=[p+'StrictReadbackSection687.class',p+'StrictReadbackSection687$RawLayer.class']
delta={n:(Path('stage687-classes/candidate')/n).read_bytes() for n in [c]+new}
out.parent.mkdir(exist_ok=True)
runpy.run_path(str(helper))['overlay'](src,out,delta.copy())
with zipfile.ZipFile(src) as old,zipfile.ZipFile(out) as result:
    a=set(old.namelist());b=set(result.namelist())
    assert len(a)==len(old.namelist()) and len(b)==len(result.namelist())
    assert b-a==set(new) and not a-b
    assert {n for n in a if old.read(n)!=result.read(n)}=={c}
    assert all(result.read(n)==v for n,v in delta.items())
    proof={'scope':'native Stage680 raw verification only; canonical digest, strict original decoder/fallback, LevelDB save and ACK unchanged; not a release',
           'oldAdapterSHA256':sha(src.read_bytes()),'newAdapterSHA256':sha(out.read_bytes()),
           'oldClassSHA256':sha(old.read(c)),'newClassSHA256':sha(delta[c]),
           'changedOnly':c,'newHelpers':new,'otherEntriesIdentical':len(a)-1,
           'flags':{'pnxterra.readback.stage687':False,'pnxterra.readback.stage687.shadow':False,'pnxterra.readback.stage687.trace':False},
           'runtimeAcceptance':False}
(out.parent/'stage687-overlay-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print('P121_STAGE687_NATIVE_OVERLAY',json.dumps(proof,sort_keys=True))
