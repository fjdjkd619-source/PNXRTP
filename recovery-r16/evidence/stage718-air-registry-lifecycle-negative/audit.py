#!/usr/bin/env python3
"""Read-only Stage718 lifecycle obstruction census; no Java or registry actions."""
import hashlib,io,json,struct,sys,zipfile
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



CORE='powernukkitx.jar';R='org/powernukkitx/registry/'
F='me/sunlan/fastreflection/'
PINS={
R+'BlockRegistry':'78ba89cabbf825662b079e6ea71c1b4da58f817674c1099696f97555a2f8db7f',
R+'BlockStateRegistry':'16c9d1a9887a87317985cac9fc965b22093acf4aa43c11b6a026179e13230e42',
R+'Registries':'a194cdb89426bfa7f243f56f33d738239fbea08b071d0e620b78e862d8512871',
'org/powernukkitx/Server':'8fe96ae9141c2b6139c0a417d5b3af79aa4c6ab387c80b8462f000fec01efc3b',
'org/powernukkitx/block/BlockAir':'cbda59bc72b9466905acd482abc840ffd0cdadb4584e6376fc996dcf2a67c37a',
F+'FastMemberLoader':'076df4470bef1c7fa4ce90b3f803a97a0fcbfde0885ff68e3b5b16aeab807042',
F+'FastConstructor':'42427510c30ec22fa9734b5879fa074ce6f531e83279001f6d6ff7d3bcbe8c4c'}
S='Lorg/powernukkitx/block/BlockState;';C='L'+F+'FastConstructor;';M='L'+F+'MemberLoadable;';J='Ljava/lang/reflect/Constructor;'
def main(raw):
 outer='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722';inner='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
 assert H(raw)==outer;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 kit=z.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip');assert H(kit)==inner;q=zipfile.ZipFile(io.BytesIO(kit));assert q.testzip() is None and len(q.namelist())==len(set(q.namelist()))
 jar=q.read(CORE);assert H(jar)=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02';r=zipfile.ZipFile(io.BytesIO(jar))
 p={n:P(r.read(n+'.class')).parse() for n in PINS};assert all(H(v.b)==PINS[n] for n,v in p.items())
 reg=p[R+'BlockRegistry'];bs=p[R+'BlockStateRegistry'];server=p['org/powernukkitx/Server'];loader=p[F+'FastMemberLoader'];fc=p[F+'FastConstructor'];air=p['org/powernukkitx/block/BlockAir'];regs=p[R+'Registries']
 refs=lambda m:{pc:(op,s) for pc,op,s in m['refs']}
 def assertref(m,pc,part):
  assert part in refs(m)[pc][1],(pc,part,refs(m).get(pc))
 def plain(m):
  assert not m['access']&32 and not m['monitors']
 def contains(m,x):return any(x in s for _,_,s in m['refs'])
 re=reg.methods['reload()V'];assert re['codeSHA']=='c4f7cd0d3698a0bb7ed8d3060683d08753bce47583855ac8a687f984d46934cd';plain(re)
 for pc,part in [(4,'AtomicBoolean.set:'),(18,'Object2ObjectOpenHashMap.clear:'),(24,'Int2ObjectOpenHashMap.clear:'),(30,'Object2ObjectOpenHashMap.clear:'),(50,'aliasesBuilt:Z'),(62,'BlockRegistry.init:')]:assertref(re,pc,part)
 init=reg.methods['init()V'];plain(init);assertref(init,0,'isLoad:');assertref(init,4,'AtomicBoolean.getAndSet:');assertref(init,12996,'buildAliases:');assertref(init,13000,'loadDataDrivenProperties:')
 aliases=reg.methods['buildAliases()V'];plain(aliases);assertref(aliases,92,'aliasesBuilt:Z')
 assert reg.fields['isLoad'][0]==26 and reg.fields['aliasesBuilt'][0]==74
 register=reg.methods['register(Ljava/lang/String;Ljava/lang/Class;)V'];custom=reg.methods['registerCustomBlock(Lorg/powernukkitx/plugin/Plugin;Ljava/lang/Class;)V'];trim=reg.methods['trim()V'];hashins=reg.methods['lambda$register$0('+C+S+')V'];hashcustom=reg.methods['lambda$registerCustomBlock$2('+C+S+')V']
 for m in (register,custom,trim,hashins,hashcustom):plain(m)
 assertref(register,156,'FastConstructor.create:');assertref(register,171,'Object2ObjectOpenHashMap.putIfAbsent:');assertref(custom,245,'Object2ObjectOpenHashMap.putIfAbsent:');assertref(hashins,17,'Int2ObjectOpenHashMap.putIfAbsent:');assertref(hashcustom,17,'Int2ObjectOpenHashMap.putIfAbsent:');assertref(trim,3,'Object2ObjectOpenHashMap.trim:')
 assert not contains(custom,'isLoad:') and not contains(custom,'aliasesBuilt:') and not contains(trim,'isLoad:') and not contains(trim,'aliasesBuilt:')
 assert refs(register)[237][0]==178
 assert all(not (op==179 and ('isLoad:' in name or 'aliasesBuilt:' in name)) for pc,op,name in register['refs'])
 sr=server.methods['reload()V'];plain(sr);assert sr['codeSHA']=='1387248572f5fe47f821667cf04ced967eeadbb24a7405f9d656cded99376c7c'
 for pc,part in [(31,'NetworkInterface.setState:'),(83,'Level.save:'),(106,'PluginManager.disablePlugins:'),(260,'BlockStateRegistry.reload:'),(272,'BlockRegistry.reload:'),(397,'ItemRuntimeIdRegistry.trim:'),(403,'BlockRegistry.trim:'),(475,'NetworkInterface.setState:')]:assertref(sr,pc,part)
 br=bs.methods['reload()V'];plain(br);assertref(br,3,'Int2ObjectOpenHashMap.clear:')
 assert regs.fields['BLOCK'][0]==25 and regs.fields['BLOCKSTATE'][0]==25 and air.fields['STATE'][0]==25 and air.fields['PROPERTIES'][0]==25 and air.fields['DEFINITION'][0]==25
 ld=loader.methods['load(L'+F+'generator/MemberData;)L'+F+'FastMember;'];assertref(ld,1,'MemberData.getName:');assertref(ld,6,'loadedFastMemberCache:');assertref(ld,18,'Map.computeIfAbsent:')
 assert loader.fields['DEFAULT_LOADER'][0]==26 and loader.fields['loadedFastMemberCache'][0]==18
 assertref(loader.methods['getDefaultLoader()L'+F+'FastMemberLoader;'],0,'DEFAULT_LOADER:')
 assertref(fc.methods['create('+J+'Z)'+C],1,'getDefaultLoader:')
 assertref(fc.methods['create('+J+M+'Z)'+C],9,'MemberLoadable.load:')
 assert not any(('clear:' in a or 'remove:' in a) and 'Map.' in a for m in loader.methods.values() for _,_,a in m.get('refs',[]))
 # Enum/flag observations are an abstract permitted-order counterexample, not native execution.
 # Before and after a successful reload the same default loader, constructor-name cache,
 # static Air state/properties/definition can coincide; flags true again. No new runtime action.
 assert isinstance(reg.fields['CACHE_CONSTRUCTORS'][0],int)
 selected={R+'BlockRegistry':[k for k in reg.methods if k.startswith(('reload','init','buildAliases','loadDataDrivenProperties','trim','register(','registerCustomBlock(','lambda$register$0','lambda$registerCustomBlock$2','constructorFor'))],R+'BlockStateRegistry':[k for k in bs.methods if k.startswith(('reload','trim','register(' ,'registerInternal'))],R+'Registries':['<clinit>()V'],'org/powernukkitx/Server':['reload()V'],'org/powernukkitx/block/BlockAir':['<clinit>()V'],F+'FastMemberLoader':list(loader.methods),F+'FastConstructor':[k for k in fc.methods if k.startswith('create(')]}
 evidence={}
 for n,ks in selected.items():
  c=p[n];evidence[n]={'sha':PINS[n],'fields':c.fields if not n.endswith('Server') else {},'methods':{}}
  for k in ks:
   m=c.methods[k]
   if 'ins' not in m:continue
   out={x:m[x] for x in ('access','codeSHA','codeLen','refs','branches','monitors','handlers')}
   if k=='init()V' and n==R+'BlockRegistry':
    out['refs']=out['refs'][:12]+out['refs'][-12:]
    out['refsTruncatedOnlyForInit']=True
   evidence[n]['methods'][k]=out
 return {'outerSHA':outer,'innerSHA':inner,'coreSHA':H(jar),'exactClassMethodLifecycleCensus':evidence,'immutableRegistryLifetimeProven':False,'airPointerAbaPossibleBySource':True,'actualReloadExecuted':False,'actualJava25RegistryExecuted':False,'runtimeWrapperClassBytesCaptured':False,'decision':'negative; no implementation, no build, no native'}
if __name__=='__main__':
 assert len(sys.argv)==2
 print(json.dumps(main(Path(sys.argv[1]).read_bytes()),sort_keys=True,indent=2))
