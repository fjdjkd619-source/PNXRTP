#!/usr/bin/env python3
"""Independent exact archived-class ownership/instruction proof, before any candidate build."""
import sys,zipfile,io,hashlib,struct,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
raw=Path(sys.argv[1]).read_bytes()
assert H(raw)=='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'
outer=zipfile.ZipFile(io.BytesIO(raw))
kit=outer.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')
assert H(kit)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
w=zipfile.ZipFile(io.BytesIO(kit))
core=w.read('powernukkitx.jar');adapter=w.read('plugins/PNX-Terra-1.0.0.jar')
assert H(core)=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
assert H(adapter)=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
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

j0=zipfile.ZipFile(io.BytesIO(core));j1=zipfile.ZipFile(io.BytesIO(adapter))
B='org/powernukkitx/level/generator/object/BlockManager'
V='org/powernukkitx/math/BlockVector3'
W='org/powernukkitx/terra/delegate/PNXServerWorld'
T=W+'$PlacementTransaction'
pins={B:(j0,'7dbec424aab149e0a2e80baa1849e7dcef7aa0376c624817f82ac4210fbf9d11'),
 V:(j0,'f6f399446a372f20dbaeeabcd4022748900a26771b2614c0f613b7c799bb50e5'),
 W:(j1,'72d2dd58fa110bdc113c79365889af05d99c81001f3ee7d48ba93ef2206a4732'),
 T:(j1,'8279590f8186b285cc82786cc8a824a81893c3692652b917150e84ed6d84d409')}
p={}
for n,(jar,digest) in pins.items():
 b=jar.read(n+'.class');assert H(b)==digest;p[n]=P(b).parse()
assert p[W].fields['level']==[18,'L'+B+';']
assert p[T].fields['staged']==[18,'L'+B+';'] and p[T].fields['parent']==[18,'L'+T+';']
assert p[B].fields['caches']==[18,'Lit/unimi/dsi/fastutil/longs/Long2ObjectOpenHashMap;']
assert p[B].methods['hashXYZ(IIII)J']['codeSHA']=='5d31d08c3cdfe4b970f119fd5cc720700babaf506734aaa6bec4ead550a15884'
contains=p[B].methods['isCached(L'+V+';I)Z']
assert contains['codeSHA']=='c739511314b705ebc65017830cd4cc733aa2b9aabbe0f87ffac5d5649507110d' and contains['codeLen']==27 and not contains['branches'] and not contains['handlers']
assert [(pc,r) for pc,op,r in contains['refs']]==[(2,V+'.getX:()I'),(6,V+'.getY:()I'),(10,V+'.getZ:()I'),(14,B+'.hashXYZ:(IIII)J'),(19,B+'.caches:Lit/unimi/dsi/fastutil/longs/Long2ObjectOpenHashMap;'),(23,'it/unimi/dsi/fastutil/longs/Long2ObjectOpenHashMap.containsKey:(J)Z')]
assert p[V].methods['<init>(III)V']['codeSHA']=='63d5b8736e869ff4e391043a43390c71f82a280e944de3453d6432ec5bc9ff47'
for method,sha in [('getX()I','eb3b5e2ef3fac2e4f38cbdaac040eff5d8b0dcc8a0507d15ab53f4dd1c6f2015'),('getY()I','9bcb244defc50bbabfd2dd1d7b5d2d56007edc817c09fae83f8cc4ce6c06a85d'),('getZ()I','a646e90b4a6c63b21bd632d705c86d4c461fd01da9b823ec6470917531af1574')]:
 assert p[V].methods[method]['codeSHA']==sha and p[V].methods[method]['codeLen']==5
