#!/usr/bin/env python3
"""Stage778A artifact read-only exact archived payload/inverse proof; args Stage703 outer ZIP and Stage778A artifact ZIP."""
import hashlib,io,zipfile,struct,sys,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
class P:
 def __init__(self,b): self.b=b;self.i=0
 def take(self,n): a=self.b[self.i:self.i+n];self.i+=n;assert len(a)==n;return a
 def u(self,n=2): return int.from_bytes(self.take(n),'big')
 def attrs(self): return [(self.u(),self.take(self.u(4))) for _ in range(self.u())]
 def parse(self):
  assert self.u(4)==0xcafebabe
  minor,major=self.u(),self.u()
  n=self.u();cp=[None]*n;i=1
  while i<n:
   t=self.u(1)
   if t==1:v=self.take(self.u()).decode('utf-8','replace')
   elif t in (3,4):v=self.u(4)
   elif t in (5,6):v=self.u(8)
   elif t in (7,8,16,19,20):v=self.u()
   elif t in (9,10,11,12,17,18):v=(self.u(),self.u())
   elif t==15:v=(self.u(1),self.u())
   else:raise ValueError(t)
   cp[i]=(t,v);i+=2 if t in (5,6) else 1
  self.cp=cp
  self.access=self.u();self.name=self.ref(self.u());self.super=self.ref(self.u());self.take(self.u()*2)
  self.fields={}
  for _ in range(self.u()):
   ac,n,d=self.u(),self.u(),self.u();self.fields[self.ref(n)]=[ac,self.ref(d)];self.attrs()
  self.methods={}
  for _ in range(self.u()):
   ac,n,d=self.u(),self.u(),self.u();key=self.ref(n)+self.ref(d);attrs=self.attrs()
   m={'access':ac}
   codes=[x for k,x in attrs if self.ref(k)=='Code']
   if codes:
    assert len(codes)==1
    c=P(codes[0]);stack,local=c.u(),c.u();code=c.take(c.u(4));eh=[[c.u(),c.u(),c.u(),c.u()] for _ in range(c.u())]
    m.update({'ins':[[pc,op,arg.hex()] for pc,op,arg in ins(code)] ,'codeLen':len(code),'codeSHA':H(code),'stack':stack,'locals':local,'handlers':eh,'refs':[],'branches':[],'monitors':[]})
    for pc,op,arg in ins(code):
     if op in (18,19,20,178,179,180,181,182,183,184,185,186,187,189,192,193,197):
      q=int.from_bytes(arg[:1] if op==18 else arg[:2],'big');m['refs'].append([pc,op,self.ref(q)])
     if op in (194,195):m['monitors'].append([pc,op])
     if op in range(153,169) or op in (198,199,200,201):m['branches'].append([pc,op,pc+int.from_bytes(arg,'big',signed=True)])
   self.methods[key]=m
  self.attrs();assert self.i==len(self.b)
  return self
 def ref(self,i):
  if i==0:return ''
  t,v=self.cp[i]
  if t==1:return v
  if t in (7,8,16,19,20):return self.ref(v)
  if t==12:return self.ref(v[0])+':'+self.ref(v[1])
  if t in (9,10,11):return self.ref(v[0])+'.'+self.ref(v[1])
  if t in (17,18):return 'bootstrap#'+str(v[0])+':'+self.ref(v[1])
  if t==15:return 'handle#'+str(v[0])+':'+self.ref(v[1])
  return str(v)
def ins(b):
 i=0
 l1=set([16,18,21,22,23,24,25,54,55,56,57,58,169,188])
 l2=set([17,19,20,132,178,179,180,181,182,183,184,187,189,192,193,198,199])|set(range(153,169))
 while i<len(b):
  pc=i;op=b[i];i+=1
  if op in l1:n=1
  elif op in l2:n=2
  elif op in (185,186,200,201):n=4
  elif op==197:n=3
  elif op==196:n=5 if b[i]==132 else 3
  elif op in (170,171):
   p=(4-i%4)%4
   if op==170:
    low,high=struct.unpack_from('>ii',b,i+p+4);n=p+12+4*(high-low+1)
   else:
    pairs=struct.unpack_from('>i',b,i+p+4)[0];n=p+8+8*pairs
  else:n=0
  arg=b[i:i+n];assert len(arg)==n
  yield pc,op,arg;i+=n
 assert i==len(b)

