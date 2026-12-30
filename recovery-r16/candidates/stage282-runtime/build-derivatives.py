from pathlib import Path
import zipfile,hashlib,json
s=Path(__file__).parent.resolve();p=s.parent;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def derivative(base,out,dirs,prefixes):
 changes={}
 for d,pref in zip(dirs,prefixes):
  for f in d.rglob('*.class'):
   if any(f.name==x+".class" or f.name.startswith(x+"$") for x in pref):changes[f.relative_to(d).as_posix()]=f.read_bytes()
 with zipfile.ZipFile(base) as a,zipfile.ZipFile(out,'x') as b:
  assert len(a.namelist())==len(set(a.namelist()));b.comment=a.comment
  for i in a.infolist():b.writestr(i,changes.get(i.filename,a.read(i)))
  for n,data in sorted(changes.items()):
   if n not in a.namelist():b.writestr(n,data)
 with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b:
  assert b.testzip() is None and len(b.namelist())==len(set(b.namelist()));actual={n for n in b.namelist() if n not in a.namelist() or b.read(n)!=a.read(n)};assert actual<=set(changes);assert all(b.read(n)==data for n,data in changes.items())
 return dict(base=sha(base),candidate=sha(out),changed=sorted(actual))
core=derivative(p/'stage270-final121-integrated/core-candidate.jar',s/'core-candidate.jar',[p/'stage267-native-reservation-mask/classes',p/'stage277-outpost-height/classes'],[('NativeStructureReservations',),('PillagerOutpostPopulator',)])
adapter=derivative(p/'stage270-final121-integrated/adapter-candidate.jar',s/'adapter-candidate.jar',[p/'stage281-architecture-priority/classes'],[('ArchitectureProjectionPriority','PlacementProjection')]);(s/'delta.json').write_text(json.dumps(dict(core=core,adapter=adapter),indent=2));print(core,adapter,flush=True)
