#!/usr/bin/env python3
"""Stage777 exact JVM class surgery, raw opcode/CP/handler/frame inverse. No native run."""
import importlib.util,sys,pathlib,zipfile,struct,hashlib,copy,json
Q=pathlib.Path(__file__).resolve().parents[2]/'evidence/stage773b-independent-raw-bytecode-proof/rawcomp.py'
spec=importlib.util.spec_from_file_location('raw',Q);raw=importlib.util.module_from_spec(spec);spec.loader.exec_module(raw)
R=raw.R;CF=raw.CF;need=raw.need;h=raw.h
C='org/powernukkitx/level/PlayerChunkManager';P=C+'.class';H='org/powernukkitx/level/Stage777PublisherProbe';CORE='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02';PCM='3f5539749918d335f8b98bf68f59584cae50c230241ca431745dcd5d3525668c'
SEND=('sendChunk','()V');TICK=('tick','()V');ACTIVE=('stage777Active','()V');DISPATCH=('stage777Dispatch','()V')
def U(n):return struct.pack('>H',n)
def I(n):return struct.pack('>I',n)
def S(n):return struct.pack('>h',n)
def O(n):return bytes([n])
class Editor:
 def __init__(self,b):
  self.cf=CF(b);r=R(b);self.header=r.take(8);n=r.u2();self.entries=[None]
  for x in self.cf.cp[1:]:
   if x is None:self.entries.append(None);continue
   p=r.p;t=r.u1();need(t==x[0],'cp tag')
   if t==1:r.take(r.u2())
   else:r.take({3:4,4:4,5:8,6:8,7:2,8:2,9:4,10:4,11:4,12:4,15:3,16:2,17:4,18:4,19:2,20:2}[t])
   self.entries.append(r.b[p:r.p])
  need(len(self.entries)==n,'cp size')
  start=r.p;r.take(6);r.take(2*r.u2())
  for _ in range(r.u2()):self.skip_member(r)
  self.prefix=r.b[start:r.p];self.methods=[]
  for _ in range(r.u2()):
   p=r.p;self.skip_member(r);self.methods.append(r.b[p:r.p])
  self.tail=r.b[r.p:]
 @staticmethod
 def skip_member(r):
  r.take(6)
  for _ in range(r.u2()):r.take(2);r.take(r.u4())
 def cp(self,b):
  try:return self.entries.index(b)
  except ValueError:self.entries.append(b);return len(self.entries)-1
 def utf(self,s):
  b=s.encode();return self.cp(b'\x01'+U(len(b))+b)
 def cls(self,s):return self.cp(b'\x07'+U(self.utf(s)))
 def nat(self,n,d):return self.cp(b'\x0c'+U(self.utf(n))+U(self.utf(d)))
 def ref(self,tag,owner,n,d):return self.cp(O(tag)+U(self.cls(owner))+U(self.nat(n,d)))
 def call(self,n,d='()V'):return b'\xb8'+U(self.ref(10,H,n,d))
 def output(self):return self.header+U(len(self.entries))+b''.join(e or b'' for e in self.entries)+self.prefix+U(len(self.methods))+b''.join(self.methods)+self.tail
 def key(self,m):return self.cf.utf(int.from_bytes(m[2:4],'big')),self.cf.utf(int.from_bytes(m[4:6],'big'))
 def member(self,key,access,attrs):
  return U(access)+U(self.utf(key[0]))+U(self.utf(key[1]))+U(len(attrs))+b''.join(U(self.utf(k))+I(len(v))+v for k,v in attrs.items())
def decode(cf,attrs):
 r=R(attrs['Code']);ms=r.u2();ml=r.u2();code=r.take(r.u4())
 rows,norm,target=raw.insns(cf,code);eh=[tuple(r.u2() for _ in range(4)) for i in range(r.u2())];nested=cf.attrs_of(r);r.done();return ms,ml,code,rows,eh,nested
def codeattr(e,ms,ml,code,eh,nested):
 return U(ms)+U(ml)+I(len(code))+code+U(len(eh))+b''.join(b''.join(U(x) for x in row) for row in eh)+U(len(nested))+b''.join(U(e.utf(k))+I(len(v))+v for k,v in nested.items())
# Before/after insertion indexed by exact raw original instruction ordinal.
# All original values duplicated untouched, or hook runs only after a successful original side effect.
AFTER={2:('entryEmpty','(Z)V',True),5:('cacheBlocked','(Z)V',True),9:('grant','(I)V',True),29:('dequeued','()V',False),33:('first','(Ljava/lang/Object;)V',True),50:('nullRequeue','()V',False),59:('outsideDeferred','()V',False),91:('tryResult','(Z)V',True),102:('sameDeferred','()V',False),118:('changedRequeue','()V',False),131:('reenqueued','()V',False),157:('reenqueued','()V',False)}
BEFORE={105:('notSame','()V',False),143:('unused','(I)V',True),169:('unused','(I)V',True)}
def injection(e,entry):
 if entry is None:return b''
 name,desc,dup=entry;return (b'\x59' if dup else b'')+e.call(name,desc)
