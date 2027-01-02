import sys, zipfile, io, hashlib, json, re, statistics, collections
from pathlib import Path
EXPECTED_SHA = '6edf6578eda1bd307f22d344163c119f32d393caf917dd20c619180a6fe66ab9'
PLAYERS={'R16FixtureA','R16FixtureB'}
ARMS=('off','on','off-cold','on-cold')
PREFIXES=('P121_TICK_SAMPLE ', 'P121_ACTUAL_LEVEL_CADENCE ', 'P121_SURVIVAL_STATE ', 'P121_NEAR_SAMPLE ')
def fields(line):
    return dict(re.findall(r'(\w+)=([^\s]+)',line))
def near(line, surv):
    m=re.fullmatch(r'P121_NEAR_SAMPLE center=(-?\d+),(-?\d+) ready=(\d+) sent=(\d+) demand=(\d+) holes=\[(.*?)\]', line)
    assert m, line
    cx,cz,ready,sent,demand=map(int,m.groups()[:5])
    assert ready==int(surv['nearReady']) and sent==int(surv['nearUsed'])
    assert cx==int(float(surv['x'])//16) and cz==int(float(surv['z'])//16)
    holes=[]
    pat=r'(-?\d+),(-?\d+):(\w+)/r(-?\d+)/d([01])/s([01])/q(\w+)/queued(true|false)/drive(-?\d+)/wait(.*?)/age(\d+)'
    payload=m.group(6)
    if payload:
        found=list(re.finditer(pat,payload))
        assert ', '.join(x.group() for x in found)==payload, payload
        for row in found:
            dx,dz,state,ceiling,d,s,req,queued,drive,wait,age=row.groups()
            dx,dz=int(dx),int(dz)
            assert abs(dx)<=1 and abs(dz)<=1
            holes.append({'root':[cx+dx,cz+dz], 'nativeState':state, 'ceiling':int(ceiling),'sent':int(s),'explicitDemand':int(d),'request':req,'queued':queued=='true','driven':int(drive),'wait':wait,'ageMs':int(age)})
    assert len(set(tuple(x['root']) for x in holes))==len(holes)
    assert len(holes)>=max(9-ready,9-sent)
    return holes
def shared_phase(d,t,states):
    # conservative phase boundaries for both client phase stamps
    for j,m in enumerate(('survival-walk','survival-sprint')):
        stamp=[t]+[int(s['atMs']) for s in states.values()]
        if all(v[j]['mode']==m and v[j]['wallStartMs']+100<=min(stamp) and max(stamp)<=v[j]['wallEndMs']-100 for v in d['phases'].values()):
            if all(s['survival']=='true' and s['flying']=='false' and (s['sprint']=='true')==(m=='survival-sprint') for s in states.values()):
                return m
    return None
def sample_groups(txt):
    group=None
    for l in txt.splitlines():
        # Require exactly the unprefixed native probe records; other async/interleaved logs ignored.
        pre=next((x for x in PREFIXES if l.startswith(x)),None)
        if pre is None:continue
        if pre==PREFIXES[0]:
            if group is not None:yield group
            group={'tick':fields(l),'survs':{},'near':{}}
        elif group is not None:
            if pre==PREFIXES[1]:
                assert 'cad' not in group
                group['cad']=fields(l)
            elif pre==PREFIXES[2]:
                f=fields(l)
                assert f['name'] in PLAYERS and f['name'] not in group['survs'] and 'last' not in group
                group['survs'][f['name']]=f
                group['last']=f['name']
            else:
                assert 'last' in group
                name=group.pop('last')
                assert name not in group['near']
                group['near'][name]=l
    if group is not None:yield group
def summarize(rs):
    return {'samples':len(rs),'nearPhysicalMissing':sum(r['physical']<9 for r in rs),
      'nearUsedMissing':sum(r['used']<9 for r in rs),'bothGrounded':sum(r['bothGrounded'] for r in rs),
      'rateGt1':sum(r['rate']>1 for r in rs),'rateRange':[min(r['rate'] for r in rs),max(r['rate'] for r in rs)] if rs else [],
      'levelLt18':sum(r['levelTPS']<18 for r in rs),'globalLt18':sum(r['globalTPS']<18 for r in rs),
      'activeLt2':sum(r['active']<2 for r in rs),'queuedPos':sum(r['queued']>0 for r in rs),
      'lastOwnerGt50':sum(r['lastOwnerTickMs']>=50 for r in rs),'lastOwnerMaxMs':max((r['lastOwnerTickMs'] for r in rs),default=0),
      'exactState5NeighborRows':sum(bool(r['state5Neighbor']) for r in rs),
      'exactState5NeighborPlayerRoots':sum(len(r['state5Neighbor']) for r in rs)}
def receipt_client(lines,result,name):
 rx=re.compile(r'^LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=(\d+) atNanos=(\d+)$')
 sr=re.compile(r'^LOCAL_MOTION_PHASE_START mode=(\S+).*?startNanos=(\d+) wallMs=(\d+)$')
 er=re.compile(r'^LOCAL_MOTION_PHASE_END mode=(\S+).*?endNanos=(\d+) wallMs=(\d+)$')
 recv=[];times={}
 for l in lines.splitlines():
  if m:=rx.fullmatch(l):
   x,z,b,t=map(int,m.groups());assert b>0;recv.append((t,x,z))
  elif m:=sr.fullmatch(l): times[m[1]]=[int(m[2]),int(m[3])]
  elif m:=er.fullmatch(l): times[m[1]] += [int(m[2]),int(m[3])]
 assert len({(x,z) for t,x,z in recv})==len(recv) and recv==sorted(recv)
 phases={}
 for p in result['phases'][name]:
  mode=p['mode'];n0,w0,n1,w1=times[mode];assert p['wallStartMs']==w0 and p['wallEndMs']==w1
  assert abs((n1-n0)/1e6-(w1-w0))<100
  ns=[t for t,x,z in recv if n0<=t<=n1];assert len(ns)==p['received']
  gs=[(a,b) for a,b in zip([n0]+ns,ns+[n1]) if b-a>=3e9]
  assert max((b-a for a,b in zip([n0]+ns,ns+[n1])),default=0)/1e9==p['maxReceiveGapSeconds']
  phases[mode]={'n0':n0,'w0':w0,'n1':n1,'w1':w1,'gaps':gs,'allReceipt':recv}
 return phases

def p_summary(rs):
 c=collections.Counter()
 for r in rs:
  c['samples']+=1
  c['physHole']+=r['phys']<9;c['usedHole']+=r['used']<9
  c['everReceivedNearHole']+=r['everKnownNear']<9;c['theoreticalPlayerCenteredViewEverReceiptIncomplete']+=r['everKnownView']<165
  c['rateGt1']+=r['rate']>1;c['levelLt18']+=r['levelTPS']<18;c['globalLt18']+=r['globalTPS']<18
  c['lastGt50']+=r['lastOwnerTickMs']>=50;c['activeLt2']+=r['active']<2;c['queuedPos']+=r['queued']>0
  c['grounded']+=r['grounded'];c['exactState5Neighbor']+=bool(r['state5Neighbor'])
  c['noPhysHoleLevelLt18']+=(r['phys']==9 and r['levelTPS']<18)
  c['physHoleLevelGte18']+=(r['phys']<9 and r['levelTPS']>=18)
  c['noPhysHoleEverKnownNearHole']+=(r['phys']==9 and r['everKnownNear']<9)
  c['gapGt6']+=r['gapSec']>=6
  c['nearDoneNotUsed']+=sum(1 for h in r['holes'] if h['nativeState']=='COMPLETE' and not h['sent'])
 if rs:
  c['minLevelTPS']=min(r['levelTPS'] for r in rs);c['maxLastMs']=max(r['lastOwnerTickMs'] for r in rs)
  c['minEverKnownNear']=min(r['everKnownNear'] for r in rs);c['minEverKnownView']=min(r['everKnownView'] for r in rs)
 return dict(c)

def inspect(raw):
 assert len(raw)==28670085 and hashlib.sha256(raw).hexdigest()=='6edf6578eda1bd307f22d344163c119f32d393caf917dd20c619180a6fe66ab9'
 z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None and len(z.namelist())==166==len(set(z.namelist()))
 data={};allp=[];allg=[]
 for arm in ARMS:
  base='pair-evidence/'+arm+'/'
  result=json.loads(z.read(base+'result.json'));assert result['state']=='CLIENT_MOTION_COMPLETE' and result['serverExit']==0 and set(result['names'])==PLAYERS
  assert result['stage773ConfiguredFlags']['ownerPhaseProfile'] is False
  txt=re.sub(r'\x1b\[[0-9;]*m','',z.read(base+'server.log').decode())
  client={n:receipt_client(z.read(base+n+'.log').decode(),result,n) for n in PLAYERS}
  pg=collections.defaultdict(list);gs=[];ps=[]
  for g in sample_groups(txt):
   if 'cad' not in g or set(g['survs'])!=PLAYERS or set(g['near'])!=PLAYERS:continue
   t=int(g['tick']['atMs']);c=g['cad'];s=g['survs']
   span=max([t,int(c['atMs'])]+[int(x['atMs']) for x in s.values()])-min([t,int(c['atMs'])]+[int(x['atMs']) for x in s.values()])
   if span>200:continue
   phase=shared_phase(result,t,s)
   if phase is None:continue
   assert c['auto']=='true' and c['threaded']=='false' and c['base']=='1' and c['limit']=='20' and g['tick']['compute']=='2'
   common={'arm':arm,'phase':phase,'atMs':t,'sampleSpanMs':span,'rate':int(c['rate']),'rateCounter':int(c['counter']),'lastOwnerTickMs':float(c['lastMs']),'levelTPS':float(c['levelTps']),'globalTPS':float(g['tick']['tps']),'active':int(g['tick']['active']),'queued':int(g['tick']['queued']),'serverTick':int(c['serverTick']),'schedulerTick':int(c['schedulerTick'])}
   pair=[]
   for n in sorted(PLAYERS):
    surv=s[n];holes=near(g['near'][n],surv);r=dict(common)
    t0=int(surv['atMs']);cp=client[n][phase];tn=cp['n0']+(t0-cp['w0'])*1_000_000
    gap=next(((a,b) for a,b in cp['gaps'] if a+100_000_000<=tn<=b-100_000_000),None)
    known={(x,z) for ns,x,z in cp['allReceipt'] if ns<=tn-100_000_000}
    cx,cz=int(float(surv['x'])//16),int(float(surv['z'])//16)
    view={(cx+dx,cz+dz) for dx in range(-6,7) for dz in range(-6,7) if dx*dx+dz*dz<(6.5+1.7320508)**2}
    nn={(cx+dx,cz+dz) for dx in range(-1,2) for dz in range(-1,2)}
    assert len(view)==165
    ex=[]
    for h in holes:
     m=re.fullmatch(r'(-?\d+),(-?\d+)@5/8',h['wait'])
     if h['nativeState']=='NEEDS_LIGHTING' and h['ceiling']==11 and m:
      nx,nz=map(int,m.groups());assert abs(nx-h['root'][0])<=1 and abs(nz-h['root'][1])<=1
      ex.append({'root':h['root'],'neighbor':[nx,nz]})
    r.update({'player':n,'playerAtMs':t0,'x':float(surv['x']),'z':float(surv['z']),'center':[cx,cz],'grounded':surv['grounded']=='true','phys':int(surv['nearReady']),'used':int(surv['nearUsed']),'holes':holes,'state5Neighbor':ex,'everKnownNear':len(nn&known),'everKnownView':len(view&known),'gap':list(gap) if gap else None,'gapSec':(gap[1]-gap[0])/1e9 if gap else 0,'gapElapsedSec':(tn-gap[0])/1e9 if gap else None})
    ps.append(r);pair.append(r)
    if gap:pg[(n,phase,gap)].append(r)
   gs.append(dict(common,bothGrounded=all(r['grounded'] for r in pair),physical=min(r['phys'] for r in pair),used=min(r['used'] for r in pair),state5Neighbor=[x for r in pair for x in r['state5Neighbor']],gapPlayerCount=sum(bool(r['gap']) for r in pair)))
  gaps=[]
  for k,v in pg.items():
   n,phase,gap=k
   gaps.append({'player':n,'phase':phase,'gapSec':(gap[1]-gap[0])/1e9,'phaseStartEdge':gap[0]==client[n][phase]['n0'],'phaseEndEdge':gap[1]==client[n][phase]['n1'],'startWallApproxMs':client[n][phase]['w0']+(gap[0]-client[n][phase]['n0'])/1e6,'endWallApproxMs':client[n][phase]['w0']+(gap[1]-client[n][phase]['n0'])/1e6,'nativeSampleCount':len(v),'span':(v[-1]['playerAtMs']-v[0]['playerAtMs'])/1000,'movementXZ':((v[-1]['x']-v[0]['x'])**2+(v[-1]['z']-v[0]['z'])**2)**.5,'centers':len({tuple(r['center']) for r in v}),'samples':p_summary(v),'rows':[{'at':r['playerAtMs'],'center':r['center'],'phys':r['phys'],'used':r['used'],'everKnownNear':r['everKnownNear'],'everKnownView':r['everKnownView'],'rate':r['rate'],'lastMs':r['lastOwnerTickMs'],'levelTPS':r['levelTPS'],'globalTPS':r['globalTPS'],'queue':r['queued'],'exactState5':r['state5Neighbor']} for r in v]})
  data[arm]={'groups':summarize(gs),'holeGroups':summarize([r for r in gs if r['physical']<9]),'noHoleGroups':summarize([r for r in gs if r['physical']==9]),'rateGt1Groups':summarize([r for r in gs if r['rate']>1]),'allPlayers':p_summary(ps),'gapPlayers':p_summary([r for r in ps if r['gap']]),'gapHolePlayers':p_summary([r for r in ps if r['gap'] and r['phys']<9]),'gapNoHolePlayers':p_summary([r for r in ps if r['gap'] and r['phys']==9]),'gapNoHoleKnownNear':p_summary([r for r in ps if r['gap'] and r['phys']==9 and r['everKnownNear']==9]),'gaps':sorted(gaps,key=lambda x:-x['gapSec']),'actualAllGapIntervals':[{ 'player':n,'phase':phase,'gapSec':(b-a)/1e9,'phaseStartEdge':a==cp['n0'],'phaseEndEdge':b==cp['n1'],'startWallApproxMs':cp['w0']+(a-cp['n0'])/1e6,'endWallApproxMs':cp['w0']+(b-cp['n0'])/1e6,'conservativeSampleCount':len(pg.get((n,phase,(a,b)),[]))} for n,cp0 in client.items() for phase,cp in cp0.items() for a,b in cp['gaps']],'playerRows':ps,'groupRows':gs}
  allp+=ps;allg+=gs
 return {'arms':data,'allGroups':summarize(allg),'holeGroups':summarize([r for r in allg if r['physical']<9]),'rateGt1Groups':summarize([r for r in allg if r['rate']>1]),'allPlayers':p_summary(allp),'gapPlayers':p_summary([r for r in allp if r['gap']]),'gapHolePlayers':p_summary([r for r in allp if r['gap'] and r['phys']<9]),'gapNoHolePlayers':p_summary([r for r in allp if r['gap'] and r['phys']==9]),'maxSampleSpanMs':max(r['sampleSpanMs'] for r in allg)}
def network_groups(txt):
    group=None;last=None
    for i,l in enumerate(txt.splitlines(),1):
      if l.startswith('P121_TICK_SAMPLE '):
        if group is not None:yield group
        group={'tick':fields(l),'survs':{},'near':{},'network':{},'line':i};last=None
      elif group is not None and l.startswith('P121_ACTUAL_LEVEL_CADENCE '):
        assert 'cad' not in group;group['cad']=fields(l)
      elif group is not None and l.startswith('P121_SURVIVAL_STATE '):
        f=fields(l);last=f['name'];assert last in PLAYERS and last not in group['survs'];group['survs'][last]=f
      elif group is not None and l.startswith('P121_NEAR_SAMPLE '):
        assert last in group['survs'] and last not in group['near'];group['near'][last]=l
      elif group is not None and l.startswith('R16_NETWORK_READINESS '):
        assert last in group['near'] and last not in group['network']
        m=re.fullmatch(r'R16_NETWORK_READINESS center=(-?\d+),(-?\d+) view=(\d+) visible=(\d+) physical=(\d+) states=\{(.*?)\} physicalStates=\{(.*?)\} complete=(\d+) light=(\d+) available=(\d+) publicationPending=(\d+) ready=(\d+) sendQueue=(\d+) readyQueue=(\d+) loading=(\d+) inFlight=(\d+) sentSet=(\d+) sent=(\d+) threshold=(\d+) chunkLoadCount=(\d+) respawnReady=(true|false) spawned=(true|false)',l);assert m,l
        cx,cz,view,visible,physical=map(int,m.groups()[:5]);sr=group['survs'][last]
        assert [cx,cz]==[int(float(sr['x'])//16),int(float(sr['z'])//16)]
        maps=[{a:int(b) for a,b in re.findall(r'(\w+)=(\d+)',x)} for x in m.groups()[5:7]]
        assert sum(maps[0].values())==visible and sum(maps[1].values())==physical
        d=dict(zip(('complete','light','available','publicationPending','ready','sendQueue','readyQueue','loading','inFlight','sentSet','sent','threshold','chunkLoadCount'),map(int,m.groups()[7:20])))
        d.update({'line':i,'center':[cx,cz],'view':view,'visible':visible,'physical':physical,'states':maps[0],'physicalStates':maps[1],'spawned':m[22]=='true','respawnReady':m[21]=='true'})
        assert d['ready']<=min(d['complete'],d['light'],d['available']) and d['sentSet']<=visible
        group['network'][last]=d
    if group is not None:yield group

def summarize_network(rs):
 c=collections.Counter()
 for r in rs:
  c['samples']+=1
  c['readyEqSentCount']+=r['ready']==r['sentSet']
  c['readyGtSentCount']+=r['ready']>r['sentSet']
  c['readyLtSentCount']+=r['ready']<r['sentSet']
  c['sendQueueZero']+=r['sendQueue']==0;c['publicationPendingZero']+=r['publicationPending']==0
  c['loadingZero']+=r['loading']==0
  c['readyQueuePositive']+=r['readyQueue']>0
  c['inFlightExceedsUnsents']+=r['inFlight']>r['visible']-r['sentSet']
  c['physicalVisibleIncomplete']+=r['complete']<r['visible']
  c['fullReadyVisible']+=r['ready']==r['visible']
  c['sameAllReadyCounts']+=r['ready']==r['sentSet']==r['complete']==r['light']==r['available']
  c['knownViewFull']+=r['everKnownView']==165
  c['nearHole']+=r['nearPhys']<9;c['gap']+=bool(r['gapSec']);c['rateGt1']+=r['rate']>1
 if rs:
  c['maxReadyQueue']=max(r['readyQueue'] for r in rs);c['maxConditionalExtraInFlight']=max(max(0,r['inFlight']-(r['visible']-r['sentSet'])) for r in rs)
  c['minReady']=min(r['ready'] for r in rs)
 return dict(c)

def inspect_network(raw):
 z=zipfile.ZipFile(io.BytesIO(raw));data={};allr=[]
 for arm in ARMS:
  base='pair-evidence/'+arm+'/'
  result=json.loads(z.read(base+'result.json'))
  txt=re.sub(r'\x1b\[[0-9;]*m','',z.read(base+'server.log').decode())
  client={n:receipt_client(z.read(base+n+'.log').decode(),result,n) for n in PLAYERS}
  rr=[]
  for g in network_groups(txt):
   if 'cad' not in g or set(g['survs'])!=PLAYERS or set(g['near'])!=PLAYERS:continue
   t=int(g['tick']['atMs']);c=g['cad'];s=g['survs']
   span=max([t,int(c['atMs'])]+[int(x['atMs']) for x in s.values()])-min([t,int(c['atMs'])]+[int(x['atMs']) for x in s.values()])
   if span>200:continue
   phase=shared_phase(result,t,s)
   if phase is None:continue
   for n,r in g['network'].items():
    assert r['spawned'] and r['respawnReady'] and r['view']==6 and r['visible']==165 and r['physical']==621
    surv=s[n];cp=client[n][phase];tn=cp['n0']+(int(surv['atMs'])-cp['w0'])*1_000_000
    gap=next(((a,b) for a,b in cp['gaps'] if a+100_000_000<=tn<=b-100_000_000),None)
    known={(x,z) for ns,x,z in cp['allReceipt'] if ns<=tn-100_000_000}
    cx,cz=r['center'];view={(cx+dx,cz+dz) for dx in range(-6,7) for dz in range(-6,7) if dx*dx+dz*dz<(6.5+1.7320508)**2}
    r.update({'arm':arm,'phase':phase,'player':n,'atMs':int(surv['atMs']),'sampleSpanMs':span,'nearPhys':int(surv['nearReady']),'nearUsed':int(surv['nearUsed']),'rate':int(c['rate']),'lastOwnerTickMs':float(c['lastMs']),'levelTPS':float(c['levelTps']),'globalTPS':float(g['tick']['tps']),'queued':int(g['tick']['queued']),'everKnownView':len(view&known),'gapSec':(gap[1]-gap[0])/1e9 if gap else 0})
    rr.append(r)
  allr+=rr
  data[arm]={'all':summarize_network(rr),'gap':summarize_network([r for r in rr if r['gapSec']]),'gapNoHole':summarize_network([r for r in rr if r['gapSec'] and r['nearPhys']==9]),'gapHole':summarize_network([r for r in rr if r['gapSec'] and r['nearPhys']<9]),'rows':rr}
 return {'all':summarize_network(allr),'gap':summarize_network([r for r in allr if r['gapSec']]),'gapNoHole':summarize_network([r for r in allr if r['gapSec'] and r['nearPhys']==9]),'gapHole':summarize_network([r for r in allr if r['gapSec'] and r['nearPhys']<9]),'arms':data}
def barrier_association(raw,correlation):
 z=zipfile.ZipFile(io.BytesIO(raw));out={};tot=collections.Counter()
 WAIT=re.compile(r'^([0-9:]+).*?Cross-chunk apply (waiting|ready) chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$')
 BAR=re.compile(r'^INFO: \[PNX-Terra\] Cross-chunk barrier pending target=ChunkPos\[x=(-?\d+), z=(-?\d+)\] expected=(\d+) completed=(\d+) acceptedInFlight=(\d+) retryableMissing=(\d+) activeSessions=(\d+) firstMissing=(\[.*\]) inFlightSamples=(\[.*\])$')
 PERSIST=re.compile(r'^([0-9:]+).*?Cross-chunk target persisted chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$')
 def secs(a,b):
  f=lambda x: int(x[:2])*3600+int(x[3:5])*60+int(x[6:])
  return f(b)-f(a)
 for arm in ARMS:
  base='pair-evidence/'+arm+'/'
  lines=re.sub(r'\x1b\[[0-9;]*m','',z.read(base+'server.log').decode()).splitlines()
  tickline={};waits=collections.defaultdict(list);bars=collections.defaultdict(list);persist=collections.defaultdict(list)
  for i,l in enumerate(lines,1):
   if l.startswith('P121_TICK_SAMPLE '):
    f=fields(l);tickline[int(f['atMs'])]=i
   if m:=WAIT.fullmatch(l):
    time,ev,x,zz=m.groups();waits[(int(x),int(zz))].append({'line':i,'time':time,'event':ev})
   if m:=BAR.fullmatch(l):
    x,zz,e,c,a,r,s,f,ifs=m.groups();e,c,a,r,s=map(int,(e,c,a,r,s));assert e==c+a+r+s
    bars[(int(x),int(zz))].append({'line':i,'expected':e,'completed':c,'acceptedInFlight':a,'retryableMissing':r,'activeSessions':s,'firstMissing':f,'inFlightSamples':ifs})
   if m:=PERSIST.fullmatch(l):
    time,x,zz=m.groups();persist[(int(x),int(zz))].append({'line':i,'time':time})
  counter=collections.Counter();details=[];req=collections.Counter()
  for p in correlation['arms'][arm]['playerRows']:
   for h in p['holes']:
    if p['phys']<9: req[(h['nativeState'],h['request'],h['queued'],h['driven'],h['explicitDemand'])]+=1
   for h in p['state5Neighbor']:
    key=tuple(h['neighbor']);line=tickline[p['atMs']];pre=[r for r in waits[key] if r['line']<line];post=[r for r in waits[key] if r['line']>line];prior=[r for r in bars[key] if r['line']<line]
    d={'player':p['player'],'phase':p['phase'],'atMs':p['atMs'],'gapSec':p['gapSec'],'tickLine':line,'root':h['root'],'neighbor':h['neighbor'],'priorWaitReady':pre[-1] if pre else None,'nextWaitReady':post[0] if post else None,'priorBarrier':prior[-1] if prior else None}
    counter['occurrences']+=1
    if pre and post and pre[-1]['event']=='waiting' and post[0]['event']=='ready':
     counter['waitBeforeReadyAfter']+=1;d['coarseWaitSeconds']=secs(pre[-1]['time'],post[0]['time'])
    if prior:
     counter['priorBarrier']+=1;q=prior[-1]
     counter['priorRetryable0']+=q['retryableMissing']==0
     counter['priorAcceptedOnly']+=(q['retryableMissing']==0 and q['activeSessions']==0 and q['acceptedInFlight']>0)
     counter['priorNoExactAnchorNames']+=(q['firstMissing']=='[]' and q['inFlightSamples']=='[]')
    details.append(d)
  tot.update(counter)
  out[arm]={'summary':dict(counter),'nativeHoleRequestRows':[{'key':list(k),'count':v} for k,v in sorted(req.items())],'occurrences':details}
  if arm=='off':
   longest=correlation['arms'][arm]['gaps'][0];keys={tuple(x) for r in longest['rows'] for h in r['exactState5'] for x in (h['root'],h['neighbor'])}
   out[arm]['longestCensoredGapTargetEvents']=[{'coord':list(k),'waitReady':waits[k],'barriers':bars[k],'persist':persist[k]} for k in sorted(keys)]
 return {'all':dict(tot),'arms':out}

if __name__=='__main__':
 raw=Path(sys.argv[1]).read_bytes()
 correlation=inspect(raw)
 print(json.dumps({'scope':'exact archived native Stage773c retrospective bounded callback adjacency; no causal claim, no actual mobile, no native execution or selection','artifact':18456152832,'archiveSHA256':EXPECTED_SHA,'correlation':correlation,'network':inspect_network(raw),'barriers':barrier_association(raw,correlation),'productionAcceptance':False,'selected':False},sort_keys=True,separators=(',',':')))