stable=p[W].methods['stableLayer(L'+T+';IIII)Lorg/powernukkitx/block/BlockState;']
assert stable['codeSHA']=='4526005ee9b485c8a41dc9d8947b9351cdac28d219a725e96ab82ae2cb479705' and stable['access']==2 and stable['codeLen']==194 and len(stable['ins'])==97
assert [tuple(stable['ins'][i][:2]) for i in [10,11,12,13,14,15,16,23,25,41,43]]==[(20,187),(23,89),(24,28),(25,29),(26,21),(28,183),(31,58),(46,25),(50,182),(85,25),(89,182)]
assert [pc for pc,op,r in stable['refs'] if r.startswith(B+'.getBlockStateAt:')]==[67,105] and [pc for pc,op,r in stable['refs'] if r.startswith(B+'.isCached:')]==[50,89]
# Exact native construction and direct member-use closure throughout the archived kit.
expected_relevant=json.loads("[[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/TerraGenerator$PopulateStage.class\"],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/TerraPlugin.class\"],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXEntity.class\"],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXProtoWorld.class\"],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld$1.class\"],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld$2.class\"],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction.class\"],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld$StagedTiles$Lease.class\"],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld$StagedTiles.class\"],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld.class\"],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXStagedEntityDelegate.class\"]]")
expected_owner=json.loads("[[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction.class\",\"<init>(Ljava/lang/String;Ljava/lang/String;IIILorg/powernukkitx/terra/crosschunk/bounds/PlacementRuntimeGuard;Lorg/powernukkitx/level/generator/object/BlockManager;Lorg/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction;Lorg/powernukkitx/terra/delegate/PNXServerWorld$StagedTiles;Ljava/util/List;Ljava/util/List;Lorg/powernukkitx/terra/crosschunk/bounds/PlacementGuardContext$Scope;Ljava/lang/Thread;Lorg/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler$PlacementTicket;Lorg/powernukkitx/terra/crosschunk/journal/PlacementKey;)V\",\"8c0075fc90f0c2e0e1608343ed42da6a2b02714ed1d1bf8a278d8e7819211fd2\",[[40,181,\"org/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction.staged:Lorg/powernukkitx/level/generator/object/BlockManager;\"],[46,181,\"org/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction.parent:Lorg/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction;\"]]],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld.class\",\"<init>(Lorg/powernukkitx/terra/TerraGenerator;Lorg/powernukkitx/level/Level;Lorg/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler$AnchorSession;Ljava/lang/String;Lorg/powernukkitx/terra/crosschunk/diagnostics/DiagnosticSink;)V\",\"ce517d24f792f467ea8bcd7bde4a7da749cc73fc40014e1150f223b406e16689\",[[63,181,\"org/powernukkitx/terra/delegate/PNXServerWorld.level:Lorg/powernukkitx/level/generator/object/BlockManager;\"]]],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld.class\",\"beginPlacement(Ljava/lang/String;Ljava/lang/String;Lcom/dfsek/terra/api/util/vector/Vector3Int;Lcom/dfsek/terra/api/util/Rotation;)Lcom/dfsek/terra/api/world/PlacementGuardHost$PlacementScope;\",\"a16d5c26b2aa22c7b6a4b011d0eb4fd1ed41860c4b86bb0b4fda105c9f7ee524\",[[348,183,\"org/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction.<init>:(Ljava/lang/String;Ljava/lang/String;IIILorg/powernukkitx/terra/crosschunk/bounds/PlacementRuntimeGuard;Lorg/powernukkitx/level/generator/object/BlockManager;Lorg/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction;Lorg/powernukkitx/terra/delegate/PNXServerWorld$StagedTiles;Ljava/util/List;Ljava/util/List;Lorg/powernukkitx/terra/crosschunk/bounds/PlacementGuardContext$Scope;Ljava/lang/Thread;Lorg/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler$PlacementTicket;Lorg/powernukkitx/terra/crosschunk/journal/PlacementKey;)V\"]]],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld.class\",\"beginNestedPlacement(Ljava/lang/String;)Lcom/dfsek/terra/api/world/PlacementGuardHost$PlacementScope;\",\"ec0671d59890b4764737a7c1cff0e8bedf669d4353f0f2cfedd46fee9d38833b\",[[105,183,\"org/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction.<init>:(Ljava/lang/String;Ljava/lang/String;IIILorg/powernukkitx/terra/crosschunk/bounds/PlacementRuntimeGuard;Lorg/powernukkitx/level/generator/object/BlockManager;Lorg/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction;Lorg/powernukkitx/terra/delegate/PNXServerWorld$StagedTiles;Ljava/util/List;Ljava/util/List;Lorg/powernukkitx/terra/crosschunk/bounds/PlacementGuardContext$Scope;Ljava/lang/Thread;Lorg/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler$PlacementTicket;Lorg/powernukkitx/terra/crosschunk/journal/PlacementKey;)V\"]]],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld.class\",\"setBlockState(IIILcom/dfsek/terra/api/block/state/BlockState;Z)V\",\"9cc81d9361ed39937e9896daa0ae74b72c994a472dc5ccf8db1098964d7a9c58\",[[365,182,\"org/powernukkitx/terra/delegate/PNXServerWorld.stableLayer:(Lorg/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction;IIII)Lorg/powernukkitx/block/BlockState;\"]]],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld.class\",\"readOldBlock(Lorg/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction;III)Lorg/powernukkitx/block/Block;\",\"b61c7d359f80b8dbd478388f1f4f424ec0a70ae52a3db70a283bb6c0c7cc9b3d\",[[26,182,\"org/powernukkitx/terra/delegate/PNXServerWorld.stableLayer:(Lorg/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction;IIII)Lorg/powernukkitx/block/BlockState;\"]]],[\"plugins/PNX-Terra-1.0.0.jar\",\"org/powernukkitx/terra/delegate/PNXServerWorld.class\",\"getBlockState(III)Lcom/dfsek/terra/api/block/state/BlockState;\",\"24ce8913aee495214c88d1764ad7189c0d79523e9d0b2ee45df2ff878619a6f7\",[[93,182,\"org/powernukkitx/terra/delegate/PNXServerWorld.stableLayer:(Lorg/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction;IIII)Lorg/powernukkitx/block/BlockState;\"],[103,182,\"org/powernukkitx/terra/delegate/PNXServerWorld.stableLayer:(Lorg/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction;IIII)Lorg/powernukkitx/block/BlockState;\"]]]]")
count=0;names=[];owner=[]; relevant=[]
for jname in (n for n in w.namelist() if n.endswith('.jar')):
 j=zipfile.ZipFile(io.BytesIO(w.read(jname)));names.append(jname)
 for n in (p for p in j.namelist() if p.endswith('.class')):
  b=j.read(n);count+=1
  if b'org/powernukkitx/terra/delegate/PNXServerWorld' not in b:continue
  q=P(b).parse();relevant.append((jname,n))
  for k,v in q.methods.items():
   refs=[(pc,op,r) for pc,op,r in v.get('refs',[]) if 'PNXServerWorld$PlacementTransaction.<init>' in r or 'PNXServerWorld.stableLayer:' in r or op==181 and ('PNXServerWorld.level:' in r or 'PlacementTransaction.staged:' in r or 'PlacementTransaction.parent:' in r)]
   if refs:owner.append((jname,n,k,v['codeSHA'],refs))

