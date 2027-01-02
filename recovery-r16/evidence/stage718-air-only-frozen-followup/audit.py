#!/usr/bin/env python3
"""Read-only Stage783 AIR predicate frozen class/JFR replay; no runtime or patch."""
import hashlib,io,json,struct,sys,zipfile,collections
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
  self.access=self.u();self.name=self.ref(self.u());self.super=self.ref(self.u());self.interfaces=[self.ref(self.u()) for _ in range(self.u())]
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


CORE='powernukkitx.jar'
ADAPTER='plugins/PNX-Terra-1.0.0.jar'
OUTER='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'
INNER='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
PINS={
'org/powernukkitx/terra/delegate/PNXBlockType':(ADAPTER,'d3fe0f679d0133391f21b5821f5b1d208eaf2d5a6a9bbc925eadfcd05e41ddb1'),
'org/powernukkitx/terra/delegate/PNXBlockStateDelegate':(ADAPTER,'3e80fd0a64fd7c93732e16a26409b9318cff191235c77dc05e728f18bfe8268f'),
'org/powernukkitx/block/BlockState':(CORE,'8d0c712150243b8cbf869fa51418fab35902494ed87e0a090f2de049c86a02ad'),
'org/powernukkitx/block/BlockStateImpl':(CORE,'dbca32a7fadf379c64e138d959310cc8136a2fad380b66a91535517d195e5b50'),
'org/powernukkitx/block/BlockAir':(CORE,'cbda59bc72b9466905acd482abc840ffd0cdadb4584e6376fc996dcf2a67c37a'),
'org/powernukkitx/block/BlockTransparent':(CORE,'c6e0df91643398b622749cc1fa4628f24c04e89778094a118f2b06446e410d06'),
'org/powernukkitx/block/Block':(CORE,'d194d17feef4808366ef709034c7f0a62121bd86191b3f0c4a6e25c7dd5fedd6'),
'org/powernukkitx/block/BlockProperties':(CORE,'24504be29fdbf8b132bc03a9c8cb24e8cf94682b5d34ac60a6d8bf57d16f61d0'),
'org/powernukkitx/block/definition/BlockDefinition':(CORE,'0b2f7f5f721dfdac88f46a4b5aa848d8bd0bf272a86268b696bf168d9fc78d53'),
'org/powernukkitx/level/Position':(CORE,'997e53ed3ae3c2e8950836e53b4319bdcc80e6fa1e67ffa089434a5aaf90fad5'),
'org/powernukkitx/network/positiontracking/NamedPosition':(CORE,'dec49f7bfd713de7b9e55b44cce4648cc120c06f498dc141f5f6f6342c025091'),
'org/powernukkitx/math/Vector3':(CORE,'9833dfa574d91ef7a9a6add1d5405032e4d347d604ea786c9b0ecd4d5b99206a'),
'org/powernukkitx/registry/BlockRegistry':(CORE,'78ba89cabbf825662b079e6ea71c1b4da58f817674c1099696f97555a2f8db7f'),
'org/powernukkitx/registry/BlockStateRegistry':(CORE,'16c9d1a9887a87317985cac9fc965b22093acf4aa43c11b6a026179e13230e42'),
'me/sunlan/fastreflection/FastConstructor':(CORE,'42427510c30ec22fa9734b5879fa074ce6f531e83279001f6d6ff7d3bcbe8c4c'),
'me/sunlan/fastreflection/FastClass':(CORE,'4566720063ec8ce87c8dd7bc4689575b48d7f8a3e7256cd4ede968e6f73b5493'),
'me/sunlan/fastreflection/FastMemberLoader':(CORE,'076df4470bef1c7fa4ce90b3f803a97a0fcbfde0885ff68e3b5b16aeab807042'),
'me/sunlan/fastreflection/generator/FastConstructorGenerator':(CORE,'4a5c6d0cc4d11047dcc381776d77239bb599e8428a199be848a240936f08f98e'),
'me/sunlan/fastreflection/generator/FastExecutableGenerator':(CORE,'61355f2de371b7c102d1e76151c5e6d93a06d1319590e4a833bf55fafa31b40b'),
'me/sunlan/fastreflection/generator/EncodingUtils':(CORE,'1ca830290f9cef3330c3ee39a29e3094f203ebecdb80b7a34fd9e139a55d1b68')}
S='Lorg/powernukkitx/block/BlockState;';B='Lorg/powernukkitx/block/Block;';D='Lorg/powernukkitx/block/definition/BlockDefinition;'
F='me/sunlan/fastreflection/'
PREFIX='org/powernukkitx/block/'
RC='org/powernukkitx/registry/BlockRegistry'
M={
'org/powernukkitx/terra/delegate/PNXBlockType': ['isSolid()Z'],
'org/powernukkitx/terra/delegate/PNXBlockStateDelegate':['getBlockType()Lcom/dfsek/terra/api/block/BlockType;'],
PREFIX+'BlockState':['toBlock()'+B],
PREFIX+'BlockStateImpl':['getIdentifier()Ljava/lang/String;','blockStateHash()I','specialValue()S'],
PREFIX+'BlockAir':['<init>()V','<init>('+S+')V','<clinit>()V','getProperties()Lorg/powernukkitx/block/BlockProperties;','isSolid(Lorg/powernukkitx/math/BlockFace;)Z'],
PREFIX+'BlockTransparent':['<init>('+S+D+')V'],
PREFIX+'Block':['<init>('+S+D+')V','get('+S+')'+B,'isSolid()Z','getCustomDefinition()Lorg/powernukkitx/block/customblock/CustomBlockDefinition;'],
PREFIX+'BlockProperties':['getDefaultState()'+S,'containBlockState('+S+')Z'],
PREFIX+'definition/BlockDefinition':['isSolid()Z'],
'org/powernukkitx/level/Position':['<init>(DDDLorg/powernukkitx/level/Level;)V'],
'org/powernukkitx/network/positiontracking/NamedPosition':['<init>()V'],
'org/powernukkitx/math/Vector3':['<init>()V','<init>(DDD)V'],
RC:['get('+S+')'+B,'constructorFor('+S+')L'+F+'FastConstructor;','register(Ljava/lang/String;Ljava/lang/Class;)V','lambda$register$0(L'+F+'FastConstructor;'+S+')V'],
F+'FastConstructor':['create(Ljava/lang/reflect/Constructor;)L'+F+'FastConstructor;','create(Ljava/lang/reflect/Constructor;L'+F+'MemberLoadable;Z)L'+F+'FastConstructor;','getDeclaringClass()L'+F+'FastClass;'],
F+'FastClass':['getRawClass()Ljava/lang/Class;'],
F+'FastMemberLoader':['load(L'+F+'generator/MemberData;)L'+F+'FastMember;'],
F+'generator/FastConstructorGenerator':['generateClassName(Ljava/lang/reflect/Member;)Ljava/lang/String;','visitFindMethod(L'+F+'shaded/org/objectweb/asm/MethodVisitor;Ljava/lang/reflect/Member;)V'],
F+'generator/FastExecutableGenerator':['generateStaticBlock(Ljava/lang/reflect/Member;L'+F+'shaded/org/objectweb/asm/ClassWriter;Ljava/lang/String;[Ljava/lang/Class;Z)V','generateInvokeMethod(Ljava/lang/reflect/Member;L'+F+'shaded/org/objectweb/asm/ClassWriter;Ljava/lang/String;[Ljava/lang/Class;)V','generateConstantMethodHandleField(L'+F+'shaded/org/objectweb/asm/ClassWriter;)V'],
F+'generator/EncodingUtils':['md5(Ljava/lang/String;)Ljava/lang/String;']}
def zipread(raw,sha):
 assert H(raw)==sha,(H(raw),sha)
 z=zipfile.ZipFile(io.BytesIO(raw)); assert len(z.namelist())==len(set(z.namelist())) and z.testzip() is None
 return z
