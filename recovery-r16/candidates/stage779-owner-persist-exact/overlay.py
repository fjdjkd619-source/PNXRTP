import hashlib,sys,zipfile,pathlib,json
root,classes,out=map(pathlib.Path,sys.argv[1:])
sha=lambda x:hashlib.sha256(x).hexdigest()
P='org/powernukkitx/terra/crosschunk/finalize/'
changes={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class')}
replace={P+'ChunkFinalizationCoordinator.class',P+'PnxCrossChunkFinalizer.class'}
added={P+'OwnerPersistence779.class',P+'OwnerPersistence779$State.class',P+'OwnerPersistence779$Sample.class'}
assert set(changes)==replace|added
with zipfile.ZipFile(root) as a,zipfile.ZipFile(out,'w') as b:
    names=set(a.namelist());assert len(names)==len(a.namelist()) and a.testzip() is None
    assert set(changes)&names==replace
    for e in a.infolist():b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
    for n in sorted(added):b.writestr(n,changes[n],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(root) as a,zipfile.ZipFile(out) as b:
    names=set(a.namelist());assert {n for n in names if a.read(n)!=b.read(n)}==replace
    assert set(b.namelist())-names==added and b.testzip() is None
    report={'baselineReencodedZipSHA':sha(root.read_bytes()),'newZipSHA':sha(out.read_bytes()),'baselineEntries':len(names),'changed':{n:sha(changes[n]) for n in sorted(replace)},'added':{n:sha(changes[n]) for n in sorted(added)},'historicalStage776AdapterZipSHA':'fb7d384c9d706bdf960d8792aab78a67156c56085aac3c9205295f4b14170db4','nativeRun':False,'productionAcceptance':False}
print('P121_STAGE779_OVERLAY '+json.dumps(report,sort_keys=True))
