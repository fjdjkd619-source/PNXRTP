#!/usr/bin/env python3
"""Read-only proof of frozen originals and independent raw instruction inverse of candidate."""
import collections,hashlib,io,json,re,struct,sys,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
OUTER='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'
INNER='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
ADDON='plugins/PNX-Terra/addons/Terra-config-noise-function-1.2.0-BETA+016961c19-all.jar'
ADAPTER='plugins/PNX-Terra-1.0.0.jar'
C='com/dfsek/terra/addons/noise/samplers/noise/CellularSampler'
HELPER='com/dfsek/terra/addons/noise/samplers/noise/Stage772Permit'
C_SHA='26ac315095d14eacbc73fd8b091847c39bba1f7c618eaa4703bc905e7d884b2a'
NOISE='com/dfsek/terra/addons/noise/samplers/noise/NoiseFunction'
API='com/dfsek/terra/api/noise/NoiseSampler'
ORIGINAL='getNoiseRaw'
ACTIVE='stage772LazyCenter'
SHAPES={
'(JDD)D':dict(dims=2,total=346,length=745,locals=36,sha='242b02c73d55197bcda26fc5bbb3b9be592a3a3a3dd2ac9d2bbc55af9a4083c4',center=[21,23],divs={149:0,163:1},stores=[37,39,150,164],first=150,loads={273:0,274:1,292:0,298:1,336:1,342:0}),
'(JDDD)D':dict(dims=3,total=428,length=885,locals=46,sha='c2a8cea6001173ebadd13e7733df44783283e261b49875285c4ea7172bd4ed10',center=[25,27,29],divs={204:0,218:1,232:2},stores=[47,49,51,205,219,233],first=205,loads={348:0,349:1,350:2,368:0,374:1,380:2,418:1,424:0})}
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

def normal(q,m,i,remap=lambda i:i):
    pc,op,arg=m['ins'][i];a=bytes.fromhex(arg)
    positions={row[0]:k for k,row in enumerate(m['ins'])}
    if op in list(range(153,169))+[198,199,200,201]:
        return (op,remap(positions[pc+int.from_bytes(a,'big',signed=True)]))
    if op in (170,171):
        pad=(4-(pc+1)%4)%4
        default=struct.unpack_from('>i',a,pad)[0];default=remap(positions[pc+default])
        if op==170:
            lo,hi=struct.unpack_from('>ii',a,pad+4)
            targets=[remap(positions[pc+x]) for x in struct.unpack_from('>'+('i'*(hi-lo+1)),a,pad+12)]
            return (op,default,lo,hi,tuple(targets))
        count=struct.unpack_from('>i',a,pad+4)[0]
        pairs=struct.unpack_from('>'+('i'*(2*count)),a,pad+8)
        return (op,default,tuple((pairs[k],remap(positions[pc+pairs[k+1]])) for k in range(0,len(pairs),2)))
    if op in (18,19,20,178,179,180,181,182,183,184,185,186,187,189,192,193,197):
        n=1 if op==18 else 2
        return (op,q.ref(int.from_bytes(a[:n],'big')),a[n:].hex())
    return (op,arg)