def main(raw,artifacts):
 z=zipread(raw,OUTER); inner=z.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip');q=zipread(inner,INNER)
 jars=[n for n in q.namelist() if n.endswith('.jar')];assert len(jars)==42
 found={n:[] for n in PINS};classes={}
 for j in jars:
  r=zipfile.ZipFile(io.BytesIO(q.read(j))); ns=set(r.namelist())
  for n,(expected,sha) in PINS.items():
   if n+'.class' in ns:
    found[n].append(j); data=r.read(n+'.class');assert H(data)==sha;classes[n]=P(data).parse()
 assert all(found[n]==[PINS[n][0]] for n in PINS)
 assert H(q.read(CORE))=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
 assert H(q.read(ADAPTER))=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
 air=classes[PREFIX+'BlockAir'];transparent=classes[PREFIX+'BlockTransparent'];block=classes[PREFIX+'Block'];state=classes[PREFIX+'BlockStateImpl'];defn=classes[PREFIX+'definition/BlockDefinition']
 assert air.super==PREFIX+'BlockTransparent' and transparent.super==PREFIX+'Block'
 assert air.interfaces==transparent.interfaces==[]
 assert 'isSolid()Z' not in air.methods and 'isSolid()Z' not in transparent.methods and 'isSolid()Z' in block.methods
 assert 'getCustomDefinition()Lorg/powernukkitx/block/customblock/CustomBlockDefinition;' not in air.methods and 'getCustomDefinition()Lorg/powernukkitx/block/customblock/CustomBlockDefinition;' not in transparent.methods
 assert air.fields['STATE']==[25,S] and air.fields['DEFINITION']==[25,D] and state.access&16 and 'toBlock()'+B not in state.methods
 assert defn.fields['isSolid']==[0,'Z'] # not final, no cached boolean
 assert defn.methods['isSolid()Z']['codeSHA']=='7bf6b5cc666f60bedfb13ccd693d36ee92ac8e956b5163748e135ddb3486b434'
 assert [(x[0],x[1]) for x in classes['org/powernukkitx/terra/delegate/PNXBlockType'].methods['isSolid()Z']['ins']]==[(0,42),(1,180),(4,185),(9,182),(12,172)]
 reg=classes[RC];get=reg.methods['get('+S+')'+B];assert [(a,b,c,reg.ref(d)) for a,b,c,d in get['handlers']]==[(17,32,33,'java/lang/Throwable')]
 assert reg.methods['constructorFor('+S+')L'+F+'FastConstructor;']['codeSHA']=='86f054d48c9b395e230cb273ff40c9132e89958d1e98d04c554f4bde7f4f4f04'
 name='public org.powernukkitx.block.BlockAir(org.powernukkitx.block.BlockState)'
 md5=hashlib.md5(name.encode('ascii')).hexdigest();assert md5=='60975bcbe1da14f40d2e41a751aed46a'
 results={}
 for seed,data,sha in artifacts:
  k=zipread(data,sha); a=json.loads(k.read('pair-evidence/on/jfr-attribution.json')); assert a['seed']==seed
  # retained JSON is original profile analyzer output, not raw JFR event replay
  assert H(k.read('pair-evidence/on/server.jfr'))==a['recordingSHA256']
  rows={}
  for phase in ('survival-walk','survival-sprint'):
   c=a['phases'][phase]['roles']['compute'];e=c['jdk.ExecutionSample'];w=c['jdk.ObjectAllocationSample']
   prefixes=[(p,v) for p,v in w['topStackPrefix'] if 'PNXBlockType.isSolid' in p]
   matched=[(p,v) for p,v in prefixes if 'FastConstructor_'+md5+'_0.invoke' in p]
   rows[phase]={'executionSamples':e['events'],'nearestApplicationCategory':e['exclusiveNearestApplicationCategory'],'allocationEvents':w['events'],'allocationWeight':w['total'],'topSolidPrefixes':prefixes,'airNameMatchedPrefixes':matched,'airNameMatchedWeight':sum(v for p,v in matched),'allSolidPrefixWeight':sum(v for p,v in prefixes)}
  results[str(seed)]={'artifactSHA':sha,'recordingSHA':a['recordingSHA256'],'phases':rows}
 assert results['999']['phases']['survival-walk']['airNameMatchedWeight']==930044464
 assert results['999']['phases']['survival-walk']['allSolidPrefixWeight']==1361765952
 return {'frozenOuter':OUTER,'frozenInner':INNER,'classOrigins':found,'classProof':{n:{'sha':PINS[n][1],'access':p.access,'super':p.super,'interfaces':p.interfaces,'methods':{k:{key:v for key,v in p.methods[k].items() if key in ['codeSHA','codeLen','refs','branches','handlers','access']} for k in M.get(n,[])}} for n,p in classes.items()},'constructorNameInput':name,'constructorMd5':md5,'jfrAnalyzerRetained':results,'rawJfrEventReplay':False,'nativeRuntimeConstructorIdentityProven':False,'nativeEligibleCountProven':False}
if __name__=='__main__':
 assert len(sys.argv)==4,'stage703-outer.zip stage704b-999.zip stage704b-20261228.zip'
 print(json.dumps(main(Path(sys.argv[1]).read_bytes(),[(999,Path(sys.argv[2]).read_bytes(),'b2dd832fcff4563ec14729e007e44011ca9a762169b23b75e8f43049a5924e11'),(20261228,Path(sys.argv[3]).read_bytes(),'dc60f89a2dfc1f7a4e4107b02445d8a2eca2c08c97a4bd4994280893371582b4')]),indent=2,sort_keys=True))
