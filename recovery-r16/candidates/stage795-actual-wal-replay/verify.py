#!/usr/bin/env python3
"""Stage795 actual retained WAL record-only proof; no world/LevelDB/native access."""
import collections,ctypes,gzip,hashlib,io,json,pathlib,shutil,struct,sys,zipfile,zlib,re
SHA="28769c1a30a08f4e00b2464571ff82961b16f487c25c484f55e5bfcd5953a3e7"
WAL_SHA="b04bc1c0bb92d9f1f8c250b13c543560cafcde27c7fda1b6b34baf76666a1968"
POLICY_SHA="fe12bb22923b896d2d2bc6bb66d42d81068fef17570cbc16e0be9112ef9369bf"
WORLD="world|999|dimension=0"
NAME="3dc527de56b0b5c2f3e7925c5edd5de85fdf79ff931a36ce64f256ed2be90c84.pnxterra.wal"
TYPES={1:444669,2:1973,3:1974,4:1405}
DIAG=(1000000,1000000)
N=450021
def sha(x):return hashlib.sha256(x).hexdigest()
def file_sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def crcfunc(path):
 lib=ctypes.CDLL(str(path));f=lib.crc32c;f.argtypes=[ctypes.c_char_p,ctypes.c_size_t];f.restype=ctypes.c_uint32;return f
def readn(f,n):
 b=f.read(n);assert len(b)==n,(len(b),n);return b
def string(f):
 n=struct.unpack('>i',readn(f,4))[0];assert 0<n<=1048576;return readn(f,n).decode()
def wal(path,crc,start=1):
 total=0;seq=start-1;kinds=collections.Counter();ack={};start_keys=set();logical=hashlib.sha256();maxlen=0;stored=[]
 with path.open('rb') as f:
  while True:
   head=f.read(8)
   if not head:break
   assert len(head)==8;magic,size=struct.unpack('>II',head);assert magic==0x50584A31 and 10<=size<=64*1024*1024
   data=readn(f,size);expected=struct.unpack('>I',readn(f,4))[0]
   assert crc(data,size)==expected,seq
   v,t,s=struct.unpack_from('>BBQ',data,0);seq+=1
   assert v==4 and t in TYPES and s==seq
   kinds[t]+=1;total+=12+size;maxlen=max(maxlen,size)
   logical.update(data[1:])
   if t in (2,3,4):
    q=io.BytesIO(data[10:]);world=string(q);assert world==WORLD;x,z=struct.unpack('>ii',readn(q,8))
    if t==4:
     d=string(q);assert re.fullmatch('[a-f0-9]{64}',d) and (x,z) not in ack
     ack[(x,z)]=(s,d)
    if t==3:
     assert (x,z) not in start_keys;start_keys.add((x,z))
    assert q.read()==b''
   if start>N:stored.append(data)
 assert total==path.stat().st_size
 return {"seq":seq,"types":dict(kinds),"ack":ack,"starts":start_keys,"logical":logical.hexdigest(),"max":maxlen,"bytes":total,"stored":stored}
