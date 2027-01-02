#!/usr/bin/env python3
"""Stage782 exact bounded owner-heartbeat sample parser; native evidence only after actual separately authorized run."""
import collections,json,pathlib,re,sys
NAMES=('off','off-cold','on','on-cold');PHASES=('survival-walk','survival-sprint')
ANSI=re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]')
ARM='P121_STAGE778_HEARTBEAT_ARM ordinalStart=0 stride=32 expected=32 owner=shared-primary'
COVER='P121_STAGE778_HEARTBEAT_COVERAGE rows=32 expected=32 valid=true'
ROW=re.compile(r'^P121_STAGE778_HEARTBEAT_SAMPLE n=(\d+) tick=(-?\d+) ordinal=(\d+) wallNs=(\d+) cpuNs=(-?\d+) syncWallNs=(\d+) syncCpuNs=(-?\d+) collectWallNs=(\d+) collectCpuNs=(-?\d+) syncCalls=(\d+) collectCalls=(\d+)$')
FIELDS=('n','tick','ordinal','wallNs','cpuNs','syncWallNs','syncCpuNs','collectWallNs','collectCpuNs','syncCalls','collectCalls')
def need(x,reason):
 if not x:raise AssertionError(reason)
def aggregate(rows):
 wall=sum(r['wallNs'] for r in rows);sync=sum(r['syncWallNs'] for r in rows);collect=sum(r['collectWallNs'] for r in rows)
 cpu=[r for r in rows if r['cpuNs']>=0]
 return {'rows':len(rows),'syncCalls':sum(r['syncCalls'] for r in rows),'collectCalls':sum(r['collectCalls'] for r in rows),
   'wallNs':wall,'syncWallNs':sync,'collectWallNs':collect,'residualWallNs':wall-sync-collect,
   'syncWallSharePct':100*sync/wall if wall else 0,'collectWallSharePct':100*collect/wall if wall else 0,
   'residualWallSharePct':100*(wall-sync-collect)/wall if wall else 0,
   'cpuAvailableRows':len(cpu),'cpuUnavailableRows':len(rows)-len(cpu),
   'cpuNs':sum(r['cpuNs'] for r in cpu),'syncCpuNs':sum(r['syncCpuNs'] for r in cpu),'collectCpuNs':sum(r['collectCpuNs'] for r in cpu),
   'residualCpuNs':sum(r['cpuNs']-r['syncCpuNs']-r['collectCpuNs'] for r in cpu)}
def parse(lines,owner,on):
 marks=[];rows=[];arms=[];covers=[]
 for i,s in enumerate(lines,1):
  if not s.startswith('P121_STAGE778_HEARTBEAT_'):continue
  marks.append(i)
  if s==ARM:arms.append(i)
  elif s==COVER:covers.append(i)
  elif q:=ROW.fullmatch(s):
   r=dict(zip(FIELDS,map(int,q.groups())));r['line']=i;rows.append(r)
  else:raise AssertionError('malformed/refused/incomplete heartbeat marker')
 if not on:
  need(not marks,'heartbeat OFF emitted marker')
  return {'offNoHeartbeatMarkers':True,'rows':[]}
 need(len(arms)==len(covers)==1 and len(rows)==32,'exact positive arm/coverage/32 samples')
 need(arms[0]<rows[0]['line']<rows[-1]['line']<covers[0],'heartbeat marker order')
 need(owner['readyCount']==1 and len(owner['arm'])==1 and owner['arm'][0]['line']<arms[0],'same actual shared owner profiler armed first')
 windows=owner['profileRows'];need(windows and arms[0]<windows[0]['line'],'owner phase windows present after arm')
 # Stage763 profiled owner invocation samples counted in each actual Level tick window.
 intervals=[];cum=0
 for n,w in enumerate(windows,1):
  need(w['n']==n and w['ownerSamples']>0,'ordinal envelope continuity')
  intervals.append((cum,cum+w['ownerSamples'],w));cum+=w['ownerSamples']
 need(cum>992,'actual owner invocation coverage includes last planned ordinal')
 for j,r in enumerate(rows):
  need(r['n']==j+1 and r['ordinal']==32*j,'predeclared ordinal no missing/duplicate rows')
  need(r['syncWallNs']<=r['wallNs'] and r['collectWallNs']<=r['wallNs']-r['syncWallNs'] and r['collectCalls']==1,'wall conservation and exactly one existing collect')
  if r['cpuNs']==-1:need(r['syncCpuNs']==r['collectCpuNs']==-1,'unsupported CPU whole row')
  else:need(r['cpuNs']>=0 and 0<=r['syncCpuNs']<=r['cpuNs'] and 0<=r['collectCpuNs']<=r['cpuNs']-r['syncCpuNs'],'CPU conservation')
  matching=[w for lo,hi,w in intervals if lo<=r['ordinal']<hi]
  need(len(matching)==1,'one actual owner window by cumulative samples')
  w=matching[0]
  need(w['firstServerTick']<=r['tick']<w['endServerTick'],'actual ordinal and Level tick envelope agree')
  need(w['line']<r['line'],'sample emitted after its actual profile window')
  # Require emitted within same existing coarse callback; never infer phase from output timestamp alone.
  need(not any(s.startswith('P121_TICK_SAMPLE ') for s in lines[w['line']:r['line']-1]),'sample emitted outside own coarse callback')
  need(r['wallNs']<=w['maxNs']['heartbeat'],'sample contained in native heartbeat maximum')
  r['profileWindow']=w['n'];r['sharedPhase']=w.get('sharedPhase')
 shared={q:[r for r in rows if r['sharedPhase']==q] for q in PHASES}
 need(all(len(v)>=4 for v in shared.values()),'positive sample coverage each actual shared motion phase')
 need(all(sum(r['syncCalls'] for r in v)>0 for v in shared.values()),'positive sync callback evidence each actual shared phase')
 slow=[r for r in rows if r['wallNs']>=50_000_000 and r['sharedPhase'] in PHASES]
 return {'exact32ActualOrdinals':True,'actualOwnerSamples':cum,'rows':rows,'unsharedRows':sum(r['sharedPhase'] not in PHASES for r in rows),
   'bySharedPhase':{q:aggregate(v) for q,v in shared.items()},'selectedActualSlowHeartbeat':aggregate(slow),
   'slowRowsByPhase':{q:sum(r['sharedPhase']==q for r in slow) for q in PHASES},
   'slowOpportunityPositive':bool(slow),'attributionInconclusiveReason':None if slow else 'no actual selected slow heartbeat; retain all ordinal coverage and category measurements',
   'scope':'sync/collect/residual inclusive, not callback cause; wall-minus-CPU not a lock wait'}
