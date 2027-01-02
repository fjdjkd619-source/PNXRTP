#!/usr/bin/env python3
"""Stage783 build-only exact entry overlay; no executable deployment package."""
import hashlib,sys,zipfile,pathlib,json
base,classes,out=map(pathlib.Path,sys.argv[1:])
h=lambda x:hashlib.sha256(x).hexdigest()
F='org/powernukkitx/terra/crosschunk/finalize/'
J='org/powernukkitx/terra/crosschunk/journal/'
replace={J+'PlacementJournal.class',F+'OwnerPersistence779.class'}
added={F+'JournalPhases783.class',F+'JournalPhases783$Acc.class'}
changes={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class')}
assert set(changes)==replace|added
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out,'w') as b:
    names=set(a.namelist());assert len(names)==len(a.namelist()) and a.testzip() is None
    assert len(names)==6343 and set(changes)&names==replace
    assert h(a.read(J+'PlacementJournal.class'))=='7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731'
    assert h(a.read(F+'OwnerPersistence779.class'))=='aadeb6c7365a174432a315484b204fd410743a48cf5ade547a14dae054b4328f'
    for e in a.infolist():b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
    for n in sorted(added):b.writestr(n,changes[n],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b:
    names=set(a.namelist());assert len(set(b.namelist()))==len(b.namelist()) and b.testzip() is None
    assert {n for n in names if a.read(n)!=b.read(n)}==replace
    assert set(b.namelist())-names==added and all(b.read(n)==v for n,v in changes.items())
    print(json.dumps({'baseSha':h(base.read_bytes()),'candidateSha':h(out.read_bytes()),'baseEntries':len(names),
        'changed':{n:h(changes[n]) for n in sorted(replace)},'added':{n:h(changes[n]) for n in sorted(added)},
        'nativeArmPath':False,'nativeRun':False,'productionAcceptance':False},sort_keys=True))
