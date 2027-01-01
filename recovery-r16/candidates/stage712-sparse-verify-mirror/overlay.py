import hashlib,sys,zipfile,pathlib,json
source,classes,out=map(pathlib.Path,sys.argv[1:])
sha=lambda x:hashlib.sha256(x).hexdigest()
P='org/powernukkitx/terra/crosschunk/bounds/'
changes={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class')}
assert set(changes)=={P+'P121SparseReach.class',P+'SparseVerifyMirror712.class',P+'SparseVerifyMirror712$Entry.class'}
with zipfile.ZipFile(source) as a,zipfile.ZipFile(out,'w') as b:
    names=set(a.namelist());assert len(names)==len(a.namelist())
    assert set(changes)&names=={P+'P121SparseReach.class'}
    for e in a.infolist():b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
    for n in sorted(set(changes)-names):b.writestr(n,changes[n],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(source) as a,zipfile.ZipFile(out) as b:
    names=set(a.namelist());assert {n for n in names if a.read(n)!=b.read(n)}=={P+'P121SparseReach.class'}
    assert set(b.namelist())-names==set(changes)-names and b.testzip() is None
print('P121_STAGE712_ADAPTER_OVERLAY '+json.dumps({'oldSHA':sha(source.read_bytes()),'newSHA':sha(out.read_bytes()),'changes':{n:sha(v) for n,v in changes.items()},'productionAcceptance':False}))