def selftest():
 lines=['P121_STAGE763_PROFILE_READY','P121_STAGE763_PROFILE_ARM',ARM];windows=[]
 j=0
 for i in range(50):
  lines+=['P121_TICK_SAMPLE dummy','P121_STAGE763_PROFILE_WINDOW dummy']
  w={'n':i+1,'ownerSamples':20,'firstServerTick':i*20,'endServerTick':(i+1)*20,'line':len(lines),'maxNs':{'heartbeat':120_000_000},'sharedPhase':PHASES[i>=25]};windows.append(w)
  while j<32 and i*20<=j*32<(i+1)*20:
   lines.append(f'P121_STAGE778_HEARTBEAT_SAMPLE n={j+1} tick={j*32} ordinal={j*32} wallNs=100000000 cpuNs=-1 syncWallNs=80000000 syncCpuNs=-1 collectWallNs=10000000 collectCpuNs=-1 syncCalls=1 collectCalls=1');j+=1
 lines.append(COVER);owner={'readyCount':1,'arm':[{'line':2}],'profileRows':windows}
 need(parse(lines,owner,True)['exact32ActualOrdinals'],'valid synthetic coverage');need(parse([],owner,False)['offNoHeartbeatMarkers'],'OFF empty')
 quiet=[s.replace('wallNs=100000000','wallNs=40000000').replace('syncWallNs=80000000','syncWallNs=30000000').replace('collectWallNs=10000000','collectWallNs=5000000') for s in lines]
 quietResult=parse(quiet,owner,True);need(quietResult['exact32ActualOrdinals'] and not quietResult['slowOpportunityPositive'] and len(quietResult['rows'])==32,'no slow opportunity retains coverage as inconclusive')
 for bad in ([s for s in lines if 'SAMPLE n=1 ' not in s],[s.replace('ordinal=32 ','ordinal=0 ') for s in lines],[s.replace('tick=32 ','tick=99 ') for s in lines],[s.replace('syncWallNs=80000000','syncWallNs=110000000') for s in lines],[s.replace('valid=true','valid=false') for s in lines],[s.replace('cpuNs=-1','cpuNs=1') for s in lines]):
  try:parse(bad,owner,True)
  except AssertionError:pass
  else:raise AssertionError('bad synthetic heartbeat accepted')
 try:parse(lines,owner,False)
 except AssertionError:pass
 else:raise AssertionError('OFF positive rows accepted')
 print('P121_STAGE782_HEARTBEAT_PARSER_CONTRACT valid=3 negative=7 syntheticOnly=true')
def main():
 if sys.argv[1:]==['--self-test']:selftest();return
 p=pathlib.Path(sys.argv[1]);owner=json.loads((p/'stage782-owner-phase-witness.json').read_text());trace=json.loads((p/'stage776-prearm-trace.json').read_text())
 result={'scope':'actual cloud native diagnostic only, never production selection','arms':{},'issues':[],'strictPass':owner['strictPass'],'productionAcceptance':False,'selected':False}
 if owner.get('issues'):result['issues'].append('existing owner diagnostic issues; preserve original gate')
 for name in NAMES:
  try:
   need(trace['arms'][name]['exactSuccessfulTrace'],'positive actual Stage771 successful prearm trace')
   lines=ANSI.sub('',(p/name/'server.log').read_text(errors='replace')).splitlines()
   result['arms'][name]=parse(lines,owner['arms'][name],name.startswith('on'))
   if name.startswith('on') and not result['arms'][name]['slowOpportunityPositive']:result['issues'].append(name+': no selected actual slow heartbeat; diagnostic inconclusive (coverage and measurements retained)')
  except Exception as e:result['issues'].append(name+': '+type(e).__name__+': '+str(e))
 result['specificHeartbeatDiagnosticPositive']=not result['issues']
 (p/'stage782-heartbeat-witness.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print('P121_STAGE782_HEARTBEAT_RESULT',json.dumps({**result,'arms':{k:{q:v for q,v in a.items() if q!='rows'} for k,a in result['arms'].items()}},sort_keys=True))
 need(not result['issues'],'heartbeat evidence incomplete')
 need(result['strictPass'],'original strict gameplay red; not selected')
if __name__=='__main__':main()
