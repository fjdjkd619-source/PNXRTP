#!/usr/bin/env python3
import sys,zipfile,io,hashlib,struct,json,zlib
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

a=Path(sys.argv[1]).read_bytes();assert H(a)=='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722';z=zipfile.ZipFile(io.BytesIO(a));w=zipfile.ZipFile(io.BytesIO(z.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')))
candidate=Path(sys.argv[2]).read_bytes();assert H(candidate)=='f14976a8437ae17f669717af21e8d6a7f54019e822ec7c31aa8744b90f564639';o=zipfile.ZipFile(io.BytesIO(candidate));assert o.testzip() is None
proof=json.loads(o.read('overlay-proof.json'))
assert len(candidate)==43438 and len(o.namelist())==16 and o.read('overlay-proof.json')==o.read('overlay-repeat-proof.json')
assert proof['deterministicAddedZipMetadata'] and proof['zlibRuntimeVersion']=='1.3.1' and not proof['productionAcceptance'] and not proof['nativeRun'] and not proof['selected']
assert b'P121_STAGE764_EXACT_INVERSE_PASS changedOriginalCore=0 addedCore=1 changedOriginalAdapter=3 addedAdapter=2 redirectedCalls=4 cloneInverse=true' in o.read('transform.log')
assert b'P121_STAGE764_DETERMINISTIC_OVERLAY_PASS two complete jars byte-identical; exact prior four class pins unchanged' in o.read('deterministic-overlay.log')
for mode,expected in [('off',False),('invalid-on',False),('active',True)]:
 log=o.read(mode+'-contract.log').decode()
 assert 'P121_STAGE764_NATIVE_MAP_CONTRACT checks=60000 subtypeFallback=2' in log
 assert 'P121_STAGE764_NATIVE_WORLD_CONTRACT enabled='+str(expected).lower()+' nativeServer=false stableCases=12' in log
 assert 'P121_STAGE764_LINK_CONTRACT_PASS enabled='+str(expected).lower()+' nativeServer=false' in log
 rows=[l for l in log.splitlines() if l.startswith('P121_STAGE764_COORDINATE_LOOKUP')]
 assert len(rows)==(2 if expected else 0)
 if expected:assert {l.split()[1] for l in rows}=={'hit=true','hit=false'} and all('worker=0' in l for l in rows)
def reconstruct(original,classes,added):
 out=io.BytesIO()
 with zipfile.ZipFile(io.BytesIO(original)) as a,zipfile.ZipFile(out,'w') as b:
  for e in a.infolist():b.writestr(e,classes[e.filename] if e.filename in classes else a.read(e))
  for n in sorted(added):
   e=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));e.create_system=3;e.external_attr=0o100644<<16;e.compress_type=zipfile.ZIP_DEFLATED
   b.writestr(e,classes[n],compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 return out.getvalue()
for jname,kind,prefix,changedName in [('powernukkitx.jar','core','core-classes/','org/powernukkitx/level/generator/object/BlockManager.class'),('plugins/PNX-Terra-1.0.0.jar','adapter','adapter-classes/','org/powernukkitx/terra/delegate/PNXServerWorld.class')]:
 original=w.read(jname);assert H(original)==proof[kind]['sourceSHA256'];j=zipfile.ZipFile(io.BytesIO(original))
 old=P(j.read(changedName)).parse();new=P(o.read(prefix+changedName)).parse()
 changed={k for k in old.methods if old.methods[k]!=new.methods[k]}
 # Method-code raw SHA compare and independent exact instructions: original method bytes are unchanged outside listed calls.
 changedCode={k for k in old.methods if old.methods[k].get('codeSHA')!=new.methods[k].get('codeSHA')}
 added=set(new.methods)-set(old.methods);assert old.fields==new.fields and set(old.methods)<=set(new.methods)
 if kind=='core':
  assert not changedCode and added=={'stage764IsCachedCoordinates(IIII)Z'}
  method=new.methods[next(iter(added))]; print(kind,'all',len(old.methods),'original methods exact code',method['refs'])
 else:
  assert len(changedCode)==3 and len(added)==2
  for k in changedCode:
   a=old.methods[k];b=new.methods[k]
   assert a['access']==b['access'] and a['codeLen']==b['codeLen'] and a['handlers']==b['handlers'] and a['branches']==b['branches'] and len(a['ins'])==len(b['ins'])
   assert [(pc,op,r.replace('.stage764StableLayerDispatch:', '.stableLayer:')) for pc,op,r in b['refs']]==[tuple(x) for x in a['refs']]
   refpcs={pc for pc,op,r in a['refs'] if '.stableLayer:' in r}
   assert all((u[0],u[1])==(v[0],v[1]) and (u[2]==v[2] or u[0] in refpcs) for u,v in zip(a['ins'],b['ins']))
  oldstable=next(v for k,v in old.methods.items() if k.startswith('stableLayer('));newstable=next(v for k,v in new.methods.items() if k.startswith('stableLayer('));assert oldstable==newstable
  clone=next(v for k,v in new.methods.items() if k.startswith('stage764StableLayerPrimitive('))
  ai=oldstable['ins'];bi=clone['ins'];assert len(ai)==97 and len(bi)==96
  mapidx={};cursor=0
  for i in range(len(ai)):
   if 10<=i<=15:mapidx[i]=10
   elif i in (23,41):
    mapidx[i]=cursor;cursor+=3;continue
   else:mapidx[i]=cursor
   if i in range(10,15):continue
   cursor+=1
  assert cursor==96
  # all direct non-mutated instructions identical except branch displacement and the two methodref indices
  abr={pc:target for pc,op,target in oldstable['branches']};bbr={pc:target for pc,op,target in clone['branches']}
  oldidx={v[0]:i for i,v in enumerate(ai)};newidx={v[0]:i for i,v in enumerate(bi)}
  for i,a0 in enumerate(ai):
   if 10<=i<=15:continue
   b0=bi[mapidx[i]]
   if i in (23,41):
    assert [v[1] for v in bi[mapidx[i]:mapidx[i]+3]]==[28,29,21] and bi[mapidx[i]+2][2]=='04';continue
   assert a0[1]==b0[1]
   if a0[0] in abr:
    assert mapidx[oldidx[abr[a0[0]]]]==newidx[bbr[b0[0]]]
   elif i in (25,43):
    assert '.stage764IsCachedCoordinates:' in next(r for pc,op,r in clone['refs'] if pc==b0[0])
   else:assert a0[2]==b0[2],(i,a0,b0)
  assert bi[10][1]==1
  print(kind,'all',len(old.methods),'original methods, exact four callsite rename and active clone inverse instruction/branch targets PASS')
 classes={n:o.read(prefix+n) for n in proof[kind]['classSHA256']}
 assert all(H(b)==proof[kind]['classSHA256'][n] for n,b in classes.items())
 first=reconstruct(original,classes,proof[kind]['added']);second=reconstruct(original,classes,proof[kind]['added'])
 assert first==second and H(first)==proof[kind]['fixtureSHA256']
 with zipfile.ZipFile(io.BytesIO(original)) as a,zipfile.ZipFile(io.BytesIO(first)) as b:
  assert b.testzip() is None and set(b.namelist())==set(a.namelist())|set(proof[kind]['added'])
  diff={n for n in a.namelist() if H(a.read(n))!=H(b.read(n))}
  assert diff==set(proof[kind]['changed'])
  for n in proof[kind]['added']:
   e=b.getinfo(n);assert e.date_time==(1980,1,1,0,0,0) and e.external_attr>>16==0o100644 and e.create_system==3 and e.compress_type==zipfile.ZIP_DEFLATED
 print(kind,len(first),H(first),'local zlib',zlib.ZLIB_RUNTIME_VERSION,'two identical complete reconstructions and all original entry CRC/content exact')
print('Stage764 independent original candidate class CP/instruction audit PASS')