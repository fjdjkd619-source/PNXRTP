import pathlib,zipfile,hashlib,copy,json
root=pathlib.Path('stage717-output');base=pathlib.Path('stage717-base/powernukkitx.jar');out=root/'fixture-core.jar'
sha=lambda b:hashlib.sha256(b).hexdigest()
originalSHA='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
assert sha(base.read_bytes())==originalSHA
entry='org/powernukkitx/level/format/leveldb/LevelDBChunkSerializer.class';pref='org/powernukkitx/level/format/leveldb/StableBlockEntityOrder717'
compiled=pathlib.Path('stage717-classes')
adds={p.relative_to(compiled).as_posix():p.read_bytes() for p in compiled.rglob('StableBlockEntityOrder717*.class')}
assert set(adds)=={pref+s+'.class' for s in ('','$Coord','$Slice','$Root','$Scanner')}
changed=(root/'LevelDBChunkSerializer.class').read_bytes()
with zipfile.ZipFile(base) as z,zipfile.ZipFile(out,'x') as w:
    old=set(z.namelist());assert len(old)==len(z.namelist())==44353 and not old&set(adds)
    assert sha(z.read(entry))=='fb3677c2a1a68ef4e099fc3391a0d9941c2254940d99a3dd204006db5c3f0004'
    for e in z.infolist():w.writestr(copy.copy(e),changed if e.filename==entry else z.read(e))
    for n,b in sorted(adds.items()):w.writestr(n,b,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(base) as z,zipfile.ZipFile(out) as w:
    assert set(w.namelist())-set(z.namelist())==set(adds) and not set(z.namelist())-set(w.namelist()) and w.testzip() is None
    assert {n for n in z.namelist() if sha(z.read(n))!=sha(w.read(n))}=={entry}
    assert sha(w.read(entry))==sha(changed) and all(sha(w.read(n))==sha(b) for n,b in adds.items())
assert sha(base.read_bytes())==originalSHA
p={'baseCore':originalSHA,'core':sha(out.read_bytes()),'changedClass':entry,'changedClassSHA':sha(changed),'addedHelperClasses':{n:sha(b) for n,b in adds.items()},'unchangedEntries':44352,'productionAcceptance':False}
(root/'core-proof.json').write_text(json.dumps(p,indent=2)+'\n')
print('P121_STAGE717_CORE_OVERLAY',json.dumps(p,sort_keys=True))
