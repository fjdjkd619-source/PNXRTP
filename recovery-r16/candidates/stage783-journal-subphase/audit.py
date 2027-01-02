#!/usr/bin/env python3
"""Independent exact raw Stage783 journal/owner insertion audit; no native execution."""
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

def parse(b):
 p=8
 def take(k):
  nonlocal p
  v=int.from_bytes(b[p:p+k],'big');p+=k;return v
 u1=lambda:take(1);u2=lambda:take(2);u4=lambda:take(4)
 cp=[None]*u2();i=1
 while i<len(cp):
  t=u1()
  if t==1:
   ln=u2();cp[i]=(t,b[p:p+ln].decode(errors='replace'));p+=ln
  elif t in (3,4):cp[i]=(t,u4())
  elif t in (5,6):cp[i]=(t,take(8));i+=1
  elif t in (7,8,16,19,20):cp[i]=(t,u2())
  elif t in (9,10,11,12,17,18):cp[i]=(t,u2(),u2())
  elif t==15:cp[i]=(t,u1(),u2())
  else:raise ValueError(t)
  i+=1
 def c(k):
  e=cp[k];t=e[0]
  if t==1:return e[1]
  if t==7:return c(e[1])
  if t==12:return c(e[1])+c(e[2])
  if t in (9,10,11):return c(e[1])+'.'+c(e[2])
  if t in (17,18):return c(e[2])
  return str(e)
 p+=6;cnt=u2();p+=2*cnt
 def attributes():
  nonlocal p
  cnt=u2()
  for k in range(cnt):
   name=c(u2());l=u4();d=b[p:p+l];p+=l;yield name,d
 fields={}
 for _ in range(u2()):
  access=u2();nam=c(u2());desc=c(u2());fields[nam+desc]=(access,dict(attributes()))
 methods={}
 for _ in range(u2()):
  access=u2();nam=c(u2());desc=c(u2());attrs=dict(attributes())
  methods[nam+desc]=(access,attrs)
 return cp,fields,methods,c

J='org/powernukkitx/terra/crosschunk/journal/';F='org/powernukkitx/terra/crosschunk/finalize/'
C=J+'PlacementJournal';O=F+'OwnerPersistence779';HLP=F+'JournalPhases783'
POS='L'+J+'ChunkPos;';DIG='('+POS+')Ljava/lang/String;';READ='(Ljava/lang/String;'+POS+'Ljava/lang/String;)Z';ACK='(Ljava/lang/String;'+POS+'Ljava/lang/String;)J';ITER='('+POS+'L'+J+'PlacementDigest$RecordConsumer;)V'
FIN='(L'+O+'$Sample;Z)V'
PINS={C:'7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731',O:'aadeb6c7365a174432a315484b204fd410743a48cf5ade547a14dae054b4328f'}
# Exact raw bytecode PCs, no source reconstruction. Entries (pc, opcode, ref, before, after).
# A normal return uses ref None, before only.
LOCK='java/util/concurrent/locks/ReentrantLock.'
def L(pc,k):return(pc,182,LOCK+'lock:()V',k+'Lock',k+'Locked')
def U(pc,k):return(pc,182,LOCK+'unlock:()V',k+'Unlock',k+'Unlocked')
def R(pc,op,name):return(pc,op,None,name,None)
def A(pc,owner,n,d,a,b):return(pc,182,owner+'.'+n+':'+d,a,b)
APPSTATE='(L'+C+'$ChunkId;)L'+C+'$AppliedChunkState;'
SPECS={
C:{
 'placementDigestFor'+DIG:('939b11231413e839bd512f254228b4ba21438db0a4b64aa9000458fb97ebfb2a',36,[L(4,'pre'),A(13,C,'placementDigestForUnsafe',DIG,'preDigest','preDigestEnd'),U(21,'pre'),R(25,176,'preReturn'),U(31,'pre')]),
 'isChunkApplied'+READ:('02e77c4ca1af34b35771ed33d02d24ed466173258ab4e57ade06098d591b262c',87,[L(4,'read'),A(21,C,'readAppliedChunkState',APPSTATE,'readApplied','readAppliedEnd'),U(54,'read'),R(59,172,'readReturn'),U(81,'read')]),
 'appendChunkApplied'+ACK:('a13a1d7dde1496ce4d0ffc9af4bdb5de519904467b0909a7c030a79d97e67979',401,[L(51,'ack'),A(65,C,'placementDigestForUnsafe',DIG,'ackDigest','ackDigestEnd'),A(110,C,'readAppliedChunkState',APPSTATE,'ackApplied','ackAppliedEnd'),U(143,'ack'),R(148,173,'ackExisting'),A(262,J+'JournalShardedIndex','preflightBatch','(Ljava/util/List;)V','ackIndex','ackIndexEnd'),A(285,C,'appendFrame','([B)V','ackAppend','ackAppendEnd'),A(291,C,'appendEncodedToHistory','([B)V','ackHistory','ackHistoryEnd'),A(317,C,'writeAppliedChunkState','(L'+C+'$ChunkId;L'+C+'$AppliedChunkState;)V','ackWrite','ackWriteEnd'),U(383,'ack'),R(388,173,'ackNew'),U(395,'ack')]),
 'placementDigestForUnsafe'+DIG:('f556647bc948b20a5f7a051283629155071811f9d2a655d8d1faf6d809c9d98b',20,[A(6,J+'JournalTargetIndex','count','('+POS+')I','digestCount','digestCountEnd'),(16,184,J+'PlacementDigest.computeStreaming:('+POS+'IL'+J+'PlacementDigest$RecordSource;)Ljava/lang/String;','digestCompute','digestComputeEnd')]),
 'lambda$placementDigestForUnsafe$0'+ITER:('34be6a78ed3d87d1e5d7435f6cc7b1d044fafe1579c066cc5b1d4066279d0569',16,[A(12,J+'JournalTargetIndex','forEach','('+POS+'L'+J+'JournalTargetIndex$IdConsumer;)V','digestIterate','digestIterateEnd')])},
O:{'finish'+FIN:('3d1c8fdfea48761eec12eec7f98376adff471e5f0a013ead83761b20b1231791',215,[R(214,177,'flush')])}}
def check_original(q,name):
 out={}
 for k,(sha,length,specs) in SPECS[name].items():
  m=q.methods[k];assert m['codeSHA']==sha and m['codeLen']==length
  rows={pc:(op,arg) for pc,op,arg in m['ins']};refs={pc:(op,r) for pc,op,r in m['refs']}
  for pc,op,ref,before,after in specs:
   assert rows[pc][0]==op,(k,pc,rows[pc])
   if ref is not None:assert refs[pc]==(op,ref),(k,pc,refs[pc],ref)
  out[k]={'oldCodeSHA':sha,'oldCodeLength':length,'oldInstructionCount':len(m['ins']),'oldHandlers':m['handlers'],'anchors':specs}
 return out