def mapsha(acks):
 m={f'{x},{z}':(WORLD,d) for (x,z),(s,d) in acks.items()}
 return sha(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def prepare(archive,root,crc,proof_file):
 assert archive.stat().st_size==27562878 and file_sha(archive)==SHA
 proof=json.loads(proof_file.read_text());assert proof['walSHA']==WAL_SHA and proof['policySHA']==POLICY_SHA and proof['actualWorldDbBytesArchived'] is False
 root.mkdir(exist_ok=False)
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==131
  gz=z.read('saved-evidence/off/stage743-stopped-wal.gz');assert sha(gz)=='f296e19b6ec931b871db1793ec42343657d98776ad037b050df848a038184c47'
  policy=z.read('saved-evidence/off/stopped-native.generation-policy');assert sha(policy)==POLICY_SHA
  old=root/'original.wal'
  with gzip.GzipFile(fileobj=io.BytesIO(gz)) as f,old.open('xb') as o:shutil.copyfileobj(f,o,1024*1024)
 assert old.stat().st_size==186107690 and file_sha(old)==WAL_SHA
 p=wal(old,crc);assert p['seq']==N and p['types']==TYPES and p['max']==243902 and len(p['ack'])==1405 and DIAG not in p['starts']
 assert mapsha(p['ack'])==proof['ackMapSha256']=='1cd406f20e3635ee39fc06bcedb1d108a55df89ff1a60f9b8eff1a023bb18567'
 assert p['logical']=='785ccb1aab60e6fdfc1cafbf2b154626dcc9bdbbb1c6728852da0a7a83050b9b' and p['bytes']-13*N==180257417
 (root/'acks.tsv').write_text(''.join(f'{x}\t{z}\t{s}\t{d}\n' for (x,z),(s,d) in sorted(p['ack'].items())))
 for arm in ('off','on'):
  d=root/arm;d.mkdir();shutil.copyfile(old,d/NAME);(d/(NAME+'.generation-policy')).write_bytes(policy)
  assert file_sha(d/NAME)==WAL_SHA and file_sha(d/(NAME+'.generation-policy'))==POLICY_SHA
 result={'inputWalSHA':WAL_SHA,'originalWalBytes':p['bytes'],'types':p['types'],'originalLogicalSHA':p['logical'],
   'originalLogicalBytes':p['bytes']-13*N,'ackMapSHA':mapsha(p['ack']),'acks':len(p['ack']),'maxFrameIncludingVersion':p['max'],
   'diagnosticAbsent':True,'exactPolicySHA':POLICY_SHA,'ackTsvSHA':file_sha(root/'acks.tsv'),'noLevelDB':True}
 (root/'input-proof.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
def checkpoint(path,version,expectedCount,logicalLimit):
 digest=hashlib.sha256();logical=hashlib.sha256();prefix=bytearray();total=0
 def consume(b):
  nonlocal total
  total+=len(b);assert total<=logicalLimit
  if len(prefix)<12:
   k=min(12-len(prefix),len(b));prefix.extend(b[:k]);b=b[k:]
  logical.update(b)
 with path.open('rb') as f:
  h=readn(f,12);magic,ver,size=struct.unpack('>III',h);assert magic==0x50584350 and ver==version and path.stat().st_size==12+size+32
  digest.update(h);left=size;dec=zlib.decompressobj() if ver==2 else None
  while left:
   b=readn(f,min(left,1024*1024));left-=len(b);digest.update(b)
   if dec:
    while b:
     old=len(b);out=dec.decompress(b,1024*1024);consume(out);b=dec.unconsumed_tail
     assert not dec.unused_data and (len(b)<old or out)
   else:consume(b)
  if dec:
   consume(dec.flush());assert dec.eof and not dec.unused_data and not dec.unconsumed_tail
  assert digest.digest()==readn(f,32) and not f.read(1)
 assert len(prefix)==12 and struct.unpack('>qi',prefix)==(expectedCount,expectedCount)
 assert total==logicalLimit
 return {'fileBytes':path.stat().st_size,'fileSHA':file_sha(path),'logicalBytes':total-12,'logicalSHA':logical.hexdigest(),'count':expectedCount,'version':version}
def verify(root,crc):
 old=root/'original.wal';p=wal(old,crc);inp=json.loads((root/'input-proof.json').read_text())
 assert file_sha(old)==WAL_SHA and p['logical']==inp['originalLogicalSHA'] and mapsha(p['ack'])==inp['ackMapSHA']
 a,b=root/'off',root/'on';off=a/NAME;on=b/NAME
 assert file_sha(off)==WAL_SHA and not (a/(NAME+'.checkpoint')).exists() and not (a/(NAME+'.compact')).exists()
 assert file_sha(a/(NAME+'.generation-policy'))==file_sha(b/(NAME+'.generation-policy'))==POLICY_SHA
 assert not (b/(NAME+'.compact')).exists()
 tail=wal(on,crc,N+1);assert tail['seq']==N+1 and tail['types']=={3:1} and tail['starts']=={DIAG} and not tail['ack'] and len(tail['stored'])==1
 v2=checkpoint(b/(NAME+'.checkpoint'),2,N,inp['originalLogicalBytes']+12);assert v2['logicalSHA']==p['logical']
 # Re-stream exact original authority plus the single verified diagnostic tail.
 h=hashlib.sha256()
 with old.open('rb') as f:
  for _ in range(N):
   _,size=struct.unpack('>II',readn(f,8));h.update(readn(f,size)[1:]);readn(f,4)
 h.update(tail['stored'][0][1:])
 v1=checkpoint(b/'stage795-cold-logical-export.checkpoint',1,N+1,inp['originalLogicalBytes']+12+len(tail['stored'][0])-1);assert v1['logicalSHA']==h.hexdigest()
 logs=[(root/f'{arm}.log').read_text() for arm in ('off','on','cold')]
 pressures=[]
 for arm,log in zip(('off','on'),logs):
  assert (root/f'{arm}.exit').read_text().strip()=='0'
  assert "STAGE795_RECOVERED seq=450021 ack=1405" in log
  m=re.findall(r'STAGE795_PRESSURE initial=(\d+) held=(\d+) actual=(\d+) target=(\d+) gcCount=(\d+) gcMillis=(\d+)',log)
  assert len(m)==1;initial,held,actual,target,gc,gcm=map(int,m[0]);assert initial-held==target==1047776137 and abs(actual-target)<=16*1024*1024
  pressures.append({'arm':arm,'initial':initial,'held':held,'actual':actual,'target':target,'gcCount':gc,'gcMillis':gcm})
  ev=dict(x.split() for x in (root/f'{arm}.memory-events').read_text().splitlines());assert ev['oom']==ev['oom_kill']=='0'
  assert f'STAGE795_RECORD_ONLY_PASS enabled={str(arm=="on").lower()} notNative=true' in log
 assert abs(pressures[0]['actual']-pressures[1]['actual'])<=32*1024*1024
 assert 'STAGE795_OFF_AUTOMATIC_REFUSED Process-wide journal heap admission denied (requested=1111490560' in logs[0]
 assert 'P121_STAGE794_CANONICAL_ADMITTED events=450,021 maximum=243,901 heapBytes=82,718,528' in logs[1]
 assert 'Canonical ordered history checkpoint published without external sort at watermark 450,021' in logs[1]
 assert 'STAGE795_ON_AUTOMATIC_COMPLETE seq=450022 ack=1405' in logs[1]
 assert 'STAGE795_COLD_ACK_EXACT count=1405' in logs[2] and 'STAGE795_RECORD_ONLY_COLD_PASS sameCopiedAuthority=true newProcess=true notNative=true' in logs[2]
 assert (root/'cold.exit').read_text().strip()=='0'
 cold_events=dict(x.split() for x in (root/'cold.memory-events').read_text().splitlines());assert cold_events['oom']==cold_events['oom_kill']=='0'
 # Hashes produced by shell immediately after ON and before/after distinct cold process.
 assert json.loads((root/'on-authority-before-cold.json').read_text())=={'checkpoint':v2['fileSHA'],'tail':file_sha(on),'policy':POLICY_SHA}
 result={'recordOnlyGate':True,'distinctColdProcess':True,'original450021LogicalBytesExact':True,'originalAckIndex1405BothRecoveredAndOnCold':True,'v2':v2,'coldV1':v1,'singleDiagnosticTailSHA':file_sha(on),'pressure':pressures,
   'sampler':[re.findall(r'STAGE795_(?:SAMPLE|CGROUP_PEAK) [^\n]+',l) for l in logs],'actualNativeRun':False,'actualLevelDBReread':False,'productionAcceptance':False}
 (root/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='prepare':prepare(pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3]),crcfunc(pathlib.Path(sys.argv[4]).resolve()),pathlib.Path(sys.argv[5]))
 else:assert mode=='verify';verify(pathlib.Path(sys.argv[2]),crcfunc(pathlib.Path(sys.argv[3]).resolve()))
