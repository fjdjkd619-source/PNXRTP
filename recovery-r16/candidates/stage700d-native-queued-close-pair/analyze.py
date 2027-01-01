#!/usr/bin/env python3
"""Stage700 actual trigger-bound ownership proof, never infer persistence from flags."""
import json,re,sys,pathlib
from walproof import read_wal,read_raw,sha
base=pathlib.Path(sys.argv[1]);report={};issues=[];r={};replay={}
POS=r'ChunkPos\[x=(-?\d+), z=(-?\d+)\]'
SH=r'[a-f0-9]{64}'
def targets(shape,log):return {','.join(x) for x in re.findall(shape+POS,log)}
def replay_bytes(p,d,log):
    # Re-read actual retained bytes even if native close aborted. This is
    # evidence, not a bypass of the separate native close/ownership gates.
    try:
        # Re-read the actual retained bytes independently of driver JSON.
        wal=p/'stopped-native.wal';assert sha(wal)==d['stoppedWalSha256'] and wal.stat().st_size==d['stoppedWalBytes']>0
        assert read_wal(wal)=={'acks':d['acks'],'walFrames':d['walFrames']}
        assert sha(p/'server.log')==d['stdoutSha256']
        filelog=p/'native-file-server.log'
        if filelog.exists():
            assert filelog.is_file() and not filelog.is_symlink() and sha(filelog)==d['nativeFileLogSha256']
        else:assert d['nativeFileLogSha256'] is None
        assert read_raw(log+'\n'+(filelog.read_text(errors='replace') if filelog.exists() else ''))==d['raw']
        return {'exactStoppedWalAndRawReplay':True,'walFrames':d['walFrames'],'ackCount':len(d['acks']),'rawCount':len(d['raw']),'nativeError':d['nativeError']}
    except Exception as e:
        return {'exactStoppedWalAndRawReplay':False,'error':type(e).__name__+': '+str(e)}
