import hashlib,json,pathlib,zipfile,sys
A,B,C=map(pathlib.Path,sys.argv[1:]);prefix='org/powernukkitx/terra/crosschunk/journal/'
expected={prefix+'JournalHeapBudget.class',prefix+'JournalControlScratch.class',prefix+'JournalControlScratch$Scratch.class'}
changes={p.relative_to(B).as_posix():p.read_bytes() for p in B.rglob('*.class')}
assert set(changes)==expected
h=lambda b:hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(A) as orig,zipfile.ZipFile(C,'w') as new:
    names=orig.namelist();assert len(names)==len(set(names))
    for e in orig.infolist():new.writestr(e,changes[e.filename] if e.filename in changes else orig.read(e))
    for n in sorted(set(changes)-set(names)):new.writestr(n,changes[n],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(A) as orig,zipfile.ZipFile(C) as new:
    assert new.testzip() is None
    names=set(orig.namelist());more=set(new.namelist())
    delta={n for n in names if orig.read(n)!=new.read(n)}
    assert delta=={prefix+'JournalHeapBudget.class'} and more-names==expected-delta and not names-more
    assert all(orig.read(n)==new.read(n) for n in names-delta)
    proof={'nativeOld':h(A.read_bytes()),'nativeNew':h(C.read_bytes()),'changed':sorted(delta),'added':sorted(more-names),'unchanged':len(names-delta),'productionAcceptance':False}
print('P121_STAGE713_EXACT_OVERLAY',json.dumps(proof))
pathlib.Path('build713/overlay-proof.json').write_text(json.dumps(proof,indent=2))
