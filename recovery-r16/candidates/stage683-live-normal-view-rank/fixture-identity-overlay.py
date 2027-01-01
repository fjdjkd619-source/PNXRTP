"""Fixture-only Stage378 identity overlay. Reject any other class changes.
Never write production-rank.jar or export the local fixture jar."""
import sys,pathlib,zipfile,hashlib
base,compiled,out,production=map(pathlib.Path,sys.argv[1:])
assert base.resolve()!=out.resolve()!=production.resolve() and base.resolve()!=production.resolve()
sha=lambda b:hashlib.sha256(b).hexdigest()
original_production=sha(production.read_bytes())
P='org/powernukkitx/'
p=P+'Player.class';s=P+'Server.class';h=P+'OfflinePlayerUuid.class'
changes={n.relative_to(compiled).as_posix():n.read_bytes() for n in compiled.rglob('*.class')}
assert set(changes)=={p,s,h},changes.keys()
with zipfile.ZipFile(base) as left,zipfile.ZipFile(out,'w') as right:
    assert h not in left.namelist()
    assert len(set(left.namelist()))==len(left.namelist())
    assert sha(left.read(p))=='5f774cb0e0d84a5efac930c6a80db70b7dac5befbcb6040ee33d93630ab621c8'
    assert sha(left.read(s))=='8fe96ae9141c2b6139c0a417d5b3af79aa4c6ab387c80b8462f000fec01efc3b'
    for e in left.infolist():right.writestr(e,changes[e.filename] if e.filename in (p,s) else left.read(e))
    right.writestr(h,changes[h],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b,zipfile.ZipFile(production) as c:
    l={n:sha(a.read(n)) for n in a.namelist()};r={n:sha(b.read(n)) for n in b.namelist()}
    assert set(r)-set(l)=={h} and set(l)<=set(r) and {n for n in l if l[n]!=r[n]}=={p,s}
    assert all(r[n]==sha(x) for n,x in changes.items())
    # All production rank helper bytes are retained exactly in the fixture.
    for n in c.namelist():
        if n.startswith('org/powernukkitx/level/generator/'):
            assert sha(c.read(n))==r[n],n
    assert h not in c.namelist()
    assert sha(c.read(p))==l[p] and sha(c.read(s))==l[s]
assert sha(production.read_bytes())==original_production
print('P121_STAGE683B_FIXTURE_IDENTITY_CLASS_DELTA changed=2 added=1 productionUntouched=true')