def V(op,slot):return op,bytes([slot]).hex()
def REF(op,name):return op,name,''
def verify_original(q):
    assert q.fields['returnType'][0]==2 and q.fields['distanceFunction'][0]==2
    checks={}
    for d,s in SHAPES.items():
        m=q.methods[ORIGINAL+d]
        assert m['access']==1 and m['locals']==s['locals'] and not m['handlers']
        assert m['codeLen']==s['length'] and m['codeSHA']==s['sha'] and len(m['ins'])==s['total']
        for k,axis in s['divs'].items():
            assert normal(q,m,k)==(111,'') and normal(q,m,k+1)==V(57,s['center'][axis])
        observed_loads={i:s['center'].index(int(arg,16)) for i,(pc,op,arg) in enumerate(m['ins']) if op==24 and int(arg,16) in s['center']}
        observed_stores=[i for i,(pc,op,arg) in enumerate(m['ins']) if op==57 and int(arg,16) in s['center']]
        assert observed_loads==s['loads'] and observed_stores==s['stores']
        for axis,i in enumerate(s['stores'][:s['dims']]):
            assert normal(q,m,i-1)==((41,'') if axis==0 else V(24,3+axis*2))
        ords=[i for i in range(len(m['ins'])) if normal(q,m,i)==REF(182,C+'$ReturnType.ordinal:()I')]
        assert len(ords)==1
        switch=normal(q,m,ords[0]+1);assert switch[0]==170 and switch[2:4]==(0,14)
        # Exact center loads found only in NoiseLookup ordinal7, LocalNoiseLookup8, Angle14.
        ts=switch[-1];uses={}
        for i,axis in observed_loads.items():
            case=max(j for j,k in enumerate(ts) if k<=i);uses.setdefault(case,[]).append(axis)
        assert uses=={7:list(range(s['dims'])),8:list(range(s['dims'])),14:[1,0]}
        reads=[pc for pc,op,r in m['refs'] if op==180 and r.endswith('.frequency:D')]
        assert reads==([293,315,646,656,725,734] if s['dims']==2 else [389,411,433,776,786,796,865,874])
        checks[d]={'codeSHA':m['codeSHA'],'rawBytes':m['codeLen'],'instructions':len(m['ins']),'centerSlots':s['center'],'defaults':s['stores'][:s['dims']],'winningDivisions':s['divs'],'centerConsumers':uses,'frequencyFieldReadPCs':reads,'ordinalInstruction':ords[0]}
    return checks
def check_candidate(q,c):
    keys=set(q.methods)
    assert set(c.methods)==keys|{ACTIVE+d for d in SHAPES}
    assert q.fields==c.fields
    for name,m in q.methods.items():
        if name not in {ORIGINAL+d for d in SHAPES}:assert c.methods[name]['codeSHA']==m['codeSHA'] and c.methods[name]['access']==m['access']
    result={}
    for d,s in SHAPES.items():
        o=q.methods[ORIGINAL+d];w=c.methods[ORIGINAL+d];a=c.methods[ACTIVE+d]
        assert w['access']==o['access'] and w['locals']==o['locals'] and w['stack']==o['stack'] and not w['handlers']
        prefix=[REF(178,HELPER+'.ENABLED:Z'),(153,6+s['dims']),V(25,0),V(22,1)]
        prefix += [V(24,3+2*i) for i in range(s['dims'])]
        # ALOAD_0/LLOAD_1/DLOAD_3 are compact JVM encodings.
        prefix[2]=(42,'');prefix[3]=(31,'');prefix[4]=(41,'')
        prefix += [REF(183,C+'.'+ACTIVE+':'+d),(175,'')]
        assert len(prefix)==6+s['dims']
        assert [normal(c,w,i) for i in range(len(prefix))]==prefix
        assert len(w['ins'])==len(o['ins'])+len(prefix)
        assert [normal(c,w,i+len(prefix)) for i in range(len(o['ins']))]==[normal(q,o,i,lambda x:x+len(prefix)) for i in range(len(o['ins']))]
        assert a['access']==(2|4096) and a['locals']==s['locals']+2*s['dims']+1 and a['stack']==o['stack']+5 and not a['handlers']
        den=lambda axis:s['locals']+2*axis
        won=s['locals']+2*s['dims']
        initial=sum(([(15,''),V(57,den(axis))] for axis in range(s['dims'])),[])+[(3,''),V(54,won)]
        assert [normal(c,a,i) for i in range(len(initial))]==initial
        lengths={i:1 for i in range(s['total'])}
        lengths[s['first']]+=2
        for i in s['loads']:lengths[i]+=3
        ordinal=next(i for i in range(s['total']) if normal(q,o,i)==REF(182,C+'$ReturnType.ordinal:()I'))
        lengths[ordinal]+=3
        remap={};p=len(initial)
        for i in range(s['total']):remap[i]=p;p+=lengths[i]
        assert p==len(a['ins'])
        for i in range(s['total']):
            actual=[normal(c,a,k) for k in range(remap[i],remap[i]+lengths[i])]
            original=normal(q,o,i,lambda j:remap[j])
            expected=[V(57,den(s['divs'][i]))] if i in s['divs'] else [original]
            if i==s['first']:expected.extend([(4,''),V(54,won)])
            if i in s['loads']:expected.extend([V(24,den(s['loads'][i])),V(21,won),REF(184,HELPER+'.decode:(DDZ)D')])
            if i==ordinal:expected.extend([(89,''),V(21,won),REF(184,HELPER+'.observe:(IZ)V')])
            assert actual==expected,(d,i,expected,actual)
        # Explicit field-read order and callback call count exact even in active clone.
        assert [r for pc,op,r in o['refs'] if op in (179,180,181)]==[r for pc,op,r in a['refs'] if op in (179,180,181)]
        assert [r for pc,op,r in o['refs'] if r.startswith(API+'.noise:')]==[r for pc,op,r in a['refs'] if r.startswith(API+'.noise:')]
        result[d]={'wrapperRawInverse':True,'activeRawInverse':True,'activeInstructions':len(a['ins']),'activeCodeSHA':a['codeSHA'],'frequencyAndCallbackOrderPreserved':True}
    return result
