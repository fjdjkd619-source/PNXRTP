from pathlib import Path
import re,sys,json
root=Path(sys.argv[1])
def read(mode):
    p=root/mode/'server.log'
    if not p.exists():return {}
    s=p.read_text(errors='replace');rows=[]
    for line in s.splitlines():
        p=re.search(r'(P121_STAGE674_(?:INJECT|LEAF))\s+(.+)',line)
        if p:rows.append((p[1],dict(re.findall(r'(\w+)=([^\s]+)',p[2])),line))
    a=[(r,l) for k,r,l in rows if k.endswith('INJECT') and r.get('phase')=='before']
    b=[(r,l) for k,r,l in rows if k.endswith('INJECT') and r.get('phase')=='after']
    if len(a)!=1 or len(b)!=1:return {'missingOrAmbiguous':len(a)+len(b)}
    before,line=a[0];after,other=b[0];target=before['target'];leaf=before['leaf']
    x,z=target.split(',')
    if after.get('target')!=target or after.get('leaf')!=leaf:return {'identityMismatch':True}
    marks=[(r,l) for k,r,l in rows if k.endswith('LEAF') and r.get('target')==target and r.get('leaf')==leaf]
    de=[(r,l) for r,l in marks if r['phase']=='defer' and r['pending']=='true' and r['available']=='false']
    replay=[(r,l) for r,l in marks if r['phase']=='replay' and r['pending']=='false' and r['available']=='true']
    ack=[l for l in s.splitlines() if f'P121_REFINED_ACK_PROOF x={x} z={z} ' in l]
    raw=[l for l in s.splitlines() if f'P121_REFINED_RAW_PROOF x={x} z={z} ' in l]
    corresponding=[(r,l) for r,l in replay if any(r['seq']==d['seq'] for d,_ in de)]
    order=bool(raw and ack and corresponding and s.index(other)<s.index(raw[0])<s.index(ack[0])<s.index(corresponding[0][1]))
    exactRaw=[];rawLineIndices=[];rawMarkerCount=0
    lines=s.splitlines()
    for i,l in enumerate(lines):
        if 'P121_STAGE681_RAW_COMPARE target=5,12 ' in l:rawMarkerCount+=1
        p=re.search(r'P121_STAGE681_RAW_COMPARE target=5,12 diff=(\d+) leafBit=(true|false) cells=(\d+) expected=([a-f0-9]{64}) actual=([a-f0-9]{64})',l)
        if p:
            exactRaw.append(dict(zip(('diff','leafBit','cells','expected','actual'),p.groups())))
            rawLineIndices.append(i)
    # OFF intentionally halts; level close may retry the already-failed prepared target.
    # Admit repeats only with the same full observation and native close-retry evidence.
    stop=next((i for i,l in enumerate(lines) if 'Stopping the server' in l),None)
    halted=next((i for i,l in enumerate(lines) if 'Permanent chunk generation failure' in l and 'generation halted' in l.lower()),None)
    closeRetryConfirmed=(len(exactRaw)>1 and stop is not None and halted is not None
        and rawLineIndices[0]<halted<stop<rawLineIndices[1]
        and all(r==exactRaw[0] for r in exactRaw)
        and all(any('PnxGenerationJournalRuntime.persistPreparedTargetDuringClose(' in l for l in lines[i+1:j])
                and any(f'projected-cell hash mismatch ChunkPos[x={x}, z={z}]' in l for l in lines[i+1:j])
                for i,j in zip(rawLineIndices[1:],rawLineIndices[2:]+[len(lines)])))
    source=s.count('P121_STAGE681_REQUEST phase=source x=4 z=11 state=COMPLETE')==1
    targetRequest=s.count('P121_STAGE681_REQUEST phase=target x=5 z=12 state=COMPLETE sourcePublished=true')==1
    ready=s.count('P121_STAGE681_TARGET_READY target=5,12 complete=true pending=false available=true')==1
    return dict(exactRaw=exactRaw,exactRawCount=len(exactRaw),rawMarkerCount=rawMarkerCount,rawLineNumbers=[i+1 for i in rawLineIndices],rawCloseRepeatConfirmed=closeRetryConfirmed,sourceRequest=source,targetRequest=targetRequest,targetReady=ready,before=before,after=after,defer=[r for r,l in de],replay=[r for r,l in corresponding],raw=len(raw),ack=len(ack),proofReplayOrder=order,
                mismatch=bool(re.search(r'projected-cell hash mismatch.*ChunkPos\[x='+re.escape(x)+r', z='+re.escape(z)+r'\]',s)),halt=('HALTED' in s or 'Permanent chunk generation failure' in s and 'generation halted' in s.lower()))
d={mode:read(mode) for mode in ('off','on')}
a,b=d['off'],d['on']
def sameTarget(r,allowCloseRepeats=False):
    rawCount=r.get('exactRawCount',0)
    rawValid=rawCount==r.get('rawMarkerCount') and (rawCount==1 or (allowCloseRepeats and rawCount>1 and r.get('rawCloseRepeatConfirmed')))
    return r.get('sourceRequest') and r.get('targetRequest') and r.get('before',{}).get('target')=='5,12' and r.get('before',{}).get('leaf')=='80,66,192' and r.get('before',{}).get('diff')=='0' and r.get('before',{}).get('pending')=='true' and r.get('before',{}).get('available')=='false' and rawValid
rawa=a.get('exactRaw',[{}])[0] if a.get('exactRaw') else {}
rawb=b.get('exactRaw',[{}])[0] if b.get('exactRaw') else {}
d['actualTargetGuardPass']=bool(sameTarget(a,allowCloseRepeats=True) and sameTarget(b) and a['before'].get('src')==b['before'].get('src')
    and a['before'].get('sha')==b['before'].get('sha')==rawa.get('expected')==rawb.get('expected')
    and a['before'].get('cells')==b['before'].get('cells')==rawa.get('cells')==rawb.get('cells')
    and a['after'].get('update')=='true' and a['after'].get('exact')=='false' and a['after'].get('diff')=='1'
    and rawa.get('diff')=='1' and rawa.get('leafBit')=='true' and rawa.get('actual')!=rawa.get('expected')
    and a['mismatch'] and a['halt'] and a['ack']==0 and not a['targetReady']
    and b['after'].get('update')=='false' and b['after'].get('exact')=='true' and b['after'].get('diff')=='0'
    and rawb.get('diff')=='0' and rawb.get('leafBit')=='false' and rawb.get('actual')==rawb.get('expected')
    and b['targetReady'] and b['proofReplayOrder'])
d['exactOfflineProjectionMatch']=(rawa.get('expected')=='69adc25e835299fb8a49b9b095ef47c7cf535f1ca746254f4c1faaf5849c835e' and rawa.get('cells')=='844')
d['exactOfflineRawFailureMatch']=(rawa.get('actual')=='eaccfd6af92c5295381ee25dbff092ff164f8fc78a13f06b7c6ebe231884290d')
(root/'stage681-real-target-native-guard.json').write_text(json.dumps(d,indent=2))
print('P121_STAGE681_EXACT',json.dumps(d,indent=2))
assert d['actualTargetGuardPass'],'No exact actual native target guard/ACK/replay witness; inconclusive and not release'
