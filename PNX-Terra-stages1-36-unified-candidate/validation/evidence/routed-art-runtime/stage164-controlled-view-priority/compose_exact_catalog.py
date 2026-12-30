"""Combine the actually executed stage164 core/adapter candidate with the one
exact independently native-verified content catalog. Verify every JAR entry;
no arbitrary jar patch; no clean CI claim."""
from pathlib import Path
import argparse,hashlib,zipfile,json
p=argparse.ArgumentParser(description=__doc__)
for n in ('baseline','candidate','catalog','result','output'):p.add_argument(n,type=Path)
a=p.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest()
fs=lambda p:sha(p.read_bytes())
cat='org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.class'
assert fs(a.baseline)=='cae4f4c66e05cadc5bf3b76be293f56e09789ee7e1fb3d0262299df695bbd76b'
assert fs(a.candidate)=='81d921a02ea47f871ce2ff525d2405ccd7edc27a53945e31861da98da9ffe34f'
result=json.loads(a.result.read_text())
assert fs(a.catalog)==result['catalogAdapterSHA256'] and result['authorCount']==151 and result['nativeSitePanelRequested']
assert result['tree'] in ('94763ca9a669baef56423694eba601411af384575b6015e0e4acb093b8b590e9','c782806b19d278dbf43c57df15d5ba074872e4ed5a0190b4de870c9ffed938a9')
def members(path):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  return {i.filename:sha(z.read(i)) for i in z.infolist()}
b,c,k=map(members,(a.baseline,a.candidate,a.catalog))
assert b.keys()==c.keys()==k.keys()
assert {n for n in b if b[n]!=k[n]}=={cat}
diff={n for n in b if b[n]!=c[n]}
assert len(diff)==17 and all(n.startswith(('org/powernukkitx/terra/TerraGenerator','org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler')) and n.endswith('.class') for n in diff)
assert cat not in diff
assert not a.output.exists()
with zipfile.ZipFile(a.candidate) as old,zipfile.ZipFile(a.catalog) as new,zipfile.ZipFile(a.output,'x') as out:
 for info in old.infolist():out.writestr(info,new.read(cat) if info.filename==cat else old.read(info))
m=members(a.output);assert m.keys()==c.keys() and {n for n in m if m[n]!=c[n]}=={cat} and m[cat]==k[cat]
assert {n for n in m if m[n]!=k[n]}==diff
print(json.dumps({'tree':result['tree'],'baseFrozenAdapter':fs(a.baseline),'verifiedCandidate3Adapter':fs(a.candidate),'verifiedContentCatalogAdapter':fs(a.catalog),'combinedAdapter':fs(a.output),'catalogOnlyChangeFromCandidate':cat,'candidateClassesFromVerifiedCandidate':sorted(diff),'scope':'incremental exact member combination, clean CI pending; own packaged fresh/cold must still pass'},indent=2))
