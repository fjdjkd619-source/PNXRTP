"""Derive exact frozen Stage735 driver; only diagnostic flag and addon pins change."""
import hashlib,json,pathlib,sys
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
name='Terra-biome-provider-extrusion-1.0.0-BETA+016961c19-all.jar'
newsha='112e1e4b569ba473a673739c5e01aff893047398741d5eddc8c5944eebf18eec'
if sys.argv[1]=='--verify-tree':
    p,q=(pathlib.Path(x)/'plugins/PNX-Terra/addons' for x in sys.argv[2:4])
    proof=json.loads(pathlib.Path(sys.argv[4]).read_text())
    maps=lambda r:{str(f.relative_to(r)):sha(f) for f in r.rglob('*') if f.is_file()}
    a,b=maps(p),maps(q);assert set(a)==set(b)
    assert {k for k in a if a[k]!=b[k]}=={name}
    old={str(f.relative_to(p)):sha(f) for f in p.rglob('*.jar')};new={str(f.relative_to(q)):sha(f) for f in q.rglob('*.jar')}
    assert old==proof['oldFiles'] and new==proof['newFiles']
    sys.exit(0)
old,out=map(pathlib.Path,sys.argv[1:])
def gitblob(f):
    b=f.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
assert gitblob(old/'run.py')=='72e292510c33f50f7f8a6acc178da0b66497e42d'
assert gitblob(old/'fixture_config.py')=='befaa53cb1a9e20c76391e6935b03d6c0f88da69'
s=(old/'run.py').read_text()
def replace(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b)
replace("assert sha(ADDON)==ADAPTER_SHA and sha(ROOT/'powernukkitx.jar')==CORE_SHA",
        "assert sha(ADDON)==ADAPTER_SHA and sha(ROOT/'powernukkitx.jar')==CORE_SHA\nDIAG_ADDON=ROOT/'plugins/PNX-Terra/addons/"+name+"'\nassert sha(DIAG_ADDON)=='"+newsha+"'")
replace("'-Dpnxterra.fixture.computeWorkers=2','-jar'","'-Dpnxterra.fixture.computeWorkers=2','-Dpnxterra.stage744.rangeDiagnostic=true','-jar'")
replace("(E/'result.json').write_text(json.dumps(result,indent=2))",
        "assert sha(DIAG_ADDON)=='"+newsha+"'\nresult['diagnosticAddonSha']=sha(DIAG_ADDON)\n(E/'result.json').write_text(json.dumps(result,indent=2))")
assert hashlib.sha256(s.encode()).hexdigest()=='81f52cfa5145649aa591eddfe5a7ccbe55633f33c0629bb4b6b03c345b2453ae'
compile(s,'run.py','exec')
(out/'run.py').write_text(s)
(out/'fixture_config.py').write_bytes((old/'fixture_config.py').read_bytes())
