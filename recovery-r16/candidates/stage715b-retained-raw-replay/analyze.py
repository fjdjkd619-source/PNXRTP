#!/usr/bin/env python3
"""Stage710a recovery-only native cold re-request versus uninterrupted control."""
import gzip,hashlib,json,re,struct,sys,pathlib
import raw_compare
base=pathlib.Path(sys.argv[1]);issues=[];diagnosticIssues=[];report={};r={}
SH=r'[a-f0-9]{64}';POS=r'ChunkPos\[x=(-?\d+), z=(-?\d+)\]'
CORE='4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569'
ADAPTER='fa301fa91c35c1e61a78d92c7d90ff01eeb44ada091b4786a3279fa308abb2ae'
NETWORK='ip=127.0.0.1 mode=builtin stun=0 ice=0 advertise=127.0.0.1 query=false signaling=27052 udp=27052 levelThread=false'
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
def origin_events(path):
    records={};worlds=set();seeds=set()
    with gzip.open(path,'rb') as f:
        while h:=f.read(8):
            assert len(h)==8
            magic,n=struct.unpack('>II',h);assert magic==0x50584a31 and n>=14
            data=f.read(n);tail=f.read(4);assert len(data)==n and len(tail)==4
            ver,kind,seq,wl=struct.unpack_from('>BBqi',data)
            assert ver==4 and kind in (1,2,3,4) and 0<=wl<=len(data)-22
            worlds.add(data[14:14+wl].decode())
            if kind==1:
                seed,x,z=struct.unpack_from('>qii',data,14+wl);seeds.add(seed)
            else:
                x,z=struct.unpack_from('>ii',data,14+wl)
                if kind in (2,3):assert len(data)==22+wl
            key=f'{x},{z}';v=records.setdefault(key,{str(i):0 for i in range(1,5)});v[str(kind)]+=1
    assert worlds=={'world|20261228|dimension=0'} and seeds=={20261228}
    return records
def protected_union(path,watch):
    byTarget={k:set() for k in watch}
    with gzip.open(path,'rb') as wal:
        while True:
            h=wal.read(8)
            if not h:break
            magic,length=struct.unpack('>II',h);assert magic==0x50584a31
            payload=wal.read(length);assert len(payload)==length and len(wal.read(4))==4
            if payload[1]!=1:continue
            worldLen=int.from_bytes(payload[10:14],'big',signed=True)
            assert worldLen>=0
            offset=14+worldLen+8+4+4
            for _ in range(2):
                size=int.from_bytes(payload[offset:offset+4],'big',signed=True);assert size>=0 and offset+4+size<=len(payload)
                offset+=4+size
            offset+=4*4+8
            writes=int.from_bytes(payload[offset:offset+4],'big',signed=True);offset+=4
            assert 0<=writes<=2000000
            for _ in range(writes):
                bx,by,bz=struct.unpack_from('>iii',payload,offset);layer=payload[offset+12];size=struct.unpack_from('>i',payload,offset+13)[0]
                offset+=17;assert 0<size<=65536 and offset+size<=len(payload);offset+=size
                target=f'{bx//16},{bz//16}'
                if target in byTarget:
                    assert -64<=by<=319 and layer<=1
                    byTarget[target].add(((by+64)*256+(bx%16)*16+(bz%16))*2+layer)
    assert 0<sum(map(len,byTarget.values()))<=200000
    return {k:sorted(v) for k,v in sorted(byTarget.items())}
def protected_rows(log,phase,when):
    out={}
    for id,n,h in re.findall(r'P121_STAGE710 PROTECTED phase='+phase+r' when='+when+r' id=(-?\d+,-?\d+) cells=(\d+) hash=('+SH+r')',log):
        assert id not in out
        out[id]=[int(n),h]
    return out
def counts(orig,key):return orig.get(key,{str(i):0 for i in range(1,5)})
def digestMap(vals):return {k:tuple(v) for k,v in vals.items()}
def nativeTargets(shape,log):return {','.join(x) for x in re.findall(shape+POS,log)}
def ids(text):
    v=text.split(';');assert all(re.fullmatch(r'-?\d+,-?\d+',x) for x in v) and len(v)==len(set(v));return set(v)
def parse_plan(log,orig):
    p=re.findall(r'P121_STAGE710 CAPTURE_PLAN original=([\d,;\-]+) targets=([\d,;\-]+) watch=([\d,;\-]+) accepted=([\d,;\-]+) indirect=([\d,;\-]+)',log);assert len(p)==1
    original,target,watch,accepted,indirect=map(ids,p[0])
    edges={}
    for t,aa in re.findall(r'P121_STAGE710 CAPTURE_EDGE target=(-?\d+,-?\d+) missing=([\d,;\-]+)',log):
        assert t not in edges;edges[t]=ids(aa)
    assert edges and original|watch|set(edges)==target and len(target)<=256 and indirect==set().union(*edges.values())-target and indirect<=accepted
    assert all(v<=accepted for v in edges.values())
    witness={a for a in indirect if not any(counts(orig,a).values())}
    assert witness and not target&witness
    return (original,target,watch,accepted,indirect,edges,witness)