import copy
parser=P
target={'org/powernukkitx/level/Level.class':{'doTick(I)V':('org/powernukkitx/scheduler/ServerScheduler.mainThreadHeartbeat:(I)V','stage778/HeartbeatProbe.ownerHeartbeat:(Lorg/powernukkitx/scheduler/ServerScheduler;ILorg/powernukkitx/level/Level;)V')},
'org/powernukkitx/scheduler/ServerScheduler.class':{'mainThreadHeartbeat(I)V':('org/powernukkitx/scheduler/AsyncTask.collectTask:()V','stage778/HeartbeatProbe.collect:(Lorg/powernukkitx/scheduler/ServerScheduler;)V'),'runTasks(I)V':('org/powernukkitx/scheduler/TaskHandler.run:(I)V','stage778/HeartbeatProbe.sync:(Lorg/powernukkitx/scheduler/TaskHandler;ILorg/powernukkitx/scheduler/ServerScheduler;)V')}}
def verify_class(original,patched,methods):
    a,b=parser(original).parse(),parser(patched).parse()
    assert a.name==b.name and a.super==b.super and a.fields==b.fields and a.methods.keys()==b.methods.keys()
    for name,x in a.methods.items():
        y=b.methods[name]
        assert x['access']==y['access']
        if name not in methods:
            assert x==y,(a.name,name,'unmodified method mismatch')
            continue
        oldref,newref=methods[name]
        assert sum(r[2]==oldref for r in x['refs'])==1
        assert sum(r[2]==newref for r in y['refs'])==1
        assert [r[2] for r in x['refs']]==[oldref if r[2]==newref else r[2] for r in y['refs']]
        newpc=next(r[0] for r in y['refs'] if r[2]==newref)
        oldpc=next(r[0] for r in x['refs'] if r[2]==oldref)
        yi=y['ins']; xi=x['ins']; index=next(i for i,r in enumerate(yi) if r[0]==newpc)
        assert yi[index-1][1:]==[42,''],(name,yi[index-1])
        reduced=yi[:index-1]+[[newpc,next(r[1] for r in xi if r[0]==oldpc),'']]+yi[index+1:]
        assert len(reduced)==len(xi) and [r[1] for r in reduced]==[r[1] for r in xi]
        # Map actual original instruction PCs to corresponding transformed instruction PCs;
        # original call anchor maps to new extra receiver to preserve branch/handler landing.
        remap={xrow[0]:yrow[0] for xrow,yrow in zip(xi,reduced)}
        remap[oldpc]=yi[index-1][0]; remap[x['codeLen']]=y['codeLen']
        assert [[remap[p],op,remap[t]] for p,op,t in x['branches']]==y['branches']
        assert [[remap[s],remap[e],remap[h],t] for s,e,h,t in x['handlers']]==y['handlers']
        assert [[remap[p],op] for p,op in x['monitors']]==y['monitors']
        # All existing non-branch operands are identical; only wrapper's CP operand changes.
        branchpcs={r[0] for r in x['branches']}
        for xr,yr in zip(xi,reduced):
            if xr[0]!=oldpc and xr[0] not in branchpcs:
                assert xr[2]==yr[2],(name,xr,yr)
        assert x['locals']==y['locals'] and y['stack']==x['stack']+1

raw=Path(sys.argv[1]).read_bytes()
assert H(raw)=='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'
outer=zipfile.ZipFile(io.BytesIO(raw));inner=outer.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')
assert H(inner)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
kit=zipfile.ZipFile(io.BytesIO(inner));core=kit.read('powernukkitx.jar')
assert H(core)=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
assert H(kit.read('plugins/PNX-Terra-1.0.0.jar'))=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
artifact=Path(sys.argv[2]).read_bytes()
assert H(artifact)=='02a22c138bcdcfaf94cd1a3285e40bbaca8be758028f8b07b2c42417494d9270'
az=zipfile.ZipFile(io.BytesIO(artifact));assert az.testzip() is None
proof=az.read('build-proof.json');assert H(proof)=='c5998307673afca73677e325e50b2f5d571789408bee3d1a4fc600220b5362ea'
p=json.loads(proof)
expected={**p['patchedClassSHA256'],**p['addedClasses']}
assert set(az.namelist())=={'build-proof.json'}|{'candidate-classes/'+n for n in expected}
payloads={n:az.read('candidate-classes/'+n) for n in expected}
assert all(H(payloads[n])==h for n,h in expected.items())
src=zipfile.ZipFile(io.BytesIO(core));names=src.namelist()
assert len(set(names))==len(names)
for n in target:verify_class(src.read(n),payloads[n],target[n])
for n,entry in p['asmClassPins'].items():
 b=src.read(n);assert H(b)==entry['sha256'] and int.from_bytes(b[6:8],'big')==entry['major']
additions=set(p['addedClasses']);assert not additions.intersection(names)
overlay=io.BytesIO()
with zipfile.ZipFile(overlay,'w') as dst:
 for info in src.infolist():dst.writestr(copy.copy(info),payloads.get(info.filename,src.read(info.filename)))
 # Actual CI addition order preserved from proof dict
 for n in p['addedClasses']:dst.writestr(n,payloads[n])
 dst.comment=src.comment
dst=zipfile.ZipFile(overlay);assert dst.testzip() is None
assert dst.namelist()==names+list(p['addedClasses'])
assert all(dst.read(n)==payloads.get(n,src.read(n)) for n in names)
inverse=io.BytesIO()
with zipfile.ZipFile(inverse,'w') as inv:
 for info in dst.infolist():
  if info.filename not in additions:inv.writestr(copy.copy(info),src.read(info.filename) if info.filename in target else dst.read(info.filename))
 inv.comment=dst.comment
inv=zipfile.ZipFile(inverse);assert inv.testzip() is None
assert inv.namelist()==names and all(inv.read(n)==src.read(n) for n in names)
print(json.dumps({'artifactSHA':H(artifact),'proofSHA':H(proof),'originalCoreSHA':H(core),'payloads':expected,'originalEntries':len(names),'unchangedEntries':len(names)-len(target),'overlayEntries':len(dst.namelist()),'inverseEntries':len(inv.namelist()),'independentRawPayloadInverse':True,'exactArchiveMetadataProven':False,'independentOverlaySHA':H(overlay.getvalue()),'ciOverlaySHA':p['patchedCoreSHA256'],'independentInverseSHA':H(inverse.getvalue()),'ciInverseSHA':p['inverseArchiveReencodedSHA256'],'nativeActivationAuthorized':False},indent=2))
