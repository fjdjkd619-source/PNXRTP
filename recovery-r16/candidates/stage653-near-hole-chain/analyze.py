#!/usr/bin/env python3
"""Stage653: pair actual client first LevelChunk receipt and owner-tick chain.
All timestamps are realtime wall ms on the same isolated hosted runner, not network
endpoint synchronization. Exclude boundary ties/receipts within sample brackets.
No event order beyond bracket; observed states may change concurrently.
"""
from pathlib import Path
from collections import Counter
import json,re,sys

CHAIN=re.compile(r'P121_NEAR_CHAIN n=(\d+) name=(\S+) center=(-?\d+),(-?\d+) beginMs=(\d+) endMs=(\d+) x=(-?[\d.]+) z=(-?[\d.]+) flying=(true|false) rows=(\S+)')
ROW=re.compile(r'(-?\d+),(-?\d+):(\w+):([01]{7}):([01]{11})')
RECEIPT=re.compile(r'LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=(\d+) atNanos=(\d+) wallMs=(\d+)')
START=re.compile(r'LOCAL_MOTION_PHASE_START mode=(\S+) [^\n]* startNanos=(\d+) wallMs=(\d+)')
END=re.compile(r'LOCAL_MOTION_PHASE_END mode=(\S+) [^\n]* endNanos=(\d+) wallMs=(\d+)')
PHASES=('slow-flight','fast-flight')
NAMES=('R16FixtureA','R16FixtureB')

def reason(state,n,c):
    complete,light,avail,pub,discard,demand,retained=n
    sent,view,radius,flight,loading,sendq,readyq,pending,live,same,resolve=c
    if sent:return 'server_sent_client_not_seen'
    if not view or not radius or not retained:return 'retention_or_view_missing'
    if state=='null' or discard:return 'physical_missing_or_discarded'
    if not complete:return 'native_incomplete'
    if not light:return 'native_light_missing'
    if pub:return 'native_publication_pending'
    if not avail:return 'native_unavailable'
    if pending and (not live or not resolve):return 'ready_pending_reference_not_resolved'
    if readyq:return 'ready_to_send_queue'
    if loading:return 'ready_loading_queue'
    if sendq:return 'ready_send_queue'
    if flight or pending:return 'ready_pending_or_inflight'
    return 'ready_no_observed_player_queue'

def client(path):
    log=path.read_text(errors='replace')
    receipts={}
    for x,z,payload,_,ms in RECEIPT.findall(log):
        key=int(x),int(z)
        assert int(payload)>0 and key not in receipts,(path,'duplicate or empty unique receipt',key)
        receipts[key]=int(ms)
    raw_count=log.count('LOCAL_RECEIVED_COORD ')
    assert raw_count==len(receipts) and raw_count>0,(path,'incomplete receipt clock annotation',len(receipts),raw_count)
    starts={m:int(ms) for m,_,ms in START.findall(log)}
    ends={m:int(ms) for m,_,ms in END.findall(log)}
    assert set(starts)==set(ends)==set(PHASES),(path,starts,ends)
    assert all(starts[m]<ends[m] for m in PHASES),(path,'invalid phase interval')
    assert ends[PHASES[0]]<=starts[PHASES[1]],(path,'overlapping phase intervals')
    return receipts,{m:(starts[m],ends[m]) for m in PHASES}

