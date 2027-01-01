#!/usr/bin/env python3
"""Stage708 diagnostic-only exact same owner-on adapter and native explicit/global close comparison."""
import gzip,hashlib,json,re,struct,sys,pathlib
base=pathlib.Path(sys.argv[1]);issues=[];diagnosticIssues=[];report={};r={}
SH=r'[a-f0-9]{64}';POS=r'ChunkPos\[x=(-?\d+), z=(-?\d+)\]'
CORE='4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569'
ADAPTER='fa301fa91c35c1e61a78d92c7d90ff01eeb44ada091b4786a3279fa308abb2ae'
NETWORK='ip=127.0.0.1 mode=builtin stun=0 ice=0 advertise=127.0.0.1 query=false signaling=27052 udp=27052 levelThread=false'
snapKeys=('mode','seq','elapsedMs','serverRunning','levelClosing','runtimeState','schedulerClosed','tickets','requesterCalls','sessions','accepted','submitting','queueObserved','nativeInFlight','nativeSuspended','nativePending','managerRunning','finalPending','finalPersisting','finalScheduled','finalActive','ownerInSchedulerClose','ownerInRuntimeClose','ownerInGlobal','rows')
ints={'seq','elapsedMs','tickets','requesterCalls','sessions','accepted','submitting','nativeInFlight','nativeSuspended','nativePending','finalPending','finalPersisting','finalScheduled','finalActive'}
bools={'serverRunning','levelClosing','schedulerClosed','queueObserved','managerRunning','ownerInSchedulerClose','ownerInRuntimeClose','ownerInGlobal'}
def snapshot(line,mode):
    words=line.split();assert len(words)==len(snapKeys),line[:100]
    out={}
    for token,k in zip(list(words),snapKeys):
        a,b=token.split('=',1);assert a==k and b
        if k in ints:assert re.fullmatch(r'\d+',b);b=int(b)
        if k in bools:assert b in ('true','false');b=b=='true'
        out[k]=b
    assert out['mode']==mode and out['runtimeState'] in ('OPEN','CLOSING','CLOSED') and out['accepted']<=4096
    rows={}
    for row in ([] if out['rows']=='-' else out['rows'].split(';')):
        coord,demand,state,active,refs,tail=row.split(':',5);queue,submitting=tail.rsplit(':',1)
        assert re.fullmatch(r'-?\d+,-?\d+',coord) and coord not in rows
        assert demand=='-' or re.fullmatch(r'\d+',demand)
        assert re.fullmatch(r'[A-Z_]+',state) and active in ('true','false') and re.fullmatch(r'\d+',refs)
        assert queue in ('-','?') or re.fullmatch(r'[A-Z_]+:(?:true|false)(?:\+[A-Z_]+:(?:true|false))*',queue)
        assert (queue!='?')==out['queueObserved'] and submitting in ('true','false')
        rows[coord]={'demandTargetNativeId':None if demand=='-' else int(demand),'physicalState':state,'activeState':active=='true','generationTaskRefs':int(refs),'registeredQueue':queue,'submitting':submitting=='true'}
    assert len(rows)==out['accepted']
    out['rows']=rows
    return out
