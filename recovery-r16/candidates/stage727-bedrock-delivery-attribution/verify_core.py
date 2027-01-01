import zipfile,struct,hashlib
class R:
 def __init__(self,b):self.b=b;self.p=0
 def take(self,n):x=self.b[self.p:self.p+n];self.p+=n;return x
 def u1(self):return self.take(1)[0]
 def u2(self):return int.from_bytes(self.take(2),'big')
 def u4(self):return int.from_bytes(self.take(4),'big')
def readclass(b):
 r=R(b);assert r.u4()==0xcafebabe;r.take(4);n=r.u2();cp=[None]*n;i=1
 while i<n:
  t=r.u1()
  if t==1:cp[i]=(t,r.take(r.u2()).decode('utf-8','replace'))
  elif t in (3,4):cp[i]=(t,r.u4())
  elif t in (5,6):cp[i]=(t,r.take(8));i+=1
  elif t in (7,8,16,19,20):cp[i]=(t,r.u2())
  elif t in (9,10,11,12,17,18):cp[i]=(t,r.u2(),r.u2())
  elif t==15:cp[i]=(t,r.u1(),r.u2())
  else:raise ValueError(t)
  i+=1
 def utf(i):return cp[i][1]
 def desc(i):
  t,*a=cp[i]
  if t==1:return a[0]
  if t in (7,8,16,19,20):return utf(a[0])
  if t==12:return utf(a[0])+utf(a[1])
  if t in (9,10,11):return desc(a[0])+'.'+desc(a[1])
  if t in (17,18):return 'dynamic:'+str(a[0])+':'+desc(a[1])
  return str(cp[i])
 r.take(6);r.take(r.u2()*2)
 for _ in range(r.u2()):
  r.take(6)
  for _ in range(r.u2()):r.take(2);r.take(r.u4())
 methods={}
 for _ in range(r.u2()):
  af,n,d=[r.u2() for i in range(3)];n,d=utf(n),utf(d)
  for _ in range(r.u2()):
   attr=utf(r.u2());v=r.take(r.u4())
   if attr=='Code':
    a=R(v);a.take(4);bc=a.take(a.u4());methods[(n,d)]=bc
 return desc,methods
L={0x10:2,0x11:3,0x12:2,0x13:3,0x14:3,0x84:3,0xa9:2,0xb9:5,0xba:5,0xbc:2,0xc5:4,0xc8:5,0xc9:5}
for lo,hi,k in [(0x15,0x19,2),(0x36,0x3a,2),(0x99,0xa8,3),(0xb2,0xb8,3),(0xbb,0xbb,3),(0xbd,0xbd,3),(0xc0,0xc1,3),(0xc6,0xc7,3)]:
 for i in range(lo,hi+1):L[i]=k
def calls(desc,b):
 p=0;out=[]
 while p<len(b):
  o=b[p]
  if o in (0xb2,0xb3,0xb4,0xb5,0xb6,0xb7,0xb8,0xb9,0xba):out.append([p,hex(o),desc(int.from_bytes(b[p+1:p+3],'big'))])
  elif o in (0x12,0x13):out.append([p,hex(o),desc(int.from_bytes(b[p+1:p+(2 if o==0x12 else 3)],'big'))])
  elif o in (0xac,0xb0,0xb1,0xbf):out.append([p,hex(o),'return/throw'])
  if o in (0xaa,0xab):
   q=(p+4)&~3
   if o==0xaa: lo,hi=struct.unpack('>ii',b[q+4:q+12]);p=q+12+4*(hi-lo+1)
   else:n=struct.unpack('>i',b[q+4:q+8])[0];p=q+8+8*n
  elif o==0xc4:p+=6 if b[p+1]==0x84 else 4
  else:p+=L.get(o,1)
 assert p==len(b)
 return out
import sys,json,re, pathlib
def sha(x):return hashlib.sha256(x).hexdigest()
RELEVANT={
 'org/powernukkitx/Player':r'sendPacketAccepted|^sendChunk$|waitForAck|sendNetworkStackLatencyPacket|onAckReceive|flushOutbound',
 'org/powernukkitx/level/Level':r'trySendChunk|processChunkRequest',
 'org/powernukkitx/level/PlayerChunkManager':r'onLevelChunkSent|isSentChunk|sendChunk',
 'org/powernukkitx/NexuzChunkDeliveryPolicy':r'accepted|choose',
 'org/powernukkitx/network/Network':r'netherNetInitializer|initSession|<init>',
 'org/powernukkitx/network/nethernet/NetherNetServerInitializer':r'preInitChannel|createPeer',
 'org/powernukkitx/network/nethernet/NetherNetFrameCodec':r'encode',
 'org/powernukkitx/network/FlatBatchEncoder':r'write|flush',
 'org/powernukkitx/network/HoldableServerSession':r'sendPacket|flushHeld',
 'org/powernukkitx/network/FlushablePeer':r'flushQueued',
 'org/powernukkitx/network/process/handler/NetworkStackLatencyHandler':r'handle',
 'org/powernukkitx/network/process/handler/ClientCacheBlobStatusHandler':r'handle',
 'org/cloudburstmc/protocol/bedrock/BedrockPeer':r'sendPacket|onTick',
 'org/cloudburstmc/protocol/bedrock/BedrockSession':r'sendPacket',
 'org/cloudburstmc/protocol/bedrock/netty/BedrockBatchWrapper':r'getPackets|addPacket',
 'org/cloudburstmc/protocol/bedrock/netty/codec/compression/CompressionCodec':r'encode',
 'org/cloudburstmc/netty/channel/nethernet/NetherNetChannel':r'queuedBytes|countSent|segment|filterOutbound|^doWrite|updateWritability|watchBufferedAmount',
 'tel/schich/libdatachannel/DataChannel':r'sendMessage|bufferedAmount',
}
CORE703='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
CORE680='4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569'
def jar(path,digest):
 with open(path,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
 z=zipfile.ZipFile(path);assert len(z.namelist())==len(set(z.namelist()));return z
def main(argv):
 if len(argv) not in (2,3):raise SystemExit('usage: verify_core.py stage703-core.jar [stage680-core.jar]')
 z=jar(argv[1],CORE703);out={'coreSha256':CORE703,'classCount':len(z.namelist()),'methods':{}}
 for name,pattern in RELEVANT.items():
  b=z.read(name+'.class');d,m=readclass(b);out['methods'][name]={'classSha256':sha(b),'code':[{'method':n,'descriptor':s,'codeSha256':sha(bc),'codeHex':bc.hex(),'callRefs':calls(d,bc)} for (n,s),bc in m.items() if re.search(pattern,n,re.I)]}
 if len(argv)==3:
  old=jar(argv[2],CORE680);a={n:sha(old.read(n)) for n in old.namelist()};b={n:sha(z.read(n)) for n in z.namelist()}
  delta={'oldSha256':CORE680,'oldEntries':len(a),'newEntries':len(b),'added':sorted(b.keys()-a.keys()),'removed':sorted(a.keys()-b.keys()),'changed':{n:[a[n],b[n]] for n in sorted(a.keys()&b.keys()) if a[n]!=b[n]}}
  assert delta['oldEntries']==44351 and delta['newEntries']==44353 and set(delta['added'])=={'org/powernukkitx/NexuzActorLifecycleTrace.class','org/powernukkitx/level/ActorViewCleanup.class'} and not delta['removed'] and set(delta['changed'])=={'org/powernukkitx/level/PlayerChunkManager.class'}
  out['exactCoreDelta']=delta
 print(json.dumps(out,indent=2))
if __name__=='__main__':main(sys.argv)