for arm in ('off','on'):
    p=base/arm
    try:
        d=json.loads((p/'driver.json').read_text());r[arm]=d
        log=(p/'server.log').read_text(errors='replace')
        replay[arm]=replay_bytes(p,d,log)
        assert d['seed']==20261228 and d['arm']==arm and len(d['cpuAffinity'])==3
        assert d['core']==d['coreAfter']=='4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569'
        assert d['adapter']==d['adapterAfter']=='fa301fa91c35c1e61a78d92c7d90ff01eeb44ada091b4786a3279fa308abb2ae'
        assert d['policyBefore']==d['policyAfter'] and re.fullmatch(SH,d['policyBefore'])
        assert d['cgroup']=={'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'300000 100000'}
        cg=dict(x.split() for x in (p/'cgroup-memory-events.txt').read_text().splitlines())
        peak=int((p/'cgroup-memory-peak.txt').read_text())
        assert int(cg['oom'])==int(cg['oom_kill'])==0 and 0<peak<=5905580032
        assert (p/'exit.txt').read_text().strip()=='0' and d['nativeExit'] and d['exit']==0 and not d['error'] and not d['nativeError'] and not d['nativeRleMarkers'],d.get('nativeFailureLines') or d.get('error') or 'native process/foreign marker red'
        assert len(d.get('runtimeOpenRows',[]))==1 and 0<=int(d['runtimeOpenRows'][0])<60000,'no bounded actual native runtime-open witness'
        want='ip=127.0.0.1 mode=builtin stun=0 ice=0 advertise=127.0.0.1 query=false signaling=27052 udp=27052 levelThread=false'
        assert d.get('networkProofRows')==[want] and d.get('externalStunMarkers')==0,'native typed local network proof absent or remote STUN observed'
        assert json.loads((p/'network-preboot.json').read_text())==['  ip: 127.0.0.1','  enableQuery: false','    signalingMode: builtin','    signalingPort: 27052','    udpPort: 27052','    ice-servers: []','    stun-servers: []','    advertise-addresses: ["127.0.0.1"]','  levelThread: false']
        assert d['walFrames']>0 and not d['walError'] and not d['rawError']
        assert replay[arm]['exactStoppedWalAndRawReplay'],replay[arm]
        assert set(d['acks'])<=set(d['raw'])
        trig=re.findall(r'P121_STAGE700 TRIGGER arm=(true|false) fifo=([0-9a-f,;:\-]+) pending=(\d+) queue=(\d+) scheduled=(\d+) prefix4=true scanMustSteal=true ownerPrimary=true storageComplete=true publicationPending=true',log)
        # Be explicit when natural condition did not occur. No positive native result.
        if len(trig)!=1:
            report[arm]={'conditionReached':False,'conditionRows':re.findall(r'P121_STAGE700 NO_CONDITION .+',log),'peakBytes':peak}
            issues.append(arm+': no exact native queue condition reached');continue
        flag,rows,np,nq,ns=trig[0];assert flag==('true' if arm=='on' else 'false')
        ordered=[]
        for row in rows.split(';'):
            m=re.fullmatch(r'(-?\d+,-?\d+):('+SH+r')',row);assert m,row
            ordered.append(m.groups())
        pending=dict(ordered);assert len(pending)==len(ordered)==int(ns)>=5 and int(np)>=len(ordered) and int(nq)>=len(ordered)
        # Actual close trigger has no intervening Level heartbeat; per-target raw and
        # callback/fallback witnesses must occur AFTER this trigger.
        post=log.split('P121_STAGE700 TRIGGER ',1)[1]
        close=re.findall(r'P121_STAGE700 CLOSE_RESULT unloaded=true closing=true elapsedMs=(\d+)',post)
        assert len(close)==1 and 0<=int(close[0])<60000
        rawPost={}
        for x,z,n,digest in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS '+POS+r' cells=(\d+) sha256=('+SH+r')',post):
            k=f'{x},{z}';row=[int(n),digest];assert k not in rawPost or rawPost[k]==row;rawPost[k]=row
        callback=targets(r'Cross-chunk target persisted chunk=',post)
        fallback=targets(r'Prepared target durably persisted during shutdown chunk=',post)
        duplicate=targets(r'Missing prepared cross-chunk finalization for ',post)
        failed=targets(r'Durable target persistence failed chunk=',post)
        skip=targets(r'P121_STAGE696_SCHEDULED_CLOSE_OWNER chunk=',post)
        exact={k for k,digest in pending.items() if k in rawPost and rawPost[k]==d['raw'].get(k) and d['acks'].get(k)==digest}
        assert exact==set(pending) and any(rawPost[k][0]>0 for k in exact)
        assert set(pending)<=callback|fallback and not callback&fallback&set(pending)
        all_duplic=targets(r'Missing prepared cross-chunk finalization for ',log)
        all_failed=targets(r'Durable target persistence failed chunk=',log)
        assert all_duplic==duplicate and all_failed==failed
        # All OFF duplicate errors must be the exact known failure with actual raw+ACK,
        # not treated as a clean durable run. ON must have no durable error anywhere.
        if arm=='off':
            assert not skip and duplicate and duplicate==failed and duplicate<=fallback&set(pending)
            assert all(d['acks'].get(k)==pending[k] and k in rawPost for k in duplicate)
            for k in duplicate:
                x,z=k.split(',');pos=f'ChunkPos[x={x}, z={z}]'
                assert post.index('DURABLE_PREPHYSICS_PROJECTION_PASS '+pos)<post.index('Prepared target durably persisted during shutdown chunk='+pos)<post.index('Missing prepared cross-chunk finalization for '+pos)
        else:
            assert not failed and not duplicate and set(pending)<=callback and not set(pending)&fallback
            assert skip&set(pending) and skip<=callback and not skip&fallback and skip<=set(rawPost) and skip<=set(d['acks'])
        report[arm]={'conditionReached':True,'exactTargets':sorted(exact),'orderedTargets':ordered,'postRaw':{k:rawPost[k] for k in pending},'actualAck':{k:d['acks'][k] for k in pending},
                     'callbacks':sorted(callback),'fallback':sorted(fallback),'duplicates':sorted(duplicate),'skippedScheduled':sorted(skip),'elapsedCloseMs':int(close[0]),'peakBytes':peak,
                     'allNativeDurableClean':not failed,'specificOwnershipPass':True}
    except Exception as e:
        issues.append(arm+': actual native ownership/durability evidence failed '+str(e))
if set(r)=={'off','on'}:
    a,b=r['off'],r['on']
    for k in ('seed','core','adapter','policyBefore','cpuAffinity','cgroup'):
        if a.get(k)!=b.get(k):issues.append('paired input mismatch '+k)
    common=set(a.get('acks',{}))&set(b.get('acks',{}))&set(a.get('raw',{}))&set(b.get('raw',{}))
    diffs=[k for k in common if a['acks'][k]!=b['acks'][k] or a['raw'][k]!=b['raw'][k]]
    if not common or diffs:issues.append('pair common native raw/ACK absent or different')
else:common=set();diffs=[]
proof={'scope':'native loopback headless conditional close, true prephysics raw and stopped CRC WAL ACK; no performance/mobile/Nexuz acceptance',
       'arms':report,'retainedNativeWalReplay':replay,'issues':issues,'commonNativeRawAck':len(common),'commonDifferences':diffs,
       'nativeRaceReproducedAndFixed':not issues and set(report)=={'off','on'} and all(x.get('specificOwnershipPass') for x in report.values()),'productionAcceptance':False}
(base/'stage700d-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print('P121_STAGE700D_PROOF',json.dumps(proof,sort_keys=True))
assert proof['nativeRaceReproducedAndFixed'],issues
