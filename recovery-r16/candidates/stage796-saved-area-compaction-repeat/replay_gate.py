#!/usr/bin/env python3
"""Separate additive Stage796 authority gate; original native motion gate untouched."""
import json,os,pathlib,sys
import authority,proof
e=pathlib.Path(sys.argv[1]);prior=json.loads(pathlib.Path(sys.argv[2]).read_text())
hardware=sys.argv[3]
report={'scope':'actual native hosted two-phase full r512 pregen and saved-world authority; no Nexuz/mobile/release',
        'authorityGate':False,'productionAcceptance':False,'originalMotionGateSeparate':True}
try:
    a=e/'off';b=e/'off-cold'
    x=json.loads((a/'pregen-result.json').read_text())
    ap=authority.replay_archives(a,hardware)
    # Keep independently replayed partial PhaseA authority evidence even if PhaseB
    # never launched or its output is invalid. No partial acceptance.
    assert ap==x['physical']
    overlap=set(prior['acks'])&set(ap['acks'])&set(x['raw'])
    changed=sorted(k for k in overlap if prior['acks'][k]!=ap['acks'][k] or prior['raw'][k]!=x['raw'][k])
    report['phaseAPhysicalReplay']={'checkpoint':ap['checkpoint'],'tail':ap['tail'],'logicalEvents':ap['frames'],
        'logicalSHA256':ap['logicalSHA256'],'uniqueLogicalIdentities':ap['uniqueLogicalIdentities'],
        'physicalAckTargets':len(ap['acks']),'nativeRawTargets':len(x['raw']),
        'actualDriverState':x['state'],'actualDriverPass':x['pass'],
        'priorOverlap':len(overlap),'changedPriorOverlap':changed,
        'actualFullArea':bool(x['pass'] and len(ap['acks'])>=3209)}
    y=json.loads((b/'result.json').read_text())
    bp=authority.replay_archives(b,hardware)
    # All keys already canonical strings; full dictionary including logical/physical fields.
    assert bp==y['physical']
    assert ap==bp
    assert (a/authority.POLICY).read_bytes()==(b/authority.POLICY).read_bytes()
    assert x['stage796CanonicalHeap'] is True and y['stage796CanonicalHeap'] is True
    assert x['pass'] and x['state']=='OFFLINE_PREGEN_COMPLETE' and not x['error'] and x['serverExit']==0
    assert y['state']=='CLIENT_MOTION_COMPLETE' and y['serverExit']==0 and not y['error']
    assert not x['walError'] and not y['walError'] and not x['rawError'] and not y['rawError']
    assert x['acks']==ap['acks'] and y['acks']==bp['acks']
    assert x['walFrames']==ap['frames'] and y['walFrames']==bp['frames']
    assert x['persistenceProof']==proof.persisted_proof(x,ap)
    al=(a/'server.log').read_text(errors='replace');bl=(b/'server.log').read_text(errors='replace')
    ar=al+'\n'+(a/'native-root-logs'/'server.log').read_text(errors='replace')
    br=bl+'\n'+(b/'native-root-logs'/'server.log').read_text(errors='replace')
    assert proof.raw(ar)==x['raw'] and not proof.raw(br) and not y['raw']
    assert not authority.compactions(bl)
    authority.verify_snapshot(a,ap,x);authority.verify_snapshot(b,bp,y)
    pair=authority.compactions(al)
    assert pair and ap['checkpoint']['watermark']==pair[-1]['watermark']
    assert ap['checkpoint']['maximumLogicalEventBytes']==pair[-1]['maximum']
    assert any(v['reservedBytes']<authority.ORIGINAL for v in pair)
    pr=authority.verify_prior(x,ap,prior)
    policy_a=authority.verify_policy(a,x,prior);policy_b=authority.verify_policy(b,y,prior)
    assert policy_a==policy_b
    assert x['stage796PregenProof']=={'compactions':pair,'prior':pr,'policy':policy_a,'actualCheckpointPlusTail':True,'strictMotionNotYetRun':True}
    persisted=proof.play_persistence(ap,bp,br,x['raw']);assert persisted['savedOnlyEvidencePass']
    report.update(authorityGate=True,checkpoint=ap['checkpoint'],tail=ap['tail'],totalLogicalEvents=ap['frames'],
                  uniqueLogicalIdentities=ap['uniqueLogicalIdentities'],logicalSHA256=ap['logicalSHA256'],
                  persistedRawAckTargets=len(ap['acks']),sameStoppedAuthorityBytes=True,
                  exactCommonPriorRawAck=pr['exactCommonPriorRawAck'],actualCompactions=pair,policy=policy_a,
                  actualNativeHardware=[{'phase':name,'allResources':d['allResources'],
                    'peakCgroupBytes':int((p/'cgroup-memory-peak.txt').read_text()),'oomEvents':dict(l.split() for l in (p/'cgroup-memory-events.txt').read_text().splitlines())}
                    for name,d,p in [('pregen',x,a),('play',y,b)]],
                  observedSavedOnly=bool(persisted['savedOnlyEvidencePass']))
except Exception as exc:
    report['error']=type(exc).__name__+': '+str(exc)
    raise
finally:
    (e/'stage796-authority-gate.json').write_text(json.dumps(report,indent=2))
    print('P121_STAGE796_AUTHORITY_GATE',json.dumps(report),flush=True)
