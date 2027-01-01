#!/usr/bin/env python3
"""Overlay only exact two class method candidates plus helper on local fixture.
The frozen production core and all unrelated local fixture class bytes stay exact.
"""
from pathlib import Path
import hashlib,sys,zipfile,json
production=Path(sys.argv[1]);fixture=Path(sys.argv[2]);classes=Path(sys.argv[3]);out=Path(sys.argv[4])
P='org/powernukkitx/level/PlayerChunkManager.class'
M='org/powernukkitx/level/generator/ChunkGenerationManager.class'
H='org/powernukkitx/level/ViewAcquisitionOrder707'
keep={P,M}
helpers={H+'.class',H+'$Witness.class'}
changes={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class')}
assert set(changes)==keep|helpers,changes.keys()
with zipfile.ZipFile(production) as a,zipfile.ZipFile(fixture) as b:
    assert all(a.read(n)==b.read(n) for n in keep)
    assert not (helpers&set(b.namelist()))
    with zipfile.ZipFile(out,'w') as c:
        for i in b.infolist():c.writestr(i,changes[i.filename] if i.filename in changes else b.read(i))
        for n in sorted(helpers):c.writestr(n,changes[n],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(fixture) as a,zipfile.ZipFile(out) as b:
    left=set(a.namelist());right=set(b.namelist())
    assert len(left)==len(a.namelist()) and len(right)==len(b.namelist())
    assert right-left==helpers and left<=right
    diff={n for n in left if a.read(n)!=b.read(n)}
    assert diff==keep,diff
    assert a.read('org/powernukkitx/level/ActorViewCleanup.class')==b.read('org/powernukkitx/level/ActorViewCleanup.class')
    assert a.read('org/powernukkitx/NexuzActorLifecycleTrace.class')==b.read('org/powernukkitx/NexuzActorLifecycleTrace.class')
    evidence={'changed':sorted(diff),'added':sorted(helpers),'allOtherEntriesIdentical':len(left)-len(diff),
              'exactClassSha':{n:hashlib.sha256(b.read(n)).hexdigest() for n in sorted(diff|helpers)},
              'productionAcceptance':False}
print('P121_STAGE707_FIXTURE_OVERLAY',json.dumps(evidence,sort_keys=True))
