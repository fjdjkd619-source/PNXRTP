"""Only exact checked-ID PlacementDigest.class replaces frozen Stage703b adapter; preserve all entries."""
from pathlib import Path
import copy,hashlib,zipfile,json
p=Path('stage731-base/plugins/PNX-Terra-1.0.0.jar');q=Path('stage731-output/PNX-Terra-Stage731-TEST.jar')
entry='org/powernukkitx/terra/crosschunk/journal/PlacementDigest.class'
sha=lambda b:hashlib.sha256(b).hexdigest()
old='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
assert sha(p.read_bytes())==old
b=(Path('stage731-classes/candidate')/entry).read_bytes()
assert sha(b)=='2ee116054d0c80c474974c1885820ebd063cf628c922db73eddbd66d457f7066'
with zipfile.ZipFile(p) as original,zipfile.ZipFile(q,'x') as new:
    assert len(original.namelist())==len(set(original.namelist()))==6337
    assert sha(original.read(entry))=='4f21ad2d8f08af80f02275ef7eab3bb8fc59e51754918a687fb1d54ff6c6fe73'
    for e in original.infolist():new.writestr(copy.copy(e),b if e.filename==entry else original.read(e))
with zipfile.ZipFile(p) as original,zipfile.ZipFile(q) as new:
    assert original.namelist()==new.namelist() and new.testzip() is None
    assert {n for n in original.namelist() if original.read(n)!=new.read(n)}=={entry}
    assert new.read(entry)==b
    proof={'oldAdapter':old,'adapter':sha(q.read_bytes()),'changedEntry':entry,'oldClassSHA':sha(original.read(entry)),'newClassSHA':sha(b),'unchangedEntries':6336,'productionAcceptance':False}
assert sha(p.read_bytes())==old
Path('stage731-output/core-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print('P121_STAGE731_EXACT_OVERLAY',json.dumps(proof,sort_keys=True))
