from pathlib import Path
import hashlib,shutil,zipfile,json,io
s=Path(__file__).parent.resolve();p=s.parent;root=s/'payload';root.mkdir()
def sha(f):
 with f.open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
def derivative(base,out,changes):
 with zipfile.ZipFile(base) as a, zipfile.ZipFile(out,'x') as b:
  assert len(a.namelist())==len(set(a.namelist())) and set(changes)<=set(a.namelist());b.comment=a.comment
  for i in a.infolist():b.writestr(i,changes.get(i.filename,a.read(i)))
 with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b:
  assert b.testzip() is None and set(a.namelist())==set(b.namelist());actual={n for n in a.namelist() if a.read(n)!=b.read(n)};assert actual<=set(changes);assert all(b.read(n)==v for n,v in changes.items())
 return dict(base=sha(base),candidate=sha(out),changed=sorted(actual))
source,=p.glob('library-read-*/PNXRTP-Fantasy-R16-151-QUALITY32-WIDE-EARLY-FENCE-INITIAL-TEST.zip');assert sha(source)=='3a7faf2b70ae9fb0c2f27abb7954966d2e1d84b29d9e51b3018c811d4d5a924a'
with zipfile.ZipFile(source) as z:
 assert z.testzip() is None and len(z.namelist())==1975 and len(set(z.namelist()))==1975 and all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist());z.extractall(root)
checks={n:h for h,n in (l.split('  ',1) for l in (root/'SHA256SUMS').read_text().splitlines())};assert all(sha(root/n)==h for n,h in checks.items())
base=p/'stage264-terra-ancient-biome/core-candidate.jar';assert sha(base)=='ceb0ab5f8984dae07682ed8c8e9a82c32ba1996913ef9c726eeb7422908b8a0c'
cl=p/'stage254-true-anchor-priority/classes';names=('org/powernukkitx/level/generator/ScopedViewReadinessPriority.class','org/powernukkitx/level/generator/ScopedViewReadinessPriority$Snapshot.class');core=derivative(base,s/'core-candidate.jar',{n:(cl/n).read_bytes() for n in names})
base=p/'stage250-native-reservations/adapter-candidate.jar';assert sha(base)=='a385aee0020eb86023509182aea1ac07691ebeeb0649aecddcec2947c677a3d6'
n='org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.class';artifact=p/'pass121-final-art/p121-full-native-success.zip';assert sha(artifact)=='71927f61f11ff2f05cf5409a5a3634b570540326526381f91f02be965f4dfc13'
with zipfile.ZipFile(artifact) as z,zipfile.ZipFile(io.BytesIO(z.read('pass121-native/PNX-Terra-1.0.0.jar'))) as a:adapter=derivative(base,s/'adapter-candidate.jar',{n:a.read(n)})
for src,name in ((s/'core-candidate.jar','powernukkitx.jar'),(s/'adapter-candidate.jar','plugins/PNX-Terra-1.0.0.jar')):shutil.copyfile(src,root/name);checks[name]=sha(root/name)
with zipfile.ZipFile(s/'adapter-candidate.jar') as z:
 names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(names)==len(set(names))==37
 for n in names:
  dst=root/'plugins/PNX-Terra'/n;assert dst.is_file() and not dst.is_symlink();dst.write_bytes(z.read(n));checks['plugins/PNX-Terra/'+n]=sha(dst)
pack=root/'plugins/PNX-Terra/packs/OVERWORLD';prefix='plugins/PNX-Terra/packs/OVERWORLD/';src=p/'pass121-final-art/Fantasy-R16-Pass121-CANONICAL.zip';assert sha(src)=='a8f454836fc0d1e3fcacb78a8773559bf06e7cd6b0a4d74c3553c300c2b97873'
with zipfile.ZipFile(src) as z:
 assert z.testzip() is None and len(z.namelist())==1893 and set(z.namelist())=={f.relative_to(pack).as_posix() for f in pack.rglob('*') if f.is_file()};h=hashlib.sha256()
 for n in sorted(z.namelist()):
  b=z.read(n);d=hashlib.sha256(b).hexdigest();h.update(n.encode()+b'\0'+bytes.fromhex(d));(pack/n).write_bytes(b);checks[prefix+n]=d
 assert h.hexdigest()=='08801fd46d99a554dcaa07d09dfb874010b915490cbb566f66963675be84d6ed'
for name in ('R16SpawnWarmup.jar','ReadOnlyWarmupResumeProbe.jar','cloud-java-probe'):
 shutil.copy2(p/'technical-runtime-thin247'/name,s/name)
shutil.copytree(p/'technical-runtime-thin247'/'verify-classes',s/'verify-classes')
plugin='plugins/R16SpawnWarmup.jar';shutil.copyfile(s/'R16SpawnWarmup.jar',root/plugin);(root/'plugins/R16SpawnWarmup').mkdir();checks[plugin]=sha(root/plugin)
m=json.loads((root/'MANIFEST.json').read_text());m.update(status='diagnostic-not-ready',core=core['candidate'],adapter=adapter['candidate'],packTree=h.hexdigest(),technicalHead='Stage270 isolated clean-derived Stage264 core+Stage254 two priority classes, Stage250 adapter+P121 exact catalog; no clean combined build/host/client acceptance',testEvidence={'status':'Actual isolated combined fresh/cold pending; historical private kit evidence superseded.'});(root/'MANIFEST.json').write_text(json.dumps(m,indent=2)+'\n');checks['MANIFEST.json']=sha(root/'MANIFEST.json');(root/'SHA256SUMS').write_text(''.join(f'{v}  {n}\n' for n,v in sorted(checks.items())));assert all(sha(root/n)==v for n,v in checks.items()) and not (root/'worlds/world/db').exists() and not (root/'engine').exists()
(s/'delta.json').write_text(json.dumps(dict(core=core,adapter=adapter,packTree=m['packTree']),indent=2)+'\n');print('STAGE270_EXACT_INPUT',m['core'],m['adapter'],m['packTree'],len(checks),flush=True)
