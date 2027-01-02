import sys,zipfile,io,hashlib,struct,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
raw=Path(sys.argv[1]).read_bytes()
outer=zipfile.ZipFile(io.BytesIO(raw))
kit=outer.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')
z=zipfile.ZipFile(io.BytesIO(kit))
core=z.read('powernukkitx.jar'); adapter=z.read('plugins/PNX-Terra-1.0.0.jar')
assert H(raw)=='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'
assert H(kit)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
assert H(core)=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
assert H(adapter)=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
J=[zipfile.ZipFile(io.BytesIO(x)) for x in [core,adapter]]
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
items={
'org/powernukkitx/level/Level': (
'1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01',
{'doTick(I)V':'df566e1d810f65ee80a13cc320fcf94947cb259700ae588ed96024d3f2289946',
'tickAndAdjustTickRate(I)V':'96adadd571f2bb436673e608cd79fee0cb7d06f3fdc4dc4fefbebac5df9efaa7',
'setTickPhaseProfiling(Z)V':'894ccbf8118b767c0daeb1384635c945334af7948ae541146db3a4eacbe96452',
'isTickPhaseProfiling()Z':'7636f6be726daf232312cea227918435c44eb818351f9af7e81c33b900fda197',
'snapshotTickPhaseAvgNanos(Z)[J':'2bb52873c901b6ebea58b8e448004058f1683435e22fa0232e3e82445452cda0',
'snapshotTickPhaseMaxNanos(Z)[J':'ede1cebcdf6328239288d770452ef688952a8de18223ff62939bd0910515fb4e',
'retainChunkView(JI)V':'b68fc63018b5c0de670bf2d74997986137596610c87f05f47f83423eeec2e742',
'acquireChunkView(J)V':'ebd1f78967c56c7e8e30968863365b3e489525a632fe7d63b94eff2b61912a94',
'completeChunkViewAcquisition()V':'86a367031157d279c475031b0eb0242bf45d2976940a9355b131a9570a8639c7',
'reacquireChunkView(J)V':'949131176fe60e54d5514578bc179e79cdb8d209a23f4654aa63453e5e6105e5',
'<clinit>()V':'9c532bcfacea27e89502ba6de328528e5dafd8d5d1a5c56074818b8720d0dad0'}),
'org/powernukkitx/level/generator/ChunkGenerationManager':(
'af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35',
{'onChunkViewAcquired(Lorg/powernukkitx/level/format/IChunk;)V':'53be7dfeb3d7ef77da011a314a3fcf3a9d3c2afcf57836459a7cc36026b22d82',
'onChunkViewAcquisitionComplete()V':'56dfc1eed14c9f42f7634485e1ffd6b3f29627a6bb54b59bfda516ab430c88d8',
'reevaluateAround(II)V':'d08f50fb7039df5dfffb0d907ef6b14bfb39fde09ab0b071bec860a170760e28',
'processReevaluations()V':'670caf5271994db59706849e64b8f79191decb197331903eef1f3778c8f20633',
'schedule()V':'9b5229f234759323ab0136873419f4fd6d289c1c814ea198385161a12f48f176',
'runScheduler()V':'6913f6e86ee3ce4817876bb8c78a9d2d4bb456200adba5bfa7cfe70752a94882',
'requestView(II)V':'3a666ff7cc3abf30201bba353a678ac31f6deda821fbe6de90c99886d277bfe4'}),
'org/powernukkitx/scheduler/ServerScheduler':(
'a4c95759a66ddad917ebc438e4fa2494fe4e2c0a24f6413df7b128257e3eccf8',
{'mainThreadHeartbeat(I)V':'d0e5bc3c655e8359f7530ded33ec90758d129697b6dddec7f283a94b08f37be3',
'runTasks(I)V':'451932bb7dcad415b7bb7456c9564d36987b690052a74acd931a29e9a1b6dd5b'}),
}
out={}
for name,(expected,methods) in items.items():
 b=J[0].read(name+'.class');p=P(b).parse();assert H(b)==expected
 selected={}
 for key,sha in methods.items():
  m=p.methods[key];assert m['codeSHA']==sha,(key,m['codeSHA'])
  # Decoded CP references and branches retained. Suppress huge raw instruction lists.
  selected[key]={k:v for k,v in m.items() if k!='ins'}
 out[name]={'classSHA':expected,'methods':selected,'phaseFields':{k:v for k,v in p.fields.items() if k.startswith('tickPhase') or k=='TICK_PHASE_NAMES'}}
print(json.dumps(out,separators=(',',':'),sort_keys=True))
