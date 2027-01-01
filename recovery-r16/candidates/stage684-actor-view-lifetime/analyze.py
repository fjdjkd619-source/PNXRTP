from pathlib import Path
import json,re,sys,math
root=Path(sys.argv[1])
def read(mode):
 p=root/mode;s=(p/'server.log').read_text(errors='replace');c=(p/'client.log').read_text(errors='replace')
 r=json.loads((p/'driver.json').read_text())
 assert r['status']=='complete' and r['serverExit']==0 and r['clientExit']==0 and len(r['cpuAffinity'])==3,r
 assert not any(x in s for x in ('P121_STAGE684_FIXTURE_FAILURE','P121_STAGE684_TRACE_ERROR','Permanent chunk generation failure')) and 'generation halted' not in s.lower()
 starts=re.findall(r'P121_STAGE684_FIXTURE_CREATED runtime=(-?\d+) unique=(-?\d+) ax=(-?\d+) az=(-?\d+) bx=(-?\d+) bz=(-?\d+)',s);assert len(starts)==1,starts
 rid,uid,ax,az,bx,bz=map(int,starts[0]);assert abs(ax-bx)+abs(az-bz)==16
 phases={}
 for raw in re.findall(r'P121_STAGE684_FIXTURE_PHASE ([^\r\n]+)',s):
  fields=dict(re.findall(r'(\w+)=(\w+)',raw));name=fields.pop('phase');assert name not in phases;phases[name]=fields
 assert list(phases)==['before','removed','withinLost','enterSent','enterUnsent'],phases
 stale=mode=='off'
 assert phases['before']=={'viewer':'true'}
 assert phases['removed']=={'sentA':'false','sentB':'true','retained':'true','noLoader':'true','alive':'true','viewer':str(stale).lower()},phases
 assert phases['withinLost']=={'viewer':str(stale).lower()}
 assert phases['enterSent']=={'viewer':'true'} and phases['enterUnsent']=={'viewer':'false','alive':'true'}
 assert s.count('P121_STAGE684_FIXTURE_DONE')==1 and c.count('LOCAL684_CLIENT_DONE')==1
 wire=re.findall(r'LOCAL684_WIRE x=(-?\d+) z=(-?\d+) sections=(\d+) blockBiomeBorderExact=true nbtTailUnparsedBytes=(\d+)',c)
 received={(int(x),int(z)) for x,z,n,tail in wire}
 assert (ax>>4,az>>4) in received and (bx>>4,bz>>4) in received and all(1<=int(n)<=24 and int(tail)>0 for x,z,n,tail in wire),('actual full-inline source/neighbor wire proof missing',len(wire),starts)
 # Actual client packet receipt order for the sole created fixture actor. Ignore other entities.
 events=[]
 for l in c.splitlines():
  m=re.search(r'LOCAL684_ADD runtime=(-?\d+) unique=(-?\d+)',l)
  if m and int(m[1])==rid and int(m[2])==uid:events.append('add')
  m=re.search(r'LOCAL684_REMOVE unique=(-?\d+)',l)
  if m and int(m[1])==uid:events.append('remove')
  m=re.search(r'LOCAL684_MOVE runtime=(-?\d+) x=([-+0-9.eE]+)',l)
  if m and int(m[1])==rid:
   x=float(m[2])
   for name,value in [('before',ax+.125),('lost',ax+.375),('sent',bx+.5),('unsent',ax+.625)]:
    if x==value:events.append(name)
 want=['add','before','lost','sent','remove'] if stale else ['add','before','remove','add','sent','remove']
 # Normal resend after restored radius may add a new viewer; require the entire controlled sequence first.
 assert events[:len(want)]==want and 'unsent' not in events,('actual client actor sequence mismatch',mode,events,want)
 assert events.count('before')==1 and events.count('sent')==1 and events.count('lost')==int(stale)
 retained=re.findall(r'P121_STAGE684_RETAINED_VIEW_DETACH wasSent=true unloadAllowed=false viewers=(\d+)',s)
 assert (len(retained)>0)==(not stale)
 anomaly=[l for l in s.splitlines() if 'P121_STAGE684_ACTOR ' in l and 'kind=MOVE wire=delta sourceKnown=true ownerKnown=true ownerUsed=false' in l and 'viewer=true' in l]
 if stale:assert anomaly,'no actual accepted stale movement witness'
 ev=dict(l.split() for l in (p/'cgroup-memory-events.txt').read_text().splitlines());peak=int((p/'cgroup-memory-peak.txt').read_text())
 assert int(ev['oom'])==int(ev['oom_kill'])==0 and peak<=5905580032,(ev,peak)
 return {'nativePhases':phases,'actualClientActorPackets':events,'retainedCleanupObservations':len(retained),'acceptedStaleMoveObservations':len(anomaly),'receivedWireStructureColumns':len(received),'nativeServerExit':0,'clientExit':0,'cgroupPeakBytes':peak,'oomKill':0}
d={m:read(m) for m in ('off','on')}
d.update(passSpecificViewerLifetime=True,scope='actual hosted loopback client native packets + controlled exact sent-radius removal; not ordinary survival, actual mobile renderer or speed proof',productionAcceptance=False)
(root/'stage684-result.json').write_text(json.dumps(d,indent=2));print('P121_STAGE684_RESULT',json.dumps(d,indent=2))
