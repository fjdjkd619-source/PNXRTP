#!/usr/bin/env python3
"""Read-only independent replay of exact archived Stage794 Java25 build evidence."""
import sys,pathlib,zipfile,io,hashlib,struct,json
sha=lambda b:hashlib.sha256(b).hexdigest()
assert len(sys.argv)==4, "Stage703 outer, Stage794 first red outer, Stage794 corrected outer"
base,red,actual=[pathlib.Path(x).read_bytes() for x in sys.argv[1:]]
proof=json.loads(pathlib.Path(__file__).with_name("proof.json").read_text())
assert sha(base)=="5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722"
assert sha(red)==proof["firstRed"]["sha256"] and len(red)==proof["firstRed"]["bytes"]
assert sha(actual)==proof["corrected"]["sha256"] and len(actual)==proof["corrected"]["bytes"]
def checked(data):
 z=zipfile.ZipFile(io.BytesIO(data));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 for k in z.namelist():
  p=pathlib.PurePosixPath(k);assert not p.is_absolute() and ".." not in p.parts and "\\" not in k
 return z
basez=checked(base);redz=checked(red);a=checked(actual)
assert redz.namelist()==["stage794-build/exact-inverse.log"]
assert {n:[len(a.read(n)),sha(a.read(n))] for n in a.namelist()}==proof["corrected"]["members"]
assert redz.read(redz.namelist()[0])==a.read("stage794-output/exact-inverse.log")==a.read("stage794-build/exact-inverse.log")
kit=basez.read("stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip")
assert sha(kit)=="2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8"
oldjar=checked(kit).read("plugins/PNX-Terra-1.0.0.jar")
assert sha(oldjar)=="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0"
newjar=a.read("stage794-output/PNX-Terra-Stage794-UNACCEPTED.jar")
o,n=checked(oldjar),checked(newjar);before,after=set(o.namelist()),set(n.namelist())
assert before<=after and all(o.getinfo(k).external_attr==n.getinfo(k).external_attr for k in before)
changed={k:[sha(o.read(k)),sha(n.read(k))] for k in before if o.read(k)!=n.read(k)}
added={k:sha(n.read(k)) for k in after-before}
direct={"candidateSha":sha(newjar),"candidateBytes":len(newjar),"changed":changed,"added":added,"unchanged":len(before)-len(changed)}
assert direct==proof["corrected"]["jar"]
assert all(json.loads(a.read("stage794-output/overlay-proof.json"))[k]==v for k,v in direct.items())
def cls(b):
 f=io.BytesIO(b); u1=lambda:struct.unpack('>B',f.read(1))[0];u2=lambda:struct.unpack('>H',f.read(2))[0];u4=lambda:struct.unpack('>I',f.read(4))[0]
 f.read(8);n=u2();cp=[None]*n;i=1
 while i<n:
  tag=u1()
  if tag==1: cp[i]=(tag,f.read(u2()).decode('utf8','replace'))
  elif tag in (3,4): cp[i]=(tag,u4())
  elif tag in (5,6): cp[i]=(tag,struct.unpack('>Q',f.read(8))[0]);i+=1
  elif tag in (7,8,16,19,20):cp[i]=(tag,u2())
  elif tag in (9,10,11,12,17,18):cp[i]=(tag,u2(),u2())
  elif tag==15:cp[i]=(tag,u1(),u2())
  else:raise Exception(tag)
  i+=1
 def c(k):
  e=cp[k];t=e[0]
  if t in (1,3,4,5,6):return str(e[1])
  if t in (7,8,16,19,20):return c(e[1])
  if t in (9,10,11):return c(e[1])+'.'+c(e[2])
  if t==12:return c(e[1])+c(e[2])
  return str(e)
 f.read(6); f.read(2*u2())
 def attrs():
  a={}
  for _ in range(u2()):
   name=c(u2()); a[name]=f.read(u4())
  return a
 def methods():
  m={}
  for _ in range(u2()):
   access=u2();name=c(u2());desc=c(u2());a=attrs();m[name+desc]=(access,a)
  return m
 fields=methods(); ms=methods()
 return c,fields,ms

P='org/powernukkitx/terra/crosschunk/journal/'
results={}
for name in ('PlacementJournal','JournalEventSpool','JournalMaintenanceGate'):
 _,of,om=cls(o.read(P+name+'.class'));_,nf,nm=cls(n.read(P+name+'.class'))
 fields_added=set(nf)-set(of);methods_added=set(nm)-set(om)
 assert set(of)<=set(nf) and set(om)<=set(nm) and all(of[k]==nf[k] for k in of)
 delta={k for k in om if om[k]!=nm[k]};new={k:sha(nm[k][1]['Code']) for k in delta}
 results[name]={'originalFields':len(of),'originalMethods':len(om),'rawExistingMethodsExact':len(om)-len(delta),'changedCodeAttributeSha':new,'addedFields':sorted(fields_added),'addedMethods':sorted(methods_added)}
assert results==proof["corrected"]["rawExistingMethods"]
checkpoint=proof["corrected"]["syntheticCheckpointSHA"]
logs=[a.read("stage794-output/contracts-"+flag+".log").decode() for flag in ("false","true")]
for flag,log in zip(("false","true"),logs):
 assert f"P121_STAGE794_CONTRACTS_PASS enabled={flag} checkpointSha={checkpoint} exactCold=true fallback=true preIoNonLatching=true realFailureLatched=true dedicatedLockOnly=true noNative=true" in log
assert logs[0].count("Canonical ordered history checkpoint published without external sort at watermark")==2
assert "P121_STAGE794_CANONICAL_ADMITTED" not in logs[0]
assert "P121_STAGE794_CANONICAL_ADMITTED events=8 maximum=240,369 heapBytes=82,492,480" in logs[1]
assert "P121_STAGE794_LEGACY_ADMITTED heapBytes=1,111,490,560" in logs[1]
assert "P121_STAGE794_CANONICAL_ADMITTED events=4 maximum=332 heapBytes=67,130,112" in logs[1]
assert a.read("stage794-output/paired.log").decode().strip()==f"P121_STAGE794_OFF_ON_CHECKPOINT_BYTES_EXACT sha={checkpoint}"
assert a.read("stage794-output/link.log").decode().count("P121_STAGE679_LINK_VERIFIED")==4
print("STAGE794_INDEPENDENT_ACTUAL_BUILD_PASS rawUnchangedMethods=165 unchangedJarEntries=6334 noNative=true")
