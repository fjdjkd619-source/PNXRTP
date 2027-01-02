#!/usr/bin/env python3
"""Read-only exact Stage703 core and Stage763 metrics source/bytecode anchor proof."""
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

raw=Path(sys.argv[1]).read_bytes()
assert H(raw)=='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'
outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip() is None
kit=outer.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')
assert H(kit)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
w=zipfile.ZipFile(io.BytesIO(kit))
core=w.read('powernukkitx.jar')
assert H(core)=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
j0=zipfile.ZipFile(io.BytesIO(core))
metrics=Path(sys.argv[2]).read_bytes()
assert H(metrics)=='a7a8d588c59cbf321a1ac9566c1f3be4c38a5bf940079058781180d74b25a879'
mz=zipfile.ZipFile(io.BytesIO(metrics));assert mz.testzip() is None
mj=mz.read('NetworkReadinessProbe.jar')
assert H(mj)=='d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521'
j1=zipfile.ZipFile(io.BytesIO(mj))
classes=[
 ('org/powernukkitx/level/PlayerChunkManager',j0,'3f5539749918d335f8b98bf68f59584cae50c230241ca431745dcd5d3525668c',['tick()','handleTeleport','sendChunk()','loadQueuedChunks','resolvePendingChunk','onLevelChunkSent','cancelInFlightChunk','getChunkSendBudget','isInChunkViewRadius','updateInRadiusChunks','updateServerViewChunks','shouldMoveRegion']),
 ('org/powernukkitx/level/Level',j0,'1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01',['trySendChunk','prepareChunkLightingForSend','getChunkIfLoaded','getPhysicalChunkIfLoaded','getTick()','tickAndAdjustTickRate']),
 ('org/powernukkitx/level/format/Chunk',j0,'ba61bc91a8305b171d3bef826fa77cb28655fd3120e2cd6f5735a56b4176aea5',['claimViewRequest']),
 ('org/powernukkitx/level/generator/ChunkGenerationManager',j0,'af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35',['requestView','onChunkViewAcquired','reevaluateAround','schedule()']),
 ('it/unimi/dsi/fastutil/longs/LongHeapPriorityQueue',j0,'d90bb6b601fc92db6f5eabe45ca0b274fea956d15914e244092172032d80cbd2',['size()']),
 ('org/powernukkitx/level/ChunkPublisherBudgetController',j0,None,['acquireChunkSendBudget','releaseUnusedChunkBudget']),
 ('org/powernukkitx/terra/probe/R16NetworkReadinessProbe',j1,'761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21',['sample()','samplePlayer','sampleLevelCadence']),
]
out={}
for name,jar,pin,keys in classes:
 b=jar.read(name+'.class');sha=H(b)
 assert pin is None or pin==sha
 q=P(b).parse();methods={}
 for k,v in q.methods.items():
  if any(k.startswith(x) for x in keys):
   refs=v.get('refs',[])
   if k.startswith('trySendChunk'):refs=[x for x in refs if x[0]<104 or 'Player.sendChunk:' in x[-1] or 'isSentChunk:' in x[-1]]
   if k.startswith('samplePlayer'):refs=[x for x in refs if x[0]>=779 or 'P121_NEAR_SAMPLE' in x[-1] or 'P121_SURVIVAL_STATE' in x[-1]]
   methods[k]={'len':v.get('codeLen'),'sha':v.get('codeSHA'),'refs':refs,'branches':v.get('branches'),'access':v['access']}
 out[name]={'sha':sha,'methods':methods,'fields':{k:v for k,v in q.fields.items() if k in ('heap','size','inRadiusChunks','serverViewChunks','chunkReadyToSend','pendingChunks','inFlightChunks','sentChunks','chunkLoadingQueue','chunkSendQueue')}}
m=out['org/powernukkitx/level/PlayerChunkManager']['methods']
assert m['sendChunk()V']['sha']=='9dc8739753b2a287354ca9f8293e60ca548877a85149b5b7e7cce159d1049a05'
assert m['loadQueuedChunks(Z)V']['sha']=='70bb8126f3d9db1ab9545a03b10ecdec4c28fbf7bf133310197904981888797c'
assert m['resolvePendingChunk(J)Lorg/powernukkitx/level/format/Chunk;']['sha']=='c2a9f8bb19d3d73ff5b06ab5a63c4e14e490a400b507402681fad712b466d83b'
assert [r[0] for r in m['sendChunk()V']['refs'] if r[-1].endswith('resolvePendingChunk:(J)Lorg/powernukkitx/level/format/Chunk;')]==[65,216]
assert [r[0] for r in m['sendChunk()V']['refs'] if r[-1].endswith('trySendChunk:(Lorg/powernukkitx/level/format/Chunk;Lorg/powernukkitx/Player;)Z')]==[201]
assert out['it/unimi/dsi/fastutil/longs/LongHeapPriorityQueue']['fields']=={'heap':[132,'[J'],'size':[4,'I']}
print(json.dumps({'scope':'exact archived source/bytecode inspection, no behavior, runtime or selection','coreSHA256':H(core),'metricsSHA256':H(mj),'sourceBlobs':{'PlayerChunkManager.java':'4029ec6e9529b18ce543ceb2bab96743c3b2f091','Level.java':'22cc152d6cf79edda366f2273e81d165e3587266','ChunkGenerationManager.java':'70a43c222de99969ea09483b9f347b6463a44bd7','ChunkPublisherBudgetController.java':'5551ea5f5a61f8cca1684103ebb12c28719b1722'},'classes':out,'productionAcceptance':False},sort_keys=True,separators=(',',':')))
