"""Read-only replay of exact archived Stage700c artifacts. No WAL bytes, no ACK proof."""
import hashlib,json,re,sys
from pathlib import Path
from walproof import read_raw
pins=json.loads(Path(sys.argv[1]).read_text());root=Path(sys.argv[2]);out=Path(sys.argv[3])
assert pins['run']==53198772809
POS=r'ChunkPos\[x=(-?\d+), z=(-?\d+)\]'
SH=r'[a-f0-9]{64}'
def targets(shape,log):return sorted({','.join(x) for x in re.findall(shape+POS,log)})
result={'scope':'artifact-only historical raw/callback/close observations; no preserved stopped WAL bytes; never claim ACK or native race fixed','oldRun':53198772809,'artifacts':{},'nativeRaceReproducedAndFixed':False,'productionAcceptance':False}
for label,artifact in [('a','18425416983'),('b','18424498410')]:
    p=root/label;expected=pins['artifacts'][artifact]
    actual={x.relative_to(p).as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in p.rglob('*') if x.is_file()}
    assert actual==expected['entrySHA256'],(label,'archive entry bytes mismatch')
    assert not any(n.endswith('.wal') for n in actual),'unexpected historical WAL bytes'
    prior=json.loads((p/'stage700-proof.json').read_text());assert not prior['nativeRaceReproducedAndFixed'] and prior['commonNativeRawAck']==0
    pair={'artifact':artifact,'archiveBytes':expected['archiveBytes'],'archiveSHA256':expected['archiveSHA256'],'walArchiveEntries':[],'arms':{}}
    rawByArm={}
    for arm in ('off','on'):
        a=p/arm;d=json.loads((a/'driver.json').read_text());log=(a/'server.log').read_text(errors='replace')
        assert d['walError']=="NameError: name 'struct' is not defined" and d['walFrames']==0 and not d['acks']
        assert d['nativeExit'] and d['exit']==0 and not d['rawError']
        raw=read_raw(log);assert raw==d['raw'];rawByArm[arm]=raw
        triggers=re.findall(r'P121_STAGE700 TRIGGER arm=(true|false) fifo=([0-9a-f,;:\-]+) pending=(\d+) queue=(\d+) scheduled=(\d+) prefix4=true scanMustSteal=true ownerPrimary=true storageComplete=true publicationPending=true',log)
        assert len(triggers)==1
        flag,rows,np,nq,ns=triggers[0];assert flag==('true' if arm=='on' else 'false')
        ordered=[]
        for row in rows.split(';'):
            m=re.fullmatch(r'(-?\d+,-?\d+):('+SH+r')',row);assert m,row;ordered.append(m.groups())
        pending=dict(ordered);assert len(pending)==len(ordered)==int(ns)>=5 and int(np)>=len(ordered) and int(nq)>=len(ordered)
        post=log.split('P121_STAGE700 TRIGGER ',1)[1]
        close=re.findall(r'P121_STAGE700 CLOSE_RESULT unloaded=true closing=true elapsedMs=(\d+)',post)
        postraw=read_raw(post)
        failure='P121_STAGE700 ERROR java.lang.IllegalStateException: Level close aborted because an owned lifecycle resource did not drain' in post
        causes=[line for line in post.splitlines() if line.startswith('Caused by:') and ('Dependency scheduler did not drain' in line or 'already-accepted PNX anchor requests' in line)]
        if failure:
            assert not close and len(causes)==2
            assert 'PnxGenerationJournalRuntime.close(PnxGenerationJournalRuntime.java:963)' in post
            assert 'CrossChunkDependencyScheduler.close(CrossChunkDependencyScheduler.java:867)' in post
        else:assert len(close)==1 and not causes
        callbacks=targets(r'Cross-chunk target persisted chunk=',post)
        fallback=targets(r'Prepared target durably persisted during shutdown chunk=',post)
        duplicates=targets(r'Missing prepared cross-chunk finalization for ',post)
        skip=targets(r'P121_STAGE696_SCHEDULED_CLOSE_OWNER chunk=',post)
        pair['arms'][arm]={'nativeProcessExit':d['exit'],'nativeCloseError':failure,'closeElapsedMs':int(close[0]) if close else None,
            'exactCloseCauseLines':causes,'pending':int(np),'queued':int(nq),'orderedTriggerTargets':ordered,
            'rawLogCount':len(raw),'rawAfterTriggerCount':len(postraw),'triggerTargetsWithObservedRaw':sorted(set(postraw)&set(pending)),
            'callbackTargets':callbacks,'fallbackTargets':fallback,'duplicateTargets':duplicates,'scheduledOwnerMarkers':skip,
            'ackCountFromActualWal':None,'walParserError':d['walError'],'nativeAckProof':False}
    common=set(rawByArm['off'])&set(rawByArm['on'])
    pair['commonRawOnlyCount']=len(common);pair['commonRawOnlyDifferences']=sorted(k for k in common if rawByArm['off'][k]!=rawByArm['on'][k])
    result['artifacts'][label]=pair
assert result['artifacts']['a']['arms']['off']['nativeCloseError'] and result['artifacts']['b']['arms']['on']['nativeCloseError']
out.write_text(json.dumps(result,indent=2)+'\n')
print('P121_STAGE700D_ARTIFACT_ONLY_FORENSIC',json.dumps(result,sort_keys=True))
