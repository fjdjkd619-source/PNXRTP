#!/usr/bin/env python3
"""Overlay only owner helper image in unchanged verified metrics JAR."""
import hashlib,zipfile,sys,json,pathlib
base,cls,out,proof=map(pathlib.Path,sys.argv[1:])
h=lambda x:hashlib.sha256(x).hexdigest()
P='org/powernukkitx/terra/probe/'
HELPER=P+'Stage763OwnerPhaseProbe.class'
MAIN=P+'R16NetworkReadinessProbe.class'
assert h(base.read_bytes())=='d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521'
body=cls.read_bytes()
assert body[:4]==b'\xca\xfe\xba\xbe' and body[6:8]==b'\x00E'
def build(path):
 with zipfile.ZipFile(base) as a,zipfile.ZipFile(path,'x') as b:
  assert a.testzip() is None and len(a.namelist())==len(set(a.namelist()))==9
  assert h(a.read(HELPER))=='a9253b9c027758906e4f1cfbc511c90b83eb9f0acc0d1ac2ce97a4382b60dc53'
  assert h(a.read(MAIN))=='761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21'
  for info in a.infolist():b.writestr(info,body if info.filename==HELPER else a.read(info.filename))
build(out);repeat=out.with_name(out.stem+'-repeat.jar');build(repeat);assert out.read_bytes()==repeat.read_bytes()
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b:
 assert a.namelist()==b.namelist() and b.testzip() is None
 diff=[n for n in a.namelist() if a.read(n)!=b.read(n)]
 assert diff==[HELPER] and b.read(HELPER)==body
 stable=('date_time','compress_type','create_system','create_version','external_attr','internal_attr','comment','extra')
 for n in a.namelist():
  if n!=HELPER:assert all(getattr(a.getinfo(n),k)==getattr(b.getinfo(n),k) for k in stable),(n,stable)
 report={'original':h(base.read_bytes()),'candidate':h(out.read_bytes()),'changed':diff,'unchanged':8,'helperSHA':h(body),'memberSHA':{n:h(b.read(n)) for n in b.namelist()},'deterministicRepeat':True,'stableMetadataCompared':list(stable),'coreOrAdapterOverlay':False,'nativeRun':False}
proof.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print('P121_STAGE775_METRICS_OVERLAY',json.dumps(report,sort_keys=True))
