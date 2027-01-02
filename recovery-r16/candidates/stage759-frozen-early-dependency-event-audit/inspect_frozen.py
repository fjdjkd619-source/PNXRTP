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
    m.update({'ins':[[pc,op,arg.hex()] for pc,op,arg in ins(code)] if key.startswith(('registerTarget(','finishSubmission(','refill(','tick(','viewRole(','scopedViewCeiling(','updateServerViewChunks(','isReady(')) else [],'codeLen':len(code),'codeSHA':H(code),'stack':stack,'locals':local,'handlers':eh,'refs':[],'branches':[],'monitors':[]})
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
'org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler':(1,['registerTarget','activateTarget','openAnchor','retryMissingAnchors','finishSubmission','refresh','refreshCompletedAnchors','refreshDependents','unregisterBarrier','failJournal','beginClose','close','lambda$activateTarget','observeFailure','scheduleRetry']),
'org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler$TargetBarrier':(1,[]),
'org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler$AnchorEnvelope':(1,[]),
'org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler$AnchorSession':(1,['finishPopulation','ticketFinished','tryComplete','close','ensureOpen','<init>']),
'org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime':(1,['requestAnchor','registerTarget','activateTarget','beginShutdown','close','lambda$requestAnchor']),
'org/powernukkitx/terra/TerraGenerator$CrossChunkApplyStage':(1,['applyAsync']),
'org/powernukkitx/level/generator/ChunkGenerationManager':(0,['refill','snapshotViewSources','resolveChunk','needsProgress','isCurrentChunk','isRegisteredRequest','removeRequest','pollPending','launch','getDiagnostic','dependenciesSatisfied','hasNeighborhoodState','requestToState','onChunkViewAcquired','calculatePriority']),
'org/powernukkitx/level/generator/ChunkGenerationManager$GenerationRequest':(0,[]),
'org/powernukkitx/level/generator/ScopedViewReadinessPriority':(0,[]),
'org/powernukkitx/level/generator/ScopedViewReadinessPriority$Snapshot':(0,[]),
'org/powernukkitx/level/generator/NearHolePriority':(0,[]),
'org/powernukkitx/level/Level':(0,['isChunkViewRetained','getChunkGenerationDiagnostic','getChunkViewGenerationCeiling','getChunkView','requestChunkGenerationToState']),
'org/powernukkitx/level/PlayerChunkManager':(0,['getUsedChunks','get','tick','orderChunks','onLevelChunkSent']),
'org/powernukkitx/Player':(0,['isInitialSpawnReady','isInitialRespawnAreaReady','sendChunk'])
}
items.update({n[:-6]:(1,[]) for n in J[1].namelist() if n.startswith('org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler') and n.endswith('.class')})
items.update({
 'org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime$1':(1,[]),
 'org/powernukkitx/level/Level':(0,['retainChunkView','releaseChunkView','isChunkViewRetained','getChunkViewProgressCeiling','getChunkGenerationDiagnostic','requestChunkGenerationToState']),
 'org/powernukkitx/level/PlayerChunkManager':(0,[]),
 'org/powernukkitx/SafeInitialSpawn':(0,['isReady','areaReady','verified','sendReady','delivered','ready']),
 'org/powernukkitx/level/Position':(0,['getLevel'])
})
out={}
for name,(j,prefs) in items.items():
 b=J[j].read(name+'.class');p=P(b).parse()
 out[name]={'classSHA':H(b),'super':p.super,'fields':p.fields,'methodNames':list(p.methods),'methods':{k:v for k,v in p.methods.items() if not prefs or any(k.startswith(q) for q in prefs)}}
result=json.dumps(out,separators=(',',':'),sort_keys=True).encode()+b'\n'
if '--gzip-base64' in sys.argv:
 import gzip,base64
 print(base64.b64encode(gzip.compress(result,mtime=0)).decode())
else:
 sys.stdout.buffer.write(result)