def rawRows(log,mode,kind):
    if kind=='PROOF':pat=r'P121_STAGE710 PROOF phase='+mode+r' id=(-?\d+,-?\d+) digest=('+SH+r') ack=('+SH+r') sections=(\d+) raw=('+SH+r') biome=('+SH+r') blockEntities=('+SH+r') extra=('+SH+r')'
    else:pat=r'P121_STAGE710 PRESAVED phase=cold id=(-?\d+,-?\d+) sections=(\d+) raw=('+SH+r') biome=('+SH+r') blockEntities=('+SH+r') extra=('+SH+r')'
    out={}
    for row in re.findall(pat,log):
        key=row[0];assert key not in out
        if kind=='PROOF':
            digest,ack=row[1:3];assert digest==ack;values=row[3:]
            out[key]={'digest':digest,'ack':ack,'raw':list(values)}
        else:out[key]={'raw':list(row[1:])}
        assert int(out[key]['raw'][0])>0
    return out
report={};r={};origins={};logs={}
for phase in ('capture','cold','control'):
    q={'phase':phase,'nativeClean':False};report[phase]=q
    try:
        p=base/phase;d=json.loads((p/'driver.json').read_text());r[phase]=d
        q['independentStoppedWalReplay']=replay_preserved_wal(p/'stopped-native.wal.gz',d)
        log=(p/'server.log').read_text(errors='replace');logs[phase]=log
        assert d['seed']==20261228 and d['arm']==phase and d['phase']==phase and d['closeOwnerFlag']=='true' and d['closeMode']=='global'
        assert d['core']==d['coreAfter']==CORE and d['adapter']==d['adapterAfter']==ADAPTER and d['policyBefore']==d['policyAfter'] and re.fullmatch(SH,d['policyBefore'])
        assert len(d['cpuAffinity'])==3 and d['cgroup']=={'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'300000 100000'}
        assert d['networkProofRows']==[NETWORK] and d['externalStunMarkers']==0 and not d['nativeRleMarkers']
        assert log.count('P121_STAGE710 PHASE '+phase)==1
        q['nativeClean']=bool(d['nativeExit'] and d['exit']==0 and not d['error'] and not d['nativeError'] and not d['nativeDurableError'])
        if not q['nativeClean']:issues.append(phase+': native close or generation failure')
        replay=q['independentStoppedWalReplay']
        assert not d['walError'] and not d['rawError'] and not d['stoppedWalArchiveError'] and not replay['error'] and replay['crcReplayPass'] and replay['ackMapPass'] and replay['archiveHashPass'] and replay['originalHashPass']
        # Existing ACK rows may not produce a new prephysics log on cold restart.
        # The cold stage must nevertheless preserve them exactly in the WAL.
        q['rawCount']=len(d['raw']);q['ackCount']=len(d['acks']);origins[phase]=origin_events(p/'stopped-native.wal.gz')
        if phase=='capture':
            assert len(d['runtimeOpenRows'])==1 and 0<=int(d['runtimeOpenRows'][0])<60000
            assert set(d['acks'])<=set(d['raw'])
        else:
            q['proof']=rawRows(log,phase,'PROOF');q['presaved']=rawRows(log,phase,'PRESAVED')
            q['protectedBefore']=protected_rows(log,phase,'before');q['protectedAfter']=protected_rows(log,phase,'after')
            q['requests']=re.findall(r'P121_STAGE710 REISSUE phase='+phase+r' id=(-?\d+,-?\d+) nativeComplete=true',log)
            q['ready']=re.findall(r'P121_STAGE710 READY phase='+phase+r' id=(-?\d+,-?\d+) exact=true lighting=true available=true pending=false',log)
            q['done']=re.findall(r'P121_STAGE710 DONE phase='+phase+r' targets=(\d+) observedEdges=(\d+)',log)
            q['rederivedEdges']=re.findall(r'P121_STAGE710 REDERIVED phase='+phase+r' target=(-?\d+,-?\d+) anchor=(-?\d+,-?\d+)',log)
            q['nativeRequestedAnchors']=sorted({','.join(x) for x in re.findall(r'Anchor request trace #\d+ anchor='+POS+r' outcome=submitted-to-needs-population',log)})
    except Exception as exc:issues.append(phase+': evidence failure '+str(exc))
witnessReport={};pair={}
try:
    assert set(r)==set(origins)==set(logs)=={'capture','cold','control'},'natural cold/control pair missing'
    c,a,b=map(r.get,('capture','cold','control'));q,cold,ctrl=map(report.get,('capture','cold','control'))
    original,target,watch,accepted,indirect,edges,witness=parse_plan(logs['capture'],origins['capture'])
    plan=json.loads((base/'plan.json').read_text())
    for k,v in (('original',original),('targets',target),('watch',watch),('accepted',accepted),('indirect',indirect),('witness',witness)):
        assert set(plan[k])==v and len(plan[k])==len(v),k
    assert {k:set(v) for k,v in plan['edges'].items()}==edges
    assert plan['freshOriginCountsForIndirect']=={k:counts(origins['capture'],k) for k in sorted(indirect)}
    assert logs['capture'].count('P121_STAGE710 CAPTURE_SHUTDOWN_RETURN serverRunning=false')==1
    tr=re.findall(r'P121_STAGE700 TRIGGER arm=true fifo=([0-9a-f,;:\-]+) pending=(\d+) queue=(\d+) scheduled=(\d+) prefix4=true scanMustSteal=true ownerPrimary=true storageComplete=true publicationPending=true',logs['capture']);assert len(tr)==1
    watchDigest=dict(x.split(':') for x in tr[0][0].split(';'))
    assert set(watchDigest)==watch and len(watch)==int(tr[0][3])>=5 and watchDigest==plan['watchedFreshAck']
    post=logs['capture'].split('P121_STAGE700 TRIGGER ',1)[1]
    callback=nativeTargets(r'Cross-chunk target persisted chunk=',post);fallback=nativeTargets(r'Prepared target durably persisted during shutdown chunk=',post)
    assert watch<=callback and not watch&fallback and all(c['acks'].get(k)==watchDigest[k] and k in c['raw'] for k in watch)
    assert c['worldSamePath']==a['worldSamePath']!=b['worldSamePath']
    assert json.loads((base/'capture'/'world-stopped.json').read_text())==a['worldBefore']
    assert c['policyAfter']==a['policyBefore']==a['policyAfter']
    for k in ('core','adapter','seed','cpuAffinity','cgroup','closeOwnerFlag'):
        assert c[k]==a[k]==b[k],k
    for phase,d,z in (('cold',a,cold),('control',b,ctrl)):
        assert len(z['done'])==1 and int(z['done'][0][0])==len(target)
        assert len(z['requests'])==len(z['ready'])==len(target) and set(z['requests'])==set(z['ready'])==target
        assert set(z['proof'])==target and all(d['acks'].get(k)==v['ack'] for k,v in z['proof'].items())
        observed={anchor for t,anchor in z['rederivedEdges'] if t in target and anchor in witness}
        trace=set(z['nativeRequestedAnchors'])&witness
        assert observed or trace,'no actual native re-derived edge/request witness '+phase
        assert set(x for t,x in z['rederivedEdges'])<=witness
        witnessReport[phase]={'observedEdges':sorted(observed),'nativeRequestTrace':sorted(trace),'originOnce':sorted(k for k in witness if counts(origins[phase],k)['2']==counts(origins[phase],k)['3']==1),'originCounts':{k:counts(origins[phase],k) for k in sorted(witness)}}
        if witnessReport[phase]['originOnce']!=sorted(witness):issues.append(phase+': formerly unstarted witness not exactly once STARTED/COMPLETE')
        # Trace is bounded and polling non-atomic: missing observation is inconclusive, never silently replaced.
        if observed|trace!=witness:issues.append(phase+': not every formerly unstarted witness re-derived in native trace/snapshot')
    assert set(cold['presaved'])==watch and not ctrl['presaved']
    union=protected_union(base/'capture'/'stopped-native.wal.gz',watch)
    assert union==plan['protectedCellUnion'],'independent committed cell coordinate union mismatch'
    assert set(cold['protectedBefore'])==set(cold['protectedAfter'])==set(ctrl['protectedAfter'])==watch and not ctrl['protectedBefore']
    assert all(cold['protectedBefore'][k][0]==cold['protectedAfter'][k][0]==ctrl['protectedAfter'][k][0]==len(union[k]) for k in watch)
    pair['previousCommittedCellUnionCount']=sum(map(len,union.values()))
    pair['previousCommittedCellDigestChanges']=sorted(k for k in watch if cold['protectedBefore'][k]!=cold['protectedAfter'][k])
    pair['previousCommittedCellFinalControlDifferences']=sorted(k for k in watch if cold['protectedAfter'][k]!=ctrl['protectedAfter'][k])
    if pair['previousCommittedCellDigestChanges']:issues.append('prior committed cell union changed; may be legitimate overlapping/physics change but preservation unproved')
    if pair['previousCommittedCellFinalControlDifferences']:issues.append('prior committed cell union differs from uninterrupted final control')
    previousRetained={k for k in c['acks'] if a['acks'].get(k)==c['acks'][k] and counts(origins['capture'],k)['4']==counts(origins['cold'],k)['4']==1}
    pair['allCaptureAckRetainedOnce']=sorted(previousRetained)
    pair['captureAckMissingOrChanged']=sorted(set(c['acks'])-previousRetained)
    if pair['captureAckMissingOrChanged']:issues.append('prior durable ACK missing/changed/duplicate after cold')
    pair['watchedPreToFinalRawChanges']=sorted(k for k in watch if cold['presaved'][k]['raw']!=cold['proof'][k]['raw'])
    pair['watchedFreshAckExact']=all(cold['proof'][k]['ack']==watchDigest[k] for k in watch)
    if not pair['watchedFreshAckExact']:issues.append('previous watched durable projection ACK differs on cold')
    # New legitimate writes can change pre-read raw; only compare final independent native raw/biome/ACK to uninterrupted control.
    pair['fixedFinalRawBiomeEntityAndAckDifferences']=sorted(k for k in target if cold['proof'][k]!=ctrl['proof'][k])
    if pair['fixedFinalRawBiomeEntityAndAckDifferences']:issues.append('final target raw/biome/entity/ACK differs from uninterrupted control')
    pair['commonNewRawAndAckDiffs']=[k for k in sorted(set(a['raw'])&set(b['raw'])&set(a['acks'])&set(b['acks'])) if a['raw'][k]!=b['raw'][k] or a['acks'][k]!=b['acks'][k]]
    if pair['commonNewRawAndAckDiffs']:issues.append('common new prephysics projection/ACK differs from control')
    pair['witness']=sorted(witness);pair['samePlanTargetCount']=len(target);pair['watchCount']=len(watch)
except Exception as exc:issues.append('capture/cold/control contract: '+str(exc))
rawDiagnostic={'scope':'native raw v9 retained bytes and independent canonical all cells; separate native live biome/light arrays','independentDecodeAllTargetsPass':False,'rawByteParityPass':False,'issues':['capture/cold/control plan not available']}
try:
    if 'samePlanTargetCount' in pair and set(report.get('cold',{}).get('proof',{}))==set(report.get('control',{}).get('proof',{})):
        target=set(report['cold']['proof'])
        rawDiagnostic=raw_compare.compare(base,r,report,target)
        expectedRawDiff={k for k in target if report['cold']['proof'][k]['raw'][:2]!=report['control']['proof'][k]['raw'][:2]}
        if rawDiagnostic['independentDecodeAllTargetsPass']:
            assert set(rawDiagnostic['rawSectionByteDifferenceTargets'])==expectedRawDiff,'retained raw section difference target set disagrees with original gate'
        if not rawDiagnostic['independentDecodeAllTargetsPass']:issues.append('independent all-cell persisted raw decode incomplete/red')
        if not rawDiagnostic['independentPersistedCellParityPass']:issues.append('independent cold/control persisted cell parity red')
        if rawDiagnostic['canonicalAllCellDifferenceTargets']:issues.append('native canonical cold/control cell parity red')
        if rawDiagnostic['blockEntityEntryDifferenceTargets']:issues.append('block entity exact per-coordinate compound parity red')
        if not rawDiagnostic['rawByteParityPass']:issues.append('retained raw section/metadata byte parity red')
except Exception as exc:
    rawDiagnostic['issues'].append(type(exc).__name__+': '+str(exc));issues.append('raw section attribution failed '+str(exc))
try:
    events=dict(x.split() for x in (base/'cgroup-memory-events.txt').read_text().splitlines());peak=int((base/'cgroup-memory-peak.txt').read_text())
    assert int(events['oom'])==int(events['oom_kill'])==0 and 0<peak<=5905580032
except Exception as exc:issues.append('cgroup evidence: '+str(exc))
proof={'scope':'native recovery-only; exact cold re-request of formerly unstarted pre-WAL indirect obligations; explicit unload remains red, no Nexuz or release','arms':report,'pair':pair,'witnessReport':witnessReport,'rawDiagnostic':rawDiagnostic,'issues':issues,'controlledNativeRecoveryPass':not issues and all(q['nativeClean'] for q in report.values()),'nativeExplicitUnloadFixed':False,'productionAcceptance':False}
(base/'stage715-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print('P121_STAGE715_PROOF',json.dumps({**{k:v for k,v in proof.items() if k not in ('arms','rawDiagnostic')},'rawDiagnosticSummary':{k:v for k,v in rawDiagnostic.items() if k!='targets'}},sort_keys=True))
assert proof['controlledNativeRecoveryPass'],issues
