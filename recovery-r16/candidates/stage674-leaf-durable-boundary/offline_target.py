import tarfile,struct,hashlib,collections
import sys
P=sys.argv[1]
def crc(data):
 c=0xffffffff
 for v in data:c=table[(c^v)&255]^(c>>8)
 return c^0xffffffff
table=[]
for i in range(256):
 c=i
 for _ in range(8):c=(c>>1)^ (0x82f63b78 if c&1 else 0)
 table.append(c)
class R:
 def __init__(self,b):self.b=b;self.i=0
 def read(self,s):
  n=struct.calcsize(s);v=struct.unpack_from(s,self.b,self.i);self.i+=n;return v[0] if len(v)==1 else v
 def I(self):return self.read('>i')
 def L(self):return self.read('>q')
 def B(self):return self.read('>B')
 def data(self,n):self.i+=n;assert self.i<=len(self.b);return self.b[self.i-n:self.i]
 def str(self):return self.data(self.I()).decode()
def target(x,z): return x>>4==5 and z>>4==12
def read_wal(t):
 W=next(m for m in t.getmembers() if m.name.endswith('.wal'));f=t.extractfile(W)
 winners={};types=collections.Counter();records=[];ack=[];history=[];last=0;n=0
 while hdr:=f.read(8):
  magic,size=struct.unpack('>II',hdr);assert magic==0x50584a31
  data=f.read(size);tail=f.read(4);assert len(data)==size and len(tail)==4
  assert crc(data)==struct.unpack('>I',tail)[0]
  r=R(data);v,k,seq=r.B(),r.B(),r.L();assert v==4 and seq==last+1,(v,seq,last);last=seq;types[k]+=1
  world=r.str()
  if k==1:
   seed=r.L();ax,az=r.I(),r.I();feature,structure=r.str(),r.str();ox,oy,oz,rot,ordinal=r.I(),r.I(),r.I(),r.I(),r.L()
   key=hashlib.sha256('\x1f'.join(map(str,(world,seed,ax,az,feature,structure,ox,oy,oz,rot,ordinal))).encode()).hexdigest()
   count=r.I();local={}
   for _ in range(count):
    x,y,z,layer,sz=r.I(),r.I(),r.I(),r.B(),r.I();state=r.data(sz)
    if target(x,z): local[x,y,z,layer]=state
   if local:
    records.append((seq,ax,az,feature,structure,len(local)))
    for c,state in local.items():
     if c not in winners or key<winners[c][0]:winners[c]=(key,state,seq)
    history.append((seq,len(winners)))
  elif k in (2,3,4):
   x,z=r.I(),r.I()
   if (x,z)==(5,12):
    ack.append((seq,k,r.str() if k==4 else None))
  else:raise ValueError(k)
 print('WAL frames',types,'target records',len(records),'winners',len(winners),'target controls',ack)
 print('target history',history[-30:]);print('target record summary',records[-20:])
 return winners
with tarfile.open(P) as t:w=read_wal(t)
import tarfile,struct,zlib
import sys
P=sys.argv[1]
def vi(b,i):
 n=0;s=0
 while True:
  x=b[i];i+=1;n|=(x&127)<<s;s+=7
  if x<128:return n,i
def handle(b,i):
 a,i=vi(b,i);s,i=vi(b,i);return (a,s),i
def readblock(b,h):
 a,s=h;r=b[a:a+s];typ=b[a+s]
 if typ==0:return r
 if typ==2:return zlib.decompress(r)
 if typ==4:return zlib.decompress(r,-15)
 raise ValueError(typ)
def parseblock(b):
 n=struct.unpack_from('<I',b,len(b)-4)[0];end=len(b)-4*(n+1);i=0;k=b''
 while i<end:
  share,i=vi(b,i);ns,i=vi(b,i);nv,i=vi(b,i)
  k=k[:share]+b[i:i+ns];i+=ns;v=b[i:i+nv];i+=nv
  yield k,v
 assert i==end,(i,end)

targetkey=struct.pack('<ii',5,12)
latest={}
def add(k,value,seq,kind,source):
 if not k.startswith(targetkey):return
 if len(k)<9 or k[8]!=47:return
 assert len(k)==10,(len(k),k.hex())
 y=struct.unpack('b',k[9:])[0]
 if y not in latest or seq>latest[y][0]:latest[y]=(seq,kind,value,source)
def records(log):
 pending=b''
 for off in range(0,len(log),32768):
  block=log[off:off+32768];i=0
  while i+7<=len(block):
   c,n,k=struct.unpack_from('<IHB',block,i);i+=7
   if n==0 and k==0:break
   b=block[i:i+n];i+=n;assert len(b)==n
   cc=crc(bytes([k])+b);assert (((cc>>15)|(cc<<17)) +0xa282ead8)&0xffffffff==c,(off,i)
   if k==1:assert not pending;yield b
   elif k==2:assert not pending;pending=b
   elif k==3:assert pending;pending+=b
   elif k==4:assert pending;yield pending+b;pending=b''
   else:raise ValueError(k)
 assert not pending
def manifest(data):
 print('manifest record sizes',[len(x) for x in records(data)])
