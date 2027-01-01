"""Overlay one proven Java class on exact Stage680 adapter, preserve all other ZIP entries."""
import hashlib,runpy,zipfile,json,subprocess
from pathlib import Path
src=Path('stage682-input/plugins/PNX-Terra-1.0.0.jar')
out=Path('stage682-output/PNX-Terra-Stage682-SELECTIVE-TEST.jar')
helper=Path('recovery-r16/candidates/stage671-nexuz-hardware-kit/overlay-core.py')
assert subprocess.check_output(['git','hash-object',str(helper)],text=True).strip()=='9240e1c7774c8ad4fb0356d880361fd4427fea11'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(src.read_bytes())=='0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74'
assert sha(Path('stage682-input/powernukkitx.jar').read_bytes())=='4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569'
c='org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.class'
replacement=(Path('stage682-classes/candidate')/c).read_bytes()
out.parent.mkdir(exist_ok=True)
runpy.run_path(str(helper))['overlay'](src,out,{c:replacement})
with zipfile.ZipFile(src) as old,zipfile.ZipFile(out) as new:
    assert old.namelist()==new.namelist()
    assert {n for n in old.namelist() if old.read(n)!=new.read(n)}=={c}
    assert new.read(c)==replacement
    proof={'scope':'native Stage680 candidate, read-only log/placement shard materialization only; no WAL, digest, ACK, readiness, or core changes; not a release',
           'oldAdapterSHA256':sha(src.read_bytes()),'newAdapterSHA256':sha(out.read_bytes()),
           'oldClassSHA256':sha(old.read(c)),'newClassSHA256':sha(replacement),
           'changedOnly':c,'otherEntriesIdentical':len(old.namelist())-1,
           'flags':{'pnxterra.shard.selectiveGet':False,'pnxterra.shard.selectiveTrace':False},
           'runtimeAcceptance':False}
(out.parent/'stage682-overlay-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print('P121_STAGE682_NATIVE_OVERLAY',json.dumps(proof,sort_keys=True))