def parse(root):
    log=(root/'server.log').read_text(errors='replace')
    assert 'P121_NEAR_CHAIN_FAILED' not in log and 'P121_NEAR_CHAIN_CAPPED' not in log,(root,'native chain sampler failed or capped')
    clients={name:client(root/(name+'.log')) for name in NAMES}
    out={name:{mode:{'samples':0,'rows':0,'ambiguousClockRows':0,'actualClientMissingRows':0,
                     'seenBeforeRows':0,'nativeReadyRows':0,'serverSentRows':0,'noDemandMissingRows':0,
                     'cause':Counter(),'nativeState':Counter(),'missingNativeFlags':Counter(),'missingPlayerFlags':Counter(),
                     'maxBracketMs':0,'minUnambiguousClientCoverage':9,'distinctMissing':set(),
                     'samplesWithUnambiguousCoverage':0,'flyingSamples':0}
                for mode in PHASES} for name in NAMES}
    last_sample=0
    count=0
    for hit in CHAIN.finditer(log):
        seq,name,cx,cz,begin,end,x,z,fly,raw=hit.groups()
        seq,cx,cz,begin,end=map(int,(seq,cx,cz,begin,end))
        assert seq==last_sample+1 and name in clients and begin<=end,(root,'sample order/clock invalid',seq)
        last_sample=seq
        count+=1
        rows=[]
        for item in raw.split(';'):
            row=ROW.fullmatch(item)
            assert row,(root,'malformed chain row',item)
            xx,zz,state,n,c=row.groups()
            rows.append(((int(xx),int(zz)),state,tuple(v=='1' for v in n),tuple(v=='1' for v in c),n,c))
        assert len(rows)==9 and {key for key,*_ in rows}=={(cx+dx,cz+dz) for dx in (-1,0,1) for dz in (-1,0,1)},(root,'near geometry invalid')
        receipts,bounds=clients[name]
        # Phase must fully contain owner snapshot, otherwise discard boundary sample.
        matched=[m for m,(a,b) in bounds.items() if a<begin<=end<b]
        assert len(matched)<=1,(root,'overlap')
        if not matched:continue
        d=out[name][matched[0]]
        d['samples']+=1
        d['rows']+=9
        d['flyingSamples']+=fly=='true'
        d['maxBracketMs']=max(d['maxBracketMs'],end-begin)
        seen=ambiguous=0
        for key,state,n,c,nraw,craw in rows:
            complete,light,avail,pub,discard,demand,retained=n
            d['nativeReadyRows']+=complete and light and avail and not pub and not discard
            d['serverSentRows']+=c[0]
            t=receipts.get(key)
            if t is not None and t<begin:
                seen+=1
                d['seenBeforeRows']+=1
                continue
            if t is not None and begin<=t<=end:
                ambiguous+=1
                d['ambiguousClockRows']+=1
                continue
            d['actualClientMissingRows']+=1
            d['distinctMissing'].add(key)
            d['noDemandMissingRows']+=not demand
            d['cause'][reason(state,n,c)]+=1
            d['nativeState'][state]+=1
            d['missingNativeFlags'][nraw]+=1
            d['missingPlayerFlags'][craw]+=1
        if not ambiguous:
            d['samplesWithUnambiguousCoverage']+=1
            d['minUnambiguousClientCoverage']=min(d['minUnambiguousClientCoverage'],seen)
    assert count>0 and log.count('P121_NEAR_CHAIN n=')==count,(root,'chain parse coverage')
    for name in NAMES:
        for mode,d in out[name].items():
            assert d['samples']>=3 and d['flyingSamples']>0,(root,'phase witness absent',name,mode,d['samples'])
            assert d['rows']==d['seenBeforeRows']+d['ambiguousClockRows']+d['actualClientMissingRows']
            assert sum(d['cause'].values())==d['actualClientMissingRows']
            d['distinctMissing']=len(d['distinctMissing'])
            if not d['samplesWithUnambiguousCoverage']:d['minUnambiguousClientCoverage']=None
    return {'nativeOwnerSamples':count,'players':out}

def main():
    root=Path(sys.argv[1])
    print('P121_STAGE653_NEAR_CHAIN_ACTUAL '+json.dumps({
       'scope':'Both arms actual isolated native 3CPU fixture; slow-flight 5.333 blocks/s is a survival-speed PROXY, not grounded survival or real phone. Native flags/queue and client first receipt are time-bracketed observations, not causal stages. No change to prior strict motion gate.',
       'nativeBits':'complete light available publicationPending discarded completeDemand viewRetained',
       'playerBits':'serverSent serverView inRadius inFlight loading sendQueue readyQueue pending liveReference samePhysical resolveIdentity',
       'off':parse(root/'off'),'on':parse(root/'on')
    },sort_keys=True))

def selftest():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as folder:
        root=Path(folder)
        for name in NAMES:
            lines=['LOCAL_RECEIVED_COORD 0 0 bytes=10 atNanos=49 wallMs=50',
                   'LOCAL_RECEIVED_COORD 1 1 bytes=10 atNanos=109 wallMs=110']
            for mode,start,end in (('slow-flight',100,200),('fast-flight',300,400)):
                lines += [f'LOCAL_MOTION_PHASE_START mode={mode} coords=2 x=0 z=0 startNanos=1 wallMs={start}',
                          f'LOCAL_MOTION_PHASE_END mode={mode} before=2 after=2 seconds=24.0 x=0 z=0 corrections=0 endNanos=2 wallMs={end}']
            (root/(name+'.log')).write_text('\n'.join(lines))
        rows=';'.join(f'{x},{z}:COMPLETE:1110011:01100010000' for x in (-1,0,1) for z in (-1,0,1))
        lines=[]
        for start in (110,120,130,310,320,330):
            for name in NAMES:
                lines.append(f'P121_NEAR_CHAIN n={len(lines)+1} name={name} center=0,0 beginMs={start} endMs={start+1} x=0.0 z=0.0 flying=true rows={rows}')
        (root/'server.log').write_text('\n'.join(lines))
        p=parse(root)
        for name in NAMES:
            slow=p['players'][name]['slow-flight']
            fast=p['players'][name]['fast-flight']
            assert slow['samples']==3 and slow['ambiguousClockRows']==1 and slow['actualClientMissingRows']==21 and slow['cause']['ready_to_send_queue']==21
            assert fast['samples']==3 and fast['ambiguousClockRows']==0 and fast['actualClientMissingRows']==21
        assert reason('NEEDS_LIGHTING',(False,False,True,False,False,True,True),(False,True,True,True,False,False,True,True,True,True,True))=='native_incomplete'
        assert reason('COMPLETE',(True,True,True,True,False,True,True),(False,True,True,True,False,False,True,True,True,True,True))=='native_publication_pending'
        print('P121_STAGE653_ANALYZER_CONTRACT_PASS')

if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]=='--selftest':selftest()
    else:main()
