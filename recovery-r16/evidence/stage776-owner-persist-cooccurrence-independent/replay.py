import sys,zipfile,io,json,re,collections,datetime
import hashlib,pathlib
raw=sys.stdin.buffer.read() if len(sys.argv)==1 else pathlib.Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='c516e36e0dcb356373188aa964d389a5adc9499adf56c6ce460c37506680bc06'
z=zipfile.ZipFile(io.BytesIO(raw));d=json.loads(z.read('pair-evidence/stage776-owner-phase-witness.json'))
def kv(l):return dict(re.findall(r'(\w+)=([^ ]+)',l))
for m in ('on','on-cold'):
 lines=[re.sub(r'\x1b\[[0-9;]*m','',x) for x in z.read('pair-evidence/'+m+'/server.log').decode().splitlines()]
 rows=d['arms'][m]['profileRows'];events=[]
 for r in rows:
  f=kv(lines[r['line']-1]);assert lines[r['line']-1].startswith('P121_STAGE763_PROFILE_WINDOW ') and int(f['n'])==r['n'] and int(f['startAtMs'])==r['startAtMs'] and int(f['endAtMs'])==r['endAtMs'] and int(f['maxNs'].split(',')[0])==r['maxNs']['heartbeat']
 day=rows[0]['startAtMs']//86400000*86400000
 for i,l in enumerate(lines,1):
  p=re.fullmatch(r'(\d\d):(\d\d):(\d\d) \[main\] \[INFO\] \[PNX-Terra\] Cross-chunk target (prepared|persisted) chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]',l)
  if p:
   tm=day+(int(p[1])*3600+int(p[2])*60+int(p[3]))*1000;events.append((tm,i,p[4],p[5]+','+p[6]))
  q=re.match(r'P121_STAGE712_BYPASS .*?thread=(\S+) atMs=(\d+)$',l)
  if q:assert q[1].startswith('ComputeThreadPool-thread-');events.append((int(q[2]),i,'compute-bypass',None))
 def witness(r):
  lo,hi=r['startAtMs'],r['endAtMs']
  out={'n':r['n'],'phase':r['sharedPhase'],'heartbeatMaxNs':r['maxNs']['heartbeat'],'ownerSamples':r['ownerSamples'],'near':r['physicalNear']}
  for typ in ('prepared','persisted','compute-bypass'):
   e=[e for e in events if e[2]==typ];dur=0 if typ=='compute-bypass' else 999
   prev=next((v['line'] for v in rows if v['n']==r['n']-1),next(i for i,l in enumerate(lines,1) if l.startswith('P121_STAGE763_PROFILE_ARM ')))
   out[typ]={'ordinal':sum(prev<i<r['line'] for t,i,_,_ in e),'contained':sum(lo<=t and t+dur<=hi for t,_,_,_ in e),'possible':sum(t<=hi and t+dur>=lo for t,_,_,_ in e)}
  return out
 w=[witness(r) for r in rows if r['sharedPhase']]
 high=[x for x in w if x['heartbeatMaxNs']>=50e6];low=[x for x in w if x['heartbeatMaxNs']<50e6]
 print(m,'total',len(w),'event counts',collections.Counter(e[2] for e in events))
 for k,v in [('high',high),('low',low)]:
  print(k,len(v),'no possible prepared or persisted',sum(not (x['prepared']['possible'] or x['persisted']['possible']) for x in v),'no possible persisted',sum(not x['persisted']['possible'] for x in v),'ordinal persisted',sum(x['persisted']['ordinal']>0 for x in v),'certain persisted',sum(x['persisted']['contained']>0 for x in v),'possible persisted',sum(x['persisted']['possible']>0 for x in v),'max heart without possible persisted',max((x['heartbeatMaxNs'] for x in v if not x['persisted']['possible']),default=0),'max with certain persisted',max((x['heartbeatMaxNs'] for x in v if x['persisted']['contained']),default=0))
 print('top3',sorted(w,key=lambda r:r['heartbeatMaxNs'],reverse=True)[:3])