with tarfile.open(P) as t:
 for m in t:
  name=m.name
  if not name.startswith('worlds/world/db/'):continue
  if name.endswith('.ldb'):
   b=t.extractfile(m).read();_,i=handle(b,len(b)-48);h,i=handle(b,i)
   for k,v in parseblock(readblock(b,h)):
    x,_=handle(v,0)
    for k,v in parseblock(readblock(b,x)):
     seqkind=struct.unpack('<Q',k[-8:])[0];add(k[:-8],v,seqkind>>8,seqkind&255,name)
  if name.endswith('.log'):
   for batch in records(t.extractfile(m).read()):
    seq,n=struct.unpack_from('<QI',batch);i=12
    for j in range(n):
     k=batch[i];i+=1;size,i=vi(batch,i);key=batch[i:i+size];i+=size
     val=b''
     if k==1:size,i=vi(batch,i);val=batch[i:i+size];i+=size
     elif k!=0:raise ValueError(k)
     add(key,val,seq+j,k,name)
    assert i==len(batch),(i,len(batch))
  if 'MANIFEST-' in name:manifest(t.extractfile(m).read())
print('target latest raw sections',[(k,v[0],v[1],len(v[2]),v[3].split('/')[-1]) for k,v in sorted(latest.items())])

def nbt(b,i,t=None):
 if t is None:
  t=b[i];i+=1;assert t==10;_,i=nstr(b,i)
 if t==1:return struct.unpack_from('b',b,i)[0],i+1
 if t==2:return struct.unpack_from('<h',b,i)[0],i+2
 if t==3:return struct.unpack_from('<i',b,i)[0],i+4
 if t==4:return struct.unpack_from('<q',b,i)[0],i+8
 if t==8:return nstr(b,i)
 if t==10:
  d={}
  while (tp:=b[i])!=0:
   i+=1;n,i=nstr(b,i);val,i=nbt(b,i,tp);assert n not in d;d[n]=val
  return d,i+1
 raise ValueError(t)
def nstr(b,i):
 n=struct.unpack_from('<H',b,i)[0];i+=2;return b[i:i+n].decode(),i+n
def sections(raw,y):
 i=0;v,la=raw[:2];sy=struct.unpack('b',raw[2:3])[0];i=3
 assert v==9 and 1<=la<=2 and sy==y
 ds=[]
 for l in range(la):
  header=raw[i];i+=1;bits=header>>1;assert header&1==0 and bits in [0,1,2,3,4,5,6,8,16]
  if bits:
   per=32//bits;n=(4096+per-1)//per
   words=struct.unpack_from('<'+'I'*n,raw,i);i+=n*4
   size=struct.unpack_from('<I',raw,i)[0];i+=4
   indices=[(words[j//per]>>(j%per*bits))&((1<<bits)-1) for j in range(4096)]
  else:size=1;indices=[0]*4096
  pal=[]
  for j in range(size):
   tag,i=nbt(raw,i);assert 'name' in tag and 'states' in tag and 'version' in tag
   pal.append((tag['name'],tag['states']))
  assert max(indices)<size
  ds.append([pal[j] for j in indices])
 assert i==len(raw),(i,len(raw))
 return ds
sec={k:sections(v[2],k) for k,v in latest.items() if v[1]==1}
def canon(b):
 r=R(b);assert r.B()==1
 def st():return r.data(r.read('>H')).decode()
 ident=st();n=r.read('>H');d={}
 for j in range(n):
  name=st();kind=r.B();val=st()
  if kind==0:assert val in ('true','false');val=(val=='true')
  elif kind==1:val=int(val)
  else:assert kind==2
  d[name]=val
 assert r.i==len(b)
 return ident,d
air=('minecraft:air',{})
diff=[];summary=collections.Counter()
wantmd=hashlib.sha256()
for c,(key,state,seq) in sorted(w.items(),key=lambda kv:(((kv[0][1]+64)*256+(kv[0][0]&15)*16+(kv[0][2]&15))*2)+kv[0][3]):
 x,y,z,l=c;val=canon(state)
 i=(((y+64)*256+(x&15)*16+(z&15))*2)+l
 wantmd.update(struct.pack('>II',i,len(state)));wantmd.update(state)
 data=sec.get(y//16,[])
 got=data[l][((x&15)<<8)+((z&15)<<4)+(y&15)] if l<len(data) else air
 if val!=got:
  diff.append((c,val,got,seq));summary[(val[0],got[0])]+=1
print('expected exact canonical hash',wantmd.hexdigest(),'structural raw differences',len(diff),'types',summary)
print('differences',diff[:50])

assert len(diff)==27
assert all(c[1][1].get('minecraft:cardinal_direction','').lower()==c[2][1].get('minecraft:cardinal_direction','') for c in diff[:-1])
assert diff[-1][0]==(80,66,192,0) and diff[-1][1][1]=={'persistent_bit':False,'update_bit':False} and diff[-1][2][1]=={'persistent_bit':0,'update_bit':1}
observed=hashlib.sha256()
for c,(key,state,seq) in sorted(w.items(),key=lambda kv:(((kv[0][1]+64)*256+(kv[0][0]&15)*16+(kv[0][2]&15))*2)+kv[0][3]):
 x,y,z,l=c
 if c==diff[-1][0]:
  assert state.endswith(b'\x00\x05false')
  state=state[:-7]+b'\x00\x04true'
  assert canon(state)==('minecraft:spruce_leaves',{'persistent_bit':False,'update_bit':True})
 i=(((y+64)*256+(x&15)*16+(z&15))*2)+l
 observed.update(struct.pack('>II',i,len(state)));observed.update(state)
print('canonical raw SHA256 with exact native directional enum inverse',observed.hexdigest())
