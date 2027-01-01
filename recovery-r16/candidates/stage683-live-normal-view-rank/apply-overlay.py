"""Exact Stage680-only rank delta. No fixture classes or auth in output."""
import sys,pathlib,zipfile,hashlib,json
base,compiled,out=map(pathlib.Path,sys.argv[1:])
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(base.read_bytes())=='4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569'
prefix='org/powernukkitx/level/generator/'
manager=prefix+'ChunkGenerationManager.class'
helper={prefix+'LiveNearHolePriority'+n+'.class' for n in ('','$Hole','$Selection')}
changes={p.relative_to(compiled).as_posix():p.read_bytes() for p in compiled.rglob('*.class')}
assert set(changes)=={manager}|helper,set(changes)
assert base.resolve()!=out.resolve()
with zipfile.ZipFile(base) as old,zipfile.ZipFile(out,'w') as new:
    assert len(set(old.namelist()))==len(old.namelist()) and not helper.intersection(old.namelist())
    assert sha(old.read(manager))=='af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35'
    for e in old.infolist():new.writestr(e,changes[manager] if e.filename==manager else old.read(e))
    for n in sorted(helper):new.writestr(n,changes[n],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b:
    left={n:sha(a.read(n)) for n in a.namelist()};right={n:sha(b.read(n)) for n in b.namelist()}
    assert set(right)-set(left)==helper and set(left)<=set(right) and {n for n in left if left[n]!=right[n]}=={manager}
    assert all(right[n]==sha(x) for n,x in changes.items())
    print('P121_STAGE683_EXACT_CORE',json.dumps({'changed':manager,'added':sorted(helper),'old':left[manager],'new':right[manager],'unchanged':len(left)-1,'coreSha':sha(out.read_bytes()),'runtimeAcceptance':False}))