def frame_reloc(cf,bytes_,mapping):
 r=R(bytes_);out=U(r.u2());count=int.from_bytes(out,'big');previous=-1;newprev=-1
 def typ():
  t=r.u1()
  if t==7:return O(t)+U(r.u2())
  if t==8:return O(t)+U(mapping[r.u2()])
  need(t<=6,'verification type');return O(t)
 for _ in range(count):
  tag=r.u1();vt=b''
  if tag<=63:delta=tag;k='same'
  elif tag<=127:delta=tag-64;k='one';vt=typ()
  elif tag==247:delta=r.u2();k='one';vt=typ()
  elif 248<=tag<=250:delta=r.u2();k='chop'
  elif tag==251:delta=r.u2();k='same'
  elif 252<=tag<=254:delta=r.u2();k='append';vt=b''.join(typ() for i in range(tag-251))
  elif tag==255:
   delta=r.u2();k='full';n=r.u2();vt=U(n)+b''.join(typ() for i in range(n));n=r.u2();vt+=U(n)+b''.join(typ() for i in range(n))
  else:raise AssertionError(tag)
  previous+=delta+1;new=mapping[previous];d=new-newprev-1;newprev=new;need(d>=0,'frame delta')
  if k=='same':out+=(O(d) if d<=63 else O(251)+U(d))
  elif k=='one':out+=(O(64+d) if d<=63 else O(247)+U(d))+vt
  else:out+=O(tag)+U(d)+vt
 r.done();return out
def transform(b):
 e=Editor(b);cf=e.cf;need(h(b)==PCM,'exact frozen PCM');need(cf.methods[TICK][0]&0x20,'tick synchronized')
 acc,attrs=cf.methods[SEND];ms,ml,orig,rows,eh,nested=decode(cf,attrs)
 need(len(rows)==173 and h(orig)=='9dc8739753b2a287354ca9f8293e60ca548877a85149b5b7e7cce159d1049a05','send exact raw')
 before={i:injection(e,x) for i,x in BEFORE.items()};after={i:injection(e,x) for i,x in AFTER.items()}
 mapping={};positions={};size=0
 for i,(p,o,c,a,x) in enumerate(rows):
  need(o not in (0xaa,0xab,0xc8,0xc9),'unexpected switch/wide branch')
  mapping[p]=size;size+=len(before.get(i,b''));positions[i]=size;size+=len(bytes.fromhex(x))+len(after.get(i,b''))
 mapping[len(orig)]=size
 clone=b'';removed=[]
 for i,(p,o,c,a,x) in enumerate(rows):
  pre=before.get(i,b'');post=after.get(i,b'');clone+=pre
  if o in raw.BR2:
   clone+=O(o)+S(mapping[a[0][1]]-positions[i])
  else:clone+=bytes.fromhex(x)
  clone+=post
 eh2=[(mapping[a],mapping[z],mapping[d],t) for a,z,d,t in eh]
 need(set(nested)<= {'LineNumberTable','LocalVariableTable','LocalVariableTypeTable','StackMapTable'},'unexpected code metadata')
 cloneattrs={k:v for k,v in attrs.items() if k!='Code'}
 cloneattrs['Code']=codeattr(e,ms+1,ml,clone,eh2,{'StackMapTable':frame_reloc(cf,nested['StackMapTable'],mapping)})
 e.methods.append(e.member(ACTIVE,acc|0x1000,cloneattrs))
 # Tick changes only the original call operand at PC84.
 ti,ta=cf.methods[TICK];tms,tml,tc,tr,te,tn=decode(cf,ta)
 need(h(tc)=='3732e13ae0bac68dbde174f80bfc4989f4daeddd9afba9dba21064950d7d7203' and len(tr)==46,'tick exact')
 need(tc[84]==0xb6,'tick invocation')
 t2=tc[:85]+U(e.ref(10,C,DISPATCH[0],'()V'))+tc[87:]
 ix=next(i for i,m in enumerate(e.methods) if e.key(m)==TICK)
 e.methods[ix]=e.member(TICK,ti,{**ta,'Code':codeattr(e,tms,tml,t2,te,tn)})
 # if begin returns false, call frozen sendChunk exactly once; true path calls clone
 # with a catch-all solely for diagnostic cleanup then rethrows identical throwable.
 b0=b'\x2a\xb4'+U(e.ref(9,C,'player','Lorg/powernukkitx/Player;'))+e.call('begin','(Lorg/powernukkitx/Player;)Z')
 b1=b'\x2a\xb7'+U(e.ref(10,C,ACTIVE[0],'()V'))
 b2=b'\x04'+e.call('finish','(Z)V')+b'\xb1'
 handler=b'\x4c\x03'+e.call('finish','(Z)V')+b'\x2b\xbf'
 fallback=b'\x2a\xb7'+U(e.ref(10,C,SEND[0],'()V'))+b'\xb1'
 start=len(b0)+3;end=start+len(b1);hp=end+len(b2);fp=hp+len(handler)
 dispatch=b0+b'\x99'+S(fp-len(b0))+b1+b2+handler+fallback
 # Initial locals are this. Handler frame stack=Throwable, fallback frame stack=empty.
 maps=U(2)+O(247)+U(hp)+O(7)+U(e.cls('java/lang/Throwable'))+O(251)+U(fp-hp-1)
 e.methods.append(e.member(DISPATCH,0x1002,{'Code':codeattr(e,2,2,dispatch,[(start,end,hp,0)],{'StackMapTable':maps})}))
 result=e.output();proof(b,result);return result
