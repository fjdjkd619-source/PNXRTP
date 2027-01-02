import sys,io,zipfile,hashlib,json,re,pathlib,os,contextlib
# Usage: python audit.py SEED EXACT_ARTIFACT.zip (from repository root)
def pinned(path,want):
 b=pathlib.Path(path).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==want
 return b.decode()
src735=pinned('recovery-r16/candidates/stage735-attempted-route-trail/analyze.py','201f90e51cd1820a979a7f44d114c7e075e71485')
src741=pinned('recovery-r16/candidates/stage741-native-private-access-eligibility/analyze.py','b0b4785737624bb2d21cb0f2dff70cdbdb15d846')
raw=pathlib.Path(sys.argv[2]).read_bytes();z=zipfile.ZipFile(io.BytesIO(raw))
assert hashlib.sha256(raw).hexdigest()=={999:'a4daeb2f2ea74c2d340ff32147890cb72533c98d3598703ed300c80afe8cf2bb',20261228:'9c1a960da6829d27298270c35e844243571674c7bc326547339b75f3dfabc16d'}[int(sys.argv[1])]
assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
def read(n):return z.read(n).decode()
def j(n):return json.loads(read(n))
report={'zipSha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'entries':len(z.namelist()),'entryHashes':{n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()},'runs':{}}
seed=int(sys.argv[1]);report['seed']=seed
assert seed in (999,20261228)
base=pathlib.Path('pair-evidence')
def rd(p,*a,**kw):
 try:return z.read(str(p)).decode(errors=kw.get('errors','strict'))
 except KeyError:raise FileNotFoundError(2,'No such file or directory',str(p))
writes={}
def wr(p,s,*a,**kw):
 writes[str(p)]=s;return len(s)
def ex(p):return str(p) in z.namelist()
pathlib.Path.read_text=rd;pathlib.Path.write_text=wr;pathlib.Path.exists=ex
os.environ['PNX_STAGE712_ADAPTER_SHA']=read('build705/712-adapter-sha.txt').strip()
os.environ['PNX_STAGE741_FIXTURE_SHA']=read('build705/741-engine-sha.txt').strip()
report['engineOverlayRows']=read('build705/exact-private-access.log').splitlines()
report['parserContracts']=read('build705/741-parser-contract.log').splitlines()
orig_exit=int(read('pair-evidence/original-stage735-exit.txt'))
report['replays']={}
for key,source,path in (('735',src735,'pair-evidence/paired-stage735.json'),('741',src741,'pair-evidence/stage741-eligibility.json')):
 sys.argv=['analyze.py','pair-evidence']
 try:
  with contextlib.redirect_stdout(io.StringIO()):
   exec(compile(source,'analyze.py','exec'),{'__name__':'__main__'})
 except AssertionError as e: err=str(e);status=1
 else:err=None;status=0
 assert writes[path]==read(path),(key,len(writes[path]),len(read(path)))
 report['replays'][key]={'exit':status,'error':err,'byteIdentical':True}
 if key=='735':assert status==orig_exit
orig=j('pair-evidence/paired-stage735.json');elig=j('pair-evidence/stage741-eligibility.json')
report['strictOriginal']={k:orig[k] for k in ('issues','motionIssues','rawAckCommon','rawCommon','ackCommon','rawDifferences','ackDifferences','productionAcceptance','allNativeDurableClean')}
report['eligibilityOriginal']={k:elig[k] for k in ('originalStrictStage735Exit','originalStrictPass','eligibilityIssues','allActualEligibilityProven','mayProceedToTraceOffComparator','selected','productionAcceptance')}
for label in ('off','off-cold','on','on-cold'):
 p='pair-evidence/'+label+'/';row={'driverExit':int(read(p+'driver-exit.txt'))}
 if p+'result.json' not in z.namelist():
  row['missingResult']=True;report['runs'][label]=row;continue
 d=j(p+'result.json');ls=read(p+'server.log').splitlines()
 assert d['seed']==seed and d['localFixtureCoreSha']==os.environ['PNX_STAGE741_FIXTURE_SHA']
 trace=[];ends=[]
 for i,s in enumerate(ls):
  if s.startswith('P121_STAGE740_PRIVATE_ACCESS '):
   fields=dict(x.split('=',1) for x in s.split()[1:]);trace.append((i,fields))
  if s.startswith('P121_STAGE741_ENDPOINT '):
   fields=dict(x.split('=',1) for x in s.split()[1:]);ends.append((i,fields))
 core=[x for x in ls if x.startswith('P121_STAGE741_ACTUAL_CORE ')]
 row.update({k:d[k] for k in ('state','error','armed','serverExit','clientExit','durableError','rawError','walError','rleError','policyBefore','policyAfter','frozenCoreSha','localFixtureCoreSha')})
 row.update({'coreWitness':core,'traces':trace,'endpoints':ends,'requestLines':read(p+'stage741-requests.txt').splitlines(),'requestErrors':j(p+'stage741-request-errors.json'),'phaseHealth':{n:[{k:x[k] for k in ('mode','wallStartMs','wallEndMs','minHealth')} for x in d['phases'][n]] for n in d['names']},'mobDeaths':[re.sub(r'\x1b\[[0-9;]*m','',x) for x in ls if 'was slain by' in x],'clientExceptions':{n:[x for x in read(p+n+'.log').splitlines() if 'Exception in thread' in x] for n in d['names']}})
 if elig['actualPerLevelEligibility'][label]['eligibleDuringObservedMotion']:
  proof=elig['actualPerLevelEligibility'][label]
  assert len(core)==1 and len(ends)==7
  assert [f['label'] for i,f in ends]==['startup','before-motion','walk-start','walk-end','sprint-start','sprint-end','post-motion']
  assert {int(f['levelIdentity']) for i,f in ends}=={proof['actualLevelIdentity']}
  ident=str(proof['actualLevelIdentity']);matches=[(i,f) for i,f in trace if f['levelIdentity']==ident]
  assert len(matches)==1 and matches[0][1]['entry']=='false'
  for i,f in ends:
   assert f['marked']=='false' and f['initialized']=='true' and f['entry']=='false' and f['bypass']=='true' and f['owner']=='true'
   assert matches[0][0]<i
  assert int(matches[0][1]['atMs'])<=min(x['wallStartMs'] for n in d['names'] for x in d['phases'][n])
  assert int(ends[-1][1]['atMs'])>=max(x['wallEndMs'] for n in d['names'] for x in d['phases'][n])
  row['independentEligibilityCrosscheck']=True
 else:row['independentEligibilityCrosscheck']=False
 report['runs'][label]=row
# Independent native raw witness and retained reported ACK comparison.
runs={}
for label in ('off','off-cold','on','on-cold'):
 p='pair-evidence/'+label+'/'
 if p+'result.json' not in z.namelist():continue
 d=j(p+'result.json');raw_map={};dupes=0
 for line in read(p+'server.log').splitlines():
  if 'DURABLE_PREPHYSICS_PROJECTION_PASS' not in line:continue
  m=re.search(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([0-9a-f]{64})',line)
  if not m:raise AssertionError(line)
  k=m[1]+','+m[2];val=[int(m[3]),m[4]]
  if k in raw_map:assert raw_map[k]==val;dupes+=1
  raw_map[k]=val
 assert raw_map==d['raw'],(label,len(raw_map),len(d['raw']))
 runs[label]={'raw':raw_map,'acks':d['acks'],'walFrames':d['walFrames'],'directDuplicateRawRows':dupes}
summary={l:{'raw':len(v['raw']),'acks':len(v['acks']),'walFrames':v['walFrames'],'directDuplicateRawRows':v['directDuplicateRawRows']} for l,v in runs.items()}
for arm in ('on','off'):
 if arm+'-cold' not in runs:continue
 old=runs[arm]['acks'];new=runs[arm+'-cold']['acks'];assert all(new.get(k)==v for k,v in old.items())
 summary[arm+'-cold']['retainedPriorAcks']=len(old)
a=runs['off'];b=runs['on'];common=set(a['raw'])&set(b['raw']);assert all(a['raw'][k]==b['raw'][k] for k in common)
c=set(a['acks'])&set(b['acks']);assert all(a['acks'][k]==b['acks'][k] for k in c)
summary['freshCommonRawAck']=len(common&c)
summary['freshCommonProjectedCells']=sum(a['raw'][k][0] for k in common)
report['directNativeRawAndReportedAck']=summary
print(json.dumps(report,separators=(',',':')))

