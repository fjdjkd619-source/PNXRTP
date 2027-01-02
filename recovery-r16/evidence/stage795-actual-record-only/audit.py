#!/usr/bin/env python3
"""Independent Stage795 stopped artifact audit, in-memory only, Linux Abseil CRC32C."""
import collections,ctypes,gzip,hashlib,io,json,struct,sys,zipfile,zlib
H=lambda b:hashlib.sha256(b).hexdigest()
NAME="3dc527de56b0b5c2f3e7925c5edd5de85fdf79ff931a36ce64f256ed2be90c84.pnxterra.wal"
WORLD=b"world|999|dimension=0"
lib=ctypes.CDLL("libabsl_crc32c.so.20240722")
crc=lib._ZN4absl7debian713ComputeCrc32cENS0_11string_viewE;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
def run(raw):
 assert len(raw)==72712629 and H(raw)=="d31dc44f8e82682d8f164e8c7dcb32dbdf49f892459b049ccacff69cde05a0d7"
 z=zipfile.ZipFile(io.BytesIO(raw)); assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 def read(arm,suffix):return gzip.decompress(z.read(arm+"-authority/"+NAME+suffix+".gz"))
 policy=read('off','.generation-policy')
 assert H(policy)=="fe12bb22923b896d2d2bc6bb66d42d81068fef17570cbc16e0be9112ef9369bf" and policy==read('on','.generation-policy')==read('cold','.generation-policy')
 def scan(wal,initial):
  pos=0;seq=initial;types=collections.Counter();ack={};start=set();maxlen=0; logical=bytearray()
  while pos<len(wal):
   magic,n=struct.unpack_from(">II",wal,pos);assert magic==0x50584A31 and n>=10
   b=wal[pos+8:pos+8+n];assert len(b)==n and crc(b,n)==struct.unpack_from(">I",wal,pos+8+n)[0]
   version,kind,cur=struct.unpack_from(">BBQ",b);seq+=1
   assert version==4 and cur==seq;types[kind]+=1;maxlen=max(maxlen,n)
   logical.extend(b[1:])
   if kind in (2,3,4):
    size=struct.unpack_from(">I",b,10)[0];assert b[14:14+size]==WORLD
    x,y=struct.unpack_from(">ii",b,14+size);p=22+size
    if kind==3:assert (x,y) not in start;start.add((x,y))
    if kind==4:
     assert (x,y) not in ack and struct.unpack_from(">I",b,p)[0]==64 and len(b)==p+68
     ack[(x,y)]=(cur,b[p+4:].decode())
    else:assert len(b)==p
   pos+=12+n
  assert pos==len(wal)
  return seq,types,ack,start,maxlen,logical
 original=read('off','')
 assert len(original)==186107690 and H(original)=="b04bc1c0bb92d9f1f8c250b13c543560cafcde27c7fda1b6b34baf76666a1968"
 seq,t,a,s,m,logical=scan(original,0)
 assert seq==450021 and t=={1:444669,2:1973,3:1974,4:1405} and len(a)==1405 and m==243902
 assert (1000000,1000000) not in s and len(logical)==180257417 and H(logical)=="785ccb1aab60e6fdfc1cafbf2b154626dcc9bdbbb1c6728852da0a7a83050b9b"
 ackMap={f"{x},{y}":(WORLD.decode(),digest) for (x,y),(seq,digest) in a.items()}
 assert H(json.dumps(ackMap,sort_keys=True,separators=(',',':')).encode())=="1cd406f20e3635ee39fc06bcedb1d108a55df89ff1a60f9b8eff1a023bb18567"
 tail=read('on','');assert tail==read('cold','') and len(tail)==55
 seq,t2,a2,s2,m2,lt=scan(tail,450021)
 assert seq==450022 and t2=={3:1} and not a2 and s2=={(1000000,1000000)}
 def body(raw,version,n):
  magic,v,size=struct.unpack_from(">III",raw);assert (magic,v)==(0x50584350,version) and size+44==len(raw)
  assert hashlib.sha256(raw[:-32]).digest()==raw[-32:]
  data=raw[12:-32]
  if version==2:
   dec=zlib.decompressobj();data=dec.decompress(data)+dec.flush();assert dec.eof and not dec.unused_data and not dec.unconsumed_tail
  assert struct.unpack_from(">qi",data)==(n,n)
  return data[12:]
 cp=read('on','.checkpoint');assert cp==read('cold','.checkpoint') and H(cp)=="d7e9aa437e2b12a8d9f0f3aa852f8d7dffa5382b7c3211f7e8d4c36ea6ebc4f4"
 cpl=body(cp,2,450021);assert cpl==logical # actual bytes, not hash only
 export=gzip.decompress(z.read('cold-authority/stage795-cold-logical-export.checkpoint.gz'))
 cl=body(export,1,450022);assert cl[:len(logical)]==logical and cl[len(logical):]==lt
 assert H(export)=="84526455e7711fb235e90b5c4213862bb6f8cec2dab093964f7b60d8b7695a48"
 for arm in ('off','on','cold'):
  assert z.read(arm+'.exit')==b'0\n'
  ev=dict(line.split() for line in z.read(arm+'.memory-events').decode().splitlines()); assert ev['oom']==ev['oom_kill']=='0'
 off=z.read('off.log').decode();on=z.read('on.log').decode();cold=z.read('cold.log').decode()
 assert 'actual=1047776137 target=1047776137' in off and 'actual=1047776137 target=1047776137' in on
 assert 'requested=1111490560, available=1047754801' in off
 assert 'events=450,021 maximum=243,901 heapBytes=82,718,528' in on
 assert 'Canonical ordered history checkpoint published without external sort at watermark 450,021' in on
 assert 'STAGE795_COLD_ACK_EXACT count=1405' in cold and 'sameCopiedAuthority=true newProcess=true notNative=true' in cold
 return {'artifactSHA':H(raw),'artifactBytes':len(raw),'artifactMembers':len(z.namelist()),'zipCRC':True,'originalFramesCRC32C':450021,'originalLogicalBytesDirectEquality':len(logical),'coldExportOriginalPlusSingleDiagnosticDirectEquality':len(cl),'sameColdAuthorityPhysicalBytes':True,'ackCount':len(a),'singleTailCRC32C':True,'checkpointBytes':len(cp),'checkpointSHA':H(cp),'tailSHA':H(tail),'coldExportSHA':H(export),'policySHA':H(policy),'memoryPeakByArm':{arm:int(z.read(arm+'.memory-peak')) for arm in ('off','on','cold')},'artifactMemberSHA256':{i.filename:H(z.read(i)) for i in z.infolist()},'nativeWorld':False,'releaseAccepted':False}
if __name__=="__main__":
 print(json.dumps(run(open(sys.argv[1],"rb").read()),indent=2))
