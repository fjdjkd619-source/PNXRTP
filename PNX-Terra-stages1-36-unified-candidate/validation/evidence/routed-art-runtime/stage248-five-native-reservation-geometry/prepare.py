from pathlib import Path
import zipfile,hashlib,shutil,json,os
s=Path(__file__).resolve().parent;p=s.parent;root=s/'payload';root.mkdir()
def sha(f):
 with f.open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
def derivative(base,out,classes):
 with zipfile.ZipFile(base) as a,zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED) as b:
  assert len(a.namelist())==len(set(a.namelist()));b.comment=a.comment
  for i in a.infolist():b.writestr(i,classes[i.filename] if i.filename in classes else a.read(i))
  for n,data in sorted(classes.items()):
   if n not in a.namelist():b.writestr(n,data)
 with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b:
  assert b.testzip() is None and set(a.namelist())<=set(b.namelist()) and len(b.namelist())==len(set(b.namelist()))
  changed=[n for n in b.namelist() if n not in a.namelist() or b.read(n)!=a.read(n)]
  assert set(changed)<=classes.keys() and all(b.read(n)==data for n,data in classes.items())
 return dict(base=sha(base),candidate=sha(out),changed=sorted(changed))
source,=p.glob('library-read-*/PNXRTP-Fantasy-R16-151-QUALITY32-WIDE-EARLY-FENCE-INITIAL-TEST.zip');assert sha(source)=='3a7faf2b70ae9fb0c2f27abb7954966d2e1d84b29d9e51b3018c811d4d5a924a'
with zipfile.ZipFile(source) as z:
 assert z.testzip() is None and len(z.namelist())==1975 and len(set(z.namelist()))==1975 and all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist());z.extractall(root)
checks={n:h for h,n in (l.split('  ',1) for l in (root/'SHA256SUMS').read_text().splitlines())};assert all(sha(root/n)==h for n,h in checks.items())
coreBase=p/'stage248-native-bounds-cache/fixture/powernukkitx.jar';assert sha(coreBase)=='49bec83acdae674aa97ada13c161a03ce29a8032ab9cf2059efa61043e479844';cl=p/'stage248-native-bounds-cache/classes';more={f.relative_to(cl).as_posix():f.read_bytes() for f in cl.rglob('NativeStructureReservations*.class')};c=derivative(coreBase,s/'core-candidate.jar',more);shutil.copyfile(s/'core-candidate.jar',root/'powernukkitx.jar');checks['powernukkitx.jar']=sha(root/'powernukkitx.jar')
base=p/'technical-runtime-pass40-natural-silversong/stage214-clean-adapter.jar';assert sha(base)=='8f69e106ce938591367834e97421cb72bf4aa448e7413425529411f4afebf043';classes={}
for d,prefixes in ((s/'classes',('PNXServerWorld',)),(p/'stage245-thin-placement-index/classes',('PlacementJournal','JournalEventSpool'))):
 for f in d.rglob('*.class'):
  if f.name.startswith(prefixes):classes[f.relative_to(d).as_posix()]=f.read_bytes()
a=derivative(base,s/'adapter-candidate.jar',classes);shutil.copyfile(s/'adapter-candidate.jar',root/'plugins/PNX-Terra-1.0.0.jar');checks['plugins/PNX-Terra-1.0.0.jar']=sha(root/'plugins/PNX-Terra-1.0.0.jar')
with zipfile.ZipFile(s/'adapter-candidate.jar') as z:
 names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(set(names))==len(names)==37
 for n in names:
  dest=root/'plugins/PNX-Terra'/n;assert dest.is_file() and not dest.is_symlink();dest.write_bytes(z.read(n));checks['plugins/PNX-Terra/'+n]=sha(dest)
pack=root/'plugins/PNX-Terra/packs/OVERWORLD';prefix='plugins/PNX-Terra/packs/OVERWORLD/'
with zipfile.ZipFile(p/'pass40-native/candidate.zip') as z:
 assert z.testzip() is None and len(z.namelist())==1893 and set(z.namelist())=={f.relative_to(pack).as_posix() for f in pack.rglob('*') if f.is_file()};h=hashlib.sha256()
 for n in sorted(z.namelist()):
  b=z.read(n);d=hashlib.sha256(b).hexdigest();h.update(n.encode()+b'\0'+bytes.fromhex(d));(pack/n).write_bytes(b);checks[prefix+n]=d
 assert h.hexdigest()=='c801fc8190eea8f995e1c153e8184e69b454eb36fbd82a573240810a2c4a53e9'
plugin=root/'plugins/R16SpawnWarmup.jar';shutil.copyfile(p/'technical-runtime-pass40-natural-silversong/R16NaturalSiteWarmup.jar',plugin);(root/'plugins/R16SpawnWarmup').mkdir();checks['plugins/R16SpawnWarmup.jar']=sha(plugin)
marker=root/'.pnxterra-natural-silversong';marker.write_text('Separate native Silversong natural distribution witness, broad native protection, fresh receipt only; seed20261228.\n');checks[marker.name]=sha(marker)
m=json.loads((root/'MANIFEST.json').read_text());m.update(status='diagnostic-not-ready',core=c['candidate'],adapter=a['candidate'],packTree='c801fc8190eea8f995e1c153e8184e69b454eb36fbd82a573240810a2c4a53e9',technicalHead='Stage250 exact clean-derived five native deterministic reservations and bounded caches, thin index, separate new world only');m['testEvidence']['latestCleanCiWide']='Pending combined exact candidate, not deployment';(root/'MANIFEST.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n');checks['MANIFEST.json']=sha(root/'MANIFEST.json');(root/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(checks.items())));assert all(sha(root/n)==h for n,h in checks.items()) and not (root/'worlds/world/db').exists()
(s/'delta.json').write_text(json.dumps(dict(core=c,adapter=a,packTree=m['packTree']),indent=2)+'\n');print('STAGE250_EXACT_INPUT',c['candidate'],a['candidate'],len(checks),flush=True)
shutil.copy2(p/'stage237-selective-placement/cloud-java-probe',s/'cloud-java-probe')