def main(argv):
    raw=Path(argv[0]).read_bytes();assert H(raw)==OUTER
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        kit=z.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')
    assert H(kit)==INNER
    with zipfile.ZipFile(io.BytesIO(kit)) as z:
        assert z.testzip() is None
        jar=z.read(ADDON);assert H(jar)=='fcca49d956185af70a9cb59494f2b94bb6f76868799a5821274cfca0c7445402'
        expected={C+'.class':[ADDON],NOISE+'.class':[ADDON],API+'.class':[ADAPTER]};found={k:[] for k in expected}
        jars=[n for n in z.namelist() if n.endswith('.jar')];assert len(jars)==42
        for n in jars:
            with zipfile.ZipFile(io.BytesIO(z.read(n))) as j:
                for k in expected:
                    if k in j.namelist():found[k].append(n)
        assert found==expected
        config=collections.Counter()
        for n in z.namelist():
            if '/packs/' not in n or not n.endswith(('.yml','.yaml')):continue
            lines=z.read(n).decode('utf-8').splitlines()
            for i,l in enumerate(lines):
                m=re.fullmatch(r'(\s*)type:\s*CELLULAR\s*(?:#.*)?',l)
                if not m:continue
                indent=len(m[1]);ret='(default/inherited)'
                for nxt in lines[i+1:]:
                    if not nxt.strip() or nxt.strip().startswith('#'):continue
                    current=len(nxt)-len(nxt.lstrip())
                    if current<indent:break
                    if current==indent and (r:=re.fullmatch(r'\s*return:\s*(\w+)\s*(?:#.*)?',nxt)):ret=r[1];break
                config[ret]+=1
    with zipfile.ZipFile(io.BytesIO(jar)) as z:
        cellular=z.read(C+'.class');assert H(cellular)==C_SHA
        q=P(cellular).parse()
    result={'frozenArchive':OUTER,'frozenKit':INNER,'classOrigins':found,'originalClassSHA':C_SHA,'original':verify_original(q),'lexicalDirectCellularDeclarations':dict(config),'declarationsNotResolvedRuntimeCounts':True}
    if len(argv)==2:
        with zipfile.ZipFile(argv[1]) as z:
            assert z.testzip() is None;c=P(z.read(C+'.class')).parse()
        result['candidate']=check_candidate(q,c)
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main(sys.argv[1:])
