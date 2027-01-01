import pathlib,sys,zipfile,hashlib
old,root,out=map(pathlib.Path,sys.argv[1:])
changes={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*.class')}
P='org/powernukkitx/'
expected={P+'Server.class',P+'level/generator/ChunkGenerationManager.class',P+'level/generator/QueueOrder693.class',P+'level/generator/QueueOrder693$Order.class'}
assert set(changes)==expected
with zipfile.ZipFile(old) as a,zipfile.ZipFile(out,'w') as b:
    assert len(set(a.namelist()))==len(a.namelist())
    for e in a.infolist():b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
    for n in sorted(set(changes)-set(a.namelist())):b.writestr(n,changes[n],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(old) as a,zipfile.ZipFile(out) as b:
    diff={n for n in a.namelist() if a.read(n)!=b.read(n)}
    assert diff=={P+'Server.class',P+'level/generator/ChunkGenerationManager.class'}
    assert set(b.namelist())-set(a.namelist())==expected-diff and not set(a.namelist())-set(b.namelist())
print('P121_STAGE693_EXACT_CORE',hashlib.sha256(out.read_bytes()).hexdigest(),sorted(changes))