def compare(old,new,name):
 a=P(old).parse();b=P(new).parse();o=check_original(a,name)
 ac,af,am,ar=parse(old);bc,bf,bm,br=parse(new)
 assert old[:8]==new[:8] and bc[:len(ac)]==ac and af==bf and am.keys()==bm.keys()
 diff={k for k in am if am[k]!=bm[k]};assert diff==set(SPECS[name])
 for k,(sha,length,specs) in SPECS[name].items():
  assert am[k][0]==bm[k][0] and {x:y for x,y in am[k][1].items() if x!='Code'}=={x:y for x,y in bm[k][1].items() if x!='Code'}
  left=a.methods[k];right=b.methods[k];assert right['stack']==left['stack'] and right['locals']==left['locals']
  d={p:(bef,aft) for p,op,ref,bef,aft in specs};remap={};expected=[];i=0
  for oi,(pc,op,arg) in enumerate(left['ins']):
   before,after=d.get(pc,(None,None))
   if before:expected.append((i,oi,before));remap[i]=oi;i+=1
   expected.append((i,oi,None));remap[i]=oi;i+=1
   if after:expected.append((i,oi,after));remap[i]=oi+1;i+=1
  assert i==len(right['ins']);remap[i]=len(left['ins'])
  for ni,oi,hook in expected:
   n=normal(b,right,ni,lambda x:remap[x])
   if hook is not None:assert n==(184,HLP+'.'+hook+':()V',''),(k,ni,hook,n)
   else:assert n==normal(a,left,oi),(k,ni,n,normal(a,left,oi))
  # Exception ranges and handler targets, after deleting exact observer instructions.
  def pc_idx(m):return {**{p:i for i,(p,_,_) in enumerate(m['ins'])},m['codeLen']:len(m['ins'])}
  x=pc_idx(left);y=pc_idx(right)
  assert [(x[s],x[e],x[t],typ) for s,e,t,typ in left['handlers']]==[(remap[y[s]],remap[y[e]],remap[y[t]],typ) for s,e,t,typ in right['handlers']],k
  # The old class version, raw CP prefix, untouched raw method attrs, normalized original Code/branch/handlers exact.
  o[k].update({'newCodeSHA':right['codeSHA'],'newCodeLength':right['codeLen'],'newInstructionCount':len(right['ins']),'originalInstructionInverse':True,'handlerInverse':True})
 return {'oldClassSHA':H(old),'newClassSHA':H(new),'unchangedRawMethods':len(am)-len(diff),'rawCPAppendCount':len(bc)-len(ac),'methods':o}
def main(base,new=None):
 with zipfile.ZipFile(base) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  data={n:z.read(n+'.class') for n in PINS}
 assert {n:H(b) for n,b in data.items()}==PINS
 if new is None:return {n:check_original(P(b).parse(),n) for n,b in data.items()}
 with zipfile.ZipFile(new) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  out={n:compare(b,z.read(n+'.class'),n) for n,b in data.items()}
 return out
if __name__=='__main__':
 assert len(sys.argv) in (2,3)
 print(json.dumps(main(sys.argv[1],sys.argv[2] if len(sys.argv)==3 else None),indent=2,sort_keys=True))