assert len(names)==42 and count==51151 and json.loads(json.dumps(relevant))==expected_relevant and json.loads(json.dumps(owner))==expected_owner
for k,alloc,init in [('<init>(Lorg/powernukkitx/terra/TerraGenerator;Lorg/powernukkitx/level/Level;Lorg/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler$AnchorSession;Ljava/lang/String;Lorg/powernukkitx/terra/crosschunk/diagnostics/DiagnosticSink;)V',55,60),
('beginPlacement(Ljava/lang/String;Ljava/lang/String;Lcom/dfsek/terra/api/util/vector/Vector3Int;Lcom/dfsek/terra/api/util/Rotation;)Lcom/dfsek/terra/api/world/PlacementGuardHost$PlacementScope;',302,313),
('beginNestedPlacement(Ljava/lang/String;)Lcom/dfsek/terra/api/world/PlacementGuardHost$PlacementScope;',52,63)]:
 refs=p[W].methods[k]['refs']
 assert [alloc,187,B] in refs and [init,183,B+'.<init>:(Lorg/powernukkitx/level/Level;)V'] in refs
print("P121_STAGE764_NATIVE_SOURCE_PROOF "+json.dumps({"jars":len(names),"classEntries":count,"relevant":len(relevant),"ownershipRows":owner,"stableCodeSHA":stable["codeSHA"],"containsCodeSHA":contains["codeSHA"],"privateFinalOwnedConcrete":True,"noStateLookupChange":True,"productionAcceptance":False},sort_keys=True))