def replay_preserved_wal(path,driver):
    # Independent analyzer replays the archived copy, not the original native
    # pathname or driver's result. Validate compressed file and uncompressed bytes.
    q={'archiveExists':path.is_file(),'archiveHashPass':False,'originalHashPass':False,
       'crcReplayPass':False,'ackMapPass':False,'frames':0,'ackFrames':0,'uniqueAcks':0,'error':None}
    acks={};size=0;digest=hashlib.sha256()
    try:
        assert path.is_file() and not path.is_symlink(),'stopped native WAL archive absent'
        with path.open('rb') as f:archive_sha=hashlib.file_digest(f,'sha256').hexdigest()
        assert path.stat().st_size==driver['stoppedWalGzipBytes'] and archive_sha==driver['stoppedWalGzipSha256'],'gzip size/SHA mismatch'
        q['archiveHashPass']=True
        # First pass reads the whole original payload, even when WAL parsing later fails.
        with gzip.open(path,'rb') as f:
            while block:=f.read(1024*1024):digest.update(block);size+=len(block)
        q['originalSha256']=digest.hexdigest();q['originalBytes']=size
        assert size==driver['stoppedWalBytes'] and q['originalSha256']==driver['stoppedWalSha256'],'decompressed original size/SHA mismatch'
        q['originalHashPass']=True
        polynomial=0x82f63b78
        lookup=[]
        for byte in range(256):
            v=byte
            for _ in range(8):v=(v>>1)^(polynomial if v&1 else 0)
            lookup.append(v)
        with gzip.open(path,'rb') as f:
            while True:
                hdr=f.read(8)
                if not hdr:break
                assert len(hdr)==8,'truncated native header'
                magic,n=struct.unpack('>II',hdr);assert magic==0x50584a31 and 14<=n<=size,'invalid frame header'
                payload=f.read(n);tail=f.read(4);assert len(payload)==n and len(tail)==4,'truncated native frame'
                crc=0xffffffff
                for octet in payload:crc=lookup[(crc^octet)&255]^(crc>>8)
                assert (crc^0xffffffff)==int.from_bytes(tail,'big'),'native frame CRC32C mismatch'
                version,kind,sequence=struct.unpack_from('>BBq',payload)
                q['frames']+=1
                assert version==4 and sequence==q['frames'],'native sequence/version mismatch'
                if kind!=4:continue
                q['ackFrames']+=1
                wl=struct.unpack_from('>i',payload,10)[0]
                assert 0<=wl<=len(payload)-26,'invalid ACK world length'
                offset=14+wl
                x,z,glen=struct.unpack_from('>iii',payload,offset)
                assert glen==64 and offset+12+glen==len(payload),'invalid ACK digest length'
                value=payload[offset+12:].decode('ascii');assert re.fullmatch(SH,value)
                key=f'{x},{z}'
                assert key not in acks or acks[key]==value,'conflicting ACK digest'
                acks[key]=value
        q['uniqueAcks']=len(acks)
        q['crcReplayPass']=q['frames']>0
        q['ackMapPass']=q['crcReplayPass'] and q['frames']==driver['walFrames'] and q['ackFrames']==driver['walAckFrames'] and acks==driver['acks']
        assert q['ackMapPass'],'independent frame count/ACK count/digest map differs from driver'
    except Exception as exc:q['error']=type(exc).__name__+': '+str(exc)
    return q