def canon_member(cf,key):return raw.method(cf,key,cf.methods[key])[0]
def proof(old,new):
 a=CF(old);b=CF(new)
 need(set(b.methods)==set(a.methods)|{ACTIVE,DISPATCH},'method set')
 need(a.fields==b.fields and a.attrs==b.attrs and a.interfaces==b.interfaces and a.this==b.this and a.super==b.super,'class metadata exact')
 for k in a.methods:
  if k!=TICK:need(a.methods[k]==b.methods[k],'raw original method exact '+str(k))
 o=canon_member(a,TICK);n=canon_member(b,TICK);expected=copy.deepcopy(o)
 inst=expected['instructions'];repl=n['instructions'][44]
 def utfify(t):
  if isinstance(t,tuple):
   if len(t)==2 and t[0]==1:return bytes.fromhex(t[1]).decode()
   return tuple(map(utfify,t))
  return t
 need(utfify(repl)==(0xb6,((10,(7,C),(12,DISPATCH[0],'()V')),)),'tick dispatch only')
 inst[44]=repl;need(expected==n,'tick exact inverse')
 orig=canon_member(a,SEND);active=canon_member(b,ACTIVE)
 # Independently consume the actual injected sequence, verify each hook and remap actual target ordinals.
 rows=active['instructions'];original=orig['instructions'];j=0;mapord={};ret=[]
 def takehook(entry):
  nonlocal j
  if entry is None:return
  name,desc,dup=entry
  if dup:need(rows[j]==(0x59,()),'hook DUP');j+=1
  need(utfify(rows[j])==(0xb8,((10,(7,H),(12,name,desc)),)),'exact hook '+name);j+=1
 for i,_ in enumerate(original):
  mapord[j]=i;takehook(BEFORE.get(i));mapord[j]=i;ret.append(rows[j]);j+=1;takehook(AFTER.get(i))
 need(j==len(rows),'unconsumed clone instructions');mapord[j]=len(original)
 def norm(x):
  if isinstance(x,tuple):
   if len(x)==2 and x[0] in ('target','uninit'):return (x[0],mapord[x[1]])
   return tuple(norm(v) for v in x)
  return x
 need([norm(x) for x in ret]==original,'active original opcode/CP/branch inverse')
 need([(mapord[s],mapord[e],mapord[t],v) for s,e,t,v in active['handlers']]==orig['handlers'],'active original exception inverse')
 need([(mapord[k],norm(l),norm(s)) for k,l,s in active['stackMap']]==orig['stackMap'],'active original stackmap inverse')
 need(active['maxLocals']==orig['maxLocals'] and active['maxStack']==orig['maxStack']+1 and active['metadata']==orig['metadata'] and active['otherCodeAttributes']==orig['otherCodeAttributes'],'active metadata')
 d=canon_member(b,DISPATCH)
 expect=[
 (0x2a,()),(0xb4,((9,(7,C),(12,'player','Lorg/powernukkitx/Player;')),)),
 (0xb8,((10,(7,H),(12,'begin','(Lorg/powernukkitx/Player;)Z')),)),(0x99,(('target',14),)),
 (0x2a,()),(0xb7,((10,(7,C),(12,ACTIVE[0],'()V')),)),(0x04,()),
 (0xb8,((10,(7,H),(12,'finish','(Z)V')),)),(0xb1,()),(0x4c,()),(0x03,()),
 (0xb8,((10,(7,H),(12,'finish','(Z)V')),)),(0x2b,()),(0xbf,()),
 (0x2a,()),(0xb7,((10,(7,C),(12,SEND[0],'()V')),)),(0xb1,())]
 need([utfify(x) for x in d['instructions']]==expect,'dispatch branch/finish/rethrow exact')
 need(d['handlers']==[(4,6,9,None)] and d['stackMap']==[(9,(('object',C),),(('object','java/lang/Throwable'),)),(14,(('object',C),),())],'dispatch handler/frame exact')
 print('P121_STAGE777_RAW_INVERSE_PASS originalMethods='+str(len(a.methods))+' tick=1 cloneOriginalInstructions=173 hooks=16 handlers=2 classMetadata=true')
if __name__=='__main__':
 p=pathlib.Path(sys.argv[1]);need(h(p.read_bytes())==CORE,'exact core')
 with zipfile.ZipFile(p) as z:out=transform(z.read(P))
 dest=pathlib.Path(sys.argv[2])/P;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(out);print('PCM_CANDIDATE_SHA='+h(out))