def targets(shape,log):return {','.join(x) for x in re.findall(shape+POS,log)}
for mode in ('explicit','global'):
    p=base/mode; q={'mode':mode,'nativeClean':False,'durableWitnessPass':False};report[mode]=q
    try:
        d=json.loads((p/'driver.json').read_text());r[mode]=d
        q['independentStoppedWalReplay']=replay_preserved_wal(p/'stopped-native.wal.gz',d)
        log=(p/'server.log').read_text(errors='replace');lines=log.splitlines()
        assert d['seed']==20261228 and d['arm']==mode and d['closeMode']==mode and d['closeOwnerFlag']=='true'
        assert d['core']==d['coreAfter']==CORE and d['adapter']==d['adapterAfter']==ADAPTER
        assert d['policyBefore']==d['policyAfter'] and re.fullmatch(SH,d['policyBefore'])
        assert len(d['cpuAffinity'])==3 and d['cgroup']=={'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'300000 100000'}
        cg=dict(x.split() for x in (p/'cgroup-memory-events.txt').read_text().splitlines())
        peak=int((p/'cgroup-memory-peak.txt').read_text())
        assert int(cg['oom'])==int(cg['oom_kill'])==0 and 0<peak<=5905580032
        assert d.get('runtimeOpenRows') and len(d['runtimeOpenRows'])==1 and 0<=int(d['runtimeOpenRows'][0])<60000
        assert d.get('networkProofRows')==[NETWORK] and d['externalStunMarkers']==0 and not d['nativeRleMarkers']
        assert json.loads((p/'network-preboot.json').read_text())==['  ip: 127.0.0.1','  enableQuery: false','    signalingMode: builtin','    signalingPort: 27052','    udpPort: 27052','    ice-servers: []','    stun-servers: []','    advertise-addresses: ["127.0.0.1"]','  levelThread: false']
        q['peakBytes']=peak
        trig=re.findall(r'P121_STAGE700 TRIGGER arm=true fifo=([0-9a-f,;:\-]+) pending=(\d+) queue=(\d+) scheduled=(\d+) prefix4=true scanMustSteal=true ownerPrimary=true storageComplete=true publicationPending=true',log)
        assert len(trig)==1,'native condition absent'
        rows,np,nq,ns=trig[0];pending={}
        for row in rows.split(';'):
            m=re.fullmatch(r'(-?\d+,-?\d+):('+SH+r')',row);assert m and m[1] not in pending;pending[m[1]]=m[2]
        assert len(pending)==int(ns)>=5 and int(np)>=len(pending) and int(nq)>=len(pending)
        q['triggerPending']=pending
        post=log.split('P121_STAGE700 TRIGGER ',1)[1]
        assert post.count('P121_STAGE708 MODE mode='+mode+' closeOwner=true runningBefore=true')==1
        q['nativeCloseResult']=re.findall(r'P121_STAGE700 CLOSE_RESULT unloaded=true closing=true elapsedMs=(\d+)',post)
        q['globalRequestReturn']=re.findall(r'P121_STAGE708 GLOBAL_REQUEST_RETURN serverRunning=(true|false) levelClosing=(true|false)',post)
        assert (mode=='explicit' and not q['globalRequestReturn']) or (mode=='global' and not q['nativeCloseResult'] and len(q['globalRequestReturn'])==1 and q['globalRequestReturn'][0][0]=='false')
        q['acceptedAnchorTimeout']='Timed out waiting for already-accepted PNX anchor requests to leave the generation queue' in post
        q['nativeFailureLines']=[{'line':i+1,'text':s} for i,s in enumerate(lines) if any(t in s for t in ('P121_STAGE700 ERROR','Dependency scheduler did not drain','Timed out waiting for already-accepted','Durable target persistence failed','Missing prepared cross-chunk finalization','Exception while unloading/saving level'))]
        # Independent stopped CRC WAL evidence, preserved even on native close failure.
        replay=q['independentStoppedWalReplay']
        walOK=d['walFrames']>0 and not d['walError'] and not d['rawError'] and not d['stoppedWalArchiveError'] and not replay['error'] and replay['archiveHashPass'] and replay['originalHashPass'] and replay['crcReplayPass'] and replay['ackMapPass'] and set(d['acks'])<=set(d['raw'])
        q.update(walFrames=d['walFrames'],walAckFrames=d['walAckFrames'],stoppedWalBytes=d['stoppedWalBytes'],stoppedWalArchiveError=d['stoppedWalArchiveError'],walError=d['walError'],rawError=d['rawError'],stoppedWalSha256=d.get('stoppedWalSha256'),stoppedWalCrcAndRawPass=walOK)
        rawPost={}
        for x,z,n,digest in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS '+POS+r' cells=(\d+) sha256=('+SH+r')',post):
            k=f'{x},{z}';row=[int(n),digest];assert k not in rawPost or rawPost[k]==row;rawPost[k]=row
        exact={k for k,digest in pending.items() if k in rawPost and rawPost[k]==d['raw'].get(k) and d['acks'].get(k)==digest}
        q['exactTriggerRawAckTargets']=sorted(exact)
        q['callback']=sorted(targets(r'Cross-chunk target persisted chunk=',post));q['fallback']=sorted(targets(r'Prepared target durably persisted during shutdown chunk=',post));q['scheduledOwner']=sorted(targets(r'P121_STAGE696_SCHEDULED_CLOSE_OWNER chunk=',post))
        q['nativeClean']=bool((p/'exit.txt').read_text().strip()=='0' and d['nativeExit'] and d['exit']==0 and not d['error'] and not d['nativeError'] and not q['nativeFailureLines'])
        q['durableWitnessPass']=bool(walOK and exact==set(pending) and any(rawPost[k][0]>0 for k in exact) and set(pending)<=set(q['callback']) and not set(pending)&set(q['fallback']))
        if not q['nativeClean']:issues.append(mode+': native lifecycle failure or incomplete exit')
        if not q['durableWitnessPass']:issues.append(mode+': stopped trigger raw/ACK/callback proof red')
        ss=[];stacks=[];obsErrors=[]
        for i,line in enumerate(lines):
            if 'P121_STAGE708 SNAP ' in line:
                v=snapshot(line.split('P121_STAGE708 SNAP ',1)[1],mode);v['line']=i+1;ss.append(v)
            elif 'P121_STAGE708 WAIT_STACK ' in line:
                m=re.search(r'P121_STAGE708 WAIT_STACK mode=(explicit|global) seq=(\d+) elapsedMs=(\d+) stack=(\S+)$',line);assert m and m[1]==mode
                stacks.append({'line':i+1,'seq':int(m[2]),'elapsedMs':int(m[3]),'stack':m[4]})
            elif 'P121_STAGE708 OBSERVER_ERROR ' in line:obsErrors.append({'line':i+1,'text':line})
        assert [x['seq'] for x in ss]==list(range(1,len(ss)+1))
        assert all(a['elapsedMs']<=b['elapsedMs'] for a,b in zip(ss,ss[1:]))
        q.update(snapshots=ss,observerErrors=obsErrors,waitStacks=stacks)
        bySeq={v['seq']:v for v in ss}
        for st in stacks:
            v=bySeq[st['seq']];assert v['elapsedMs']==st['elapsedMs'] and v['ownerInSchedulerClose'] and v['ownerInRuntimeClose']
            assert 'CrossChunkDependencyScheduler#close:' in st['stack'] and 'PnxGenerationJournalRuntime#close:' in st['stack']
        closeWaits=[v for v in ss if v['ownerInSchedulerClose'] and v['ownerInRuntimeClose'] and v['schedulerClosed'] and v['tickets']==v['requesterCalls']==v['sessions']==0]
        q['closeWaitSamples']=len(closeWaits)
        near=[v for v in closeWaits if v['elapsedMs']>=39000 and v['seq'] in {s['seq'] for s in stacks} and v['queueObserved']]
        # A non-atomic sample of queued/retained inactive candidates, not an actual cancellation predicate.
        inactive=lambda v:{k for k,x in v['rows'].items() if not x['submitting'] and not x['activeState'] and x['physicalState'] not in ('UNKNOWN','UNAVAILABLE') and x['generationTaskRefs']==0 and (x['demandTargetNativeId'] is not None or x['registeredQueue']!='-')}
        q['timeoutObservedCandidates']={str(v['seq']):sorted(inactive(v)) for v in near}
        q['timeoutRepeatedInactiveRetainedIDs']=sorted(set.intersection(*(inactive(v) for v in near[-3:]))) if len(near)>=3 else []
        q['timeoutDiagnosticWitness']=bool(q['acceptedAnchorTimeout'] and len(near)>=3 and q['timeoutRepeatedInactiveRetainedIDs'] and (mode=='global' or all(v['serverRunning'] and v['levelClosing'] for v in near[-3:])))
        q['actualClosePathObserved']=bool(any(v['ownerInRuntimeClose'] and (mode=='explicit' and v['serverRunning'] and v['levelClosing'] or mode=='global' and v['ownerInGlobal'] and not v['serverRunning']) for v in ss))
        if obsErrors or not q['actualClosePathObserved'] or q['acceptedAnchorTimeout'] and not q['timeoutDiagnosticWitness']:diagnosticIssues.append(mode+': observation incomplete; do not infer missing anchors or safe cancellation')
    except Exception as e:
        issues.append(mode+': proof/diagnostic parsing failure '+str(e))
if set(r)=={'explicit','global'}:
    a,b=r['explicit'],r['global']
    for k in ('seed','core','adapter','policyBefore','cpuAffinity','cgroup','closeOwnerFlag'):
        if a.get(k)!=b.get(k):issues.append('paired input mismatch '+k)
    common=set(a.get('acks',{}))&set(b.get('acks',{}))&set(a.get('raw',{}))&set(b.get('raw',{}))
    diffs=[k for k in sorted(common) if a['acks'][k]!=b['acks'][k] or a['raw'][k]!=b['raw'][k]]
    if not common or diffs:issues.append('common raw/ACK absent or different')
else:common=set();diffs=[]
proof={'scope':'native loopback headless read-only non-atomic anchor lifecycle comparison; no behavior patch or acceptance','arms':report,'issues':issues,'diagnosticIssues':diagnosticIssues,'commonNativeRawAck':len(common),'commonDifferences':diffs,'diagnosticObservationComplete':not diagnosticIssues and all(q.get('actualClosePathObserved') for q in report.values()),'nativeLifecycleAndDurableGate':not issues and all(q['nativeClean'] and q['durableWitnessPass'] for q in report.values()),'productionAcceptance':False}
(base/'stage708-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print('P121_STAGE708_PROOF',json.dumps({**proof,'arms':{m:{k:v for k,v in q.items() if k not in ('snapshots','waitStacks','timeoutObservedCandidates')} for m,q in report.items()}},sort_keys=True))
assert proof['nativeLifecycleAndDurableGate'] and proof['diagnosticObservationComplete'],(issues,diagnosticIssues)
