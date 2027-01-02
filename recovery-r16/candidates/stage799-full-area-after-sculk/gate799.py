#!/usr/bin/env python3
"""Additional exact Stage799 evidence; original Stage796 and native motion gates remain separate."""
import json,pathlib,sys
import authority_target as a
import proof
import target_support as t
from prior799 import strip_target,RAW,ACK,OUTER
from gate798 import contracts
CANDIDATE='ed32a1002503622bc33ae261e8ad918de6a690547df64b6fa1156affbed680ac'
def verify(e,prior_path,earlier_path,hardware):
    report={'scope':'actual cloud native full r512 candidate correction; no Nexuz, mobile, release',
            'stage799Gate':False,'originalStage796AuthorityGateSeparate':True,'originalMotionGateSeparate':True,
            'productionAcceptance':False}
    failure=None
    try:
        prior=json.loads(prior_path.read_text());early=json.loads(earlier_path.read_text())
        assert prior['priorArchiveSHA256']==OUTER and prior['earlier1405Exact'] and prior['oldTargetAbsent']
        assert len(prior['raw'])==len(prior['acks'])==3143 and a.maphash(prior['raw'])==RAW and a.maphash(prior['acks'])==ACK
        assert len(early['raw'])==len(early['acks'])==1405
        assert all(prior['raw'].get(k)==v for k,v in early['raw'].items()) and all(prior['acks'].get(k)==v for k,v in early['acks'].items())
        assert t.TARGET not in prior['raw'] and t.TARGET not in prior['acks']
        f=e/'off';c=e/'off-cold'
        x=json.loads((f/'pregen-result.json').read_text())
        ap=a.replay_archives(f,hardware);assert strip_target(ap)==x['physical']
        al=(f/'server.log').read_text(errors='replace');ar=al+'\n'+t.text(f/'native-root-logs/server.log')
        assert proof.raw(ar)==x['raw']
        raw=x['raw'];ack=ap['acks']
        overlap=set(prior['raw'])&set(raw)&set(ack)
        changed=sorted(k for k in overlap if prior['raw'][k]!=raw[k] or prior['acks'][k]!=ack[k])
        report['phaseAPhysicalReplay']={'checkpoint':ap['checkpoint'],'tail':ap['tail'],'logicalEvents':ap['frames'],
             'logicalSHA256':ap['logicalSHA256'],'uniqueLogicalIdentities':ap['uniqueLogicalIdentities'],
             'persistedAckTargets':len(ack),'nativeRawTargets':len(raw),'prior3143Overlap':len(overlap),
             'prior3143ChangedKeys':changed,'prior3143MissingKeys':sorted(set(prior['raw'])-overlap),
             'actualDriverState':x['state'],'actualDriverPass':x['pass'],
             'newTargetAck':ack.get(t.TARGET),'newTargetRaw':raw.get(t.TARGET),
             'nativeTargetWitnesses':ap['targetWitnesses']}
        assert x['pins']['plugins/PNX-Terra-1.0.0.jar']==CANDIDATE
        assert x['pass'] and x['state']=='OFFLINE_PREGEN_COMPLETE' and not x['error'] and x['serverExit']==0
        assert x['acks']==ack and raw.keys()==ack.keys()
        disk={proof.key(*p) for p in proof.DISK};assert len(disk)==3209 and disk<=raw.keys()
        assert len(overlap)==3143 and not changed
        assert all(raw.get(k)==v for k,v in early['raw'].items()) and all(ack.get(k)==v for k,v in early['acks'].items())
        assert t.TARGET in raw and t.TARGET in ack and raw[t.TARGET][0]>0
        assert 'Cross-chunk target persisted chunk=ChunkPos[x=-1, z=-30]' in ar
        assert not any(m in ar for m in t.BAD)
        w=t.witness(ap,'fresh')
        ignored={'seq','nbtHex','nbtSHA','bytes','decodedExact'}
        assert {k:v for k,v in w.items() if k not in ignored}=={k:v for k,v in prior['oldWitness'].items() if k not in ignored}
        assert w['bytes']==166
        pair=a.compactions(al)
        assert pair and ap['checkpoint']['watermark']==pair[-1]['watermark']
        assert ap['checkpoint']['maximumLogicalEventBytes']==pair[-1]['maximum']
        assert any(p['reservedBytes']<a.ORIGINAL for p in pair)
        report['phaseAPhysicalReplay']['actualPairedCompactions']=pair
        assert a.verify_policy(f,x,prior)['actualCandidateEngineIdentity']!=prior['policyLines'][-1]
        a.verify_snapshot(f,ap,x)
        y=json.loads((c/'result.json').read_text())
        bp=a.replay_archives(c,hardware);assert strip_target(bp)==y['physical']
        yp=y.get('pins',y.get('savedAreaPins'))
        assert yp['plugins/PNX-Terra-1.0.0.jar']==CANDIDATE
        assert y['state']=='CLIENT_MOTION_COMPLETE' and y['serverExit']==0 and not y['error']
        bl=(c/'server.log').read_text(errors='replace');br=bl+'\n'+t.text(c/'native-root-logs/server.log')
        assert not a.compactions(bl) and not proof.raw(br) and not y['raw']
        assert ap==bp and t.witness(bp,'cold')==w
        assert (f/a.POLICY).read_bytes()==(c/a.POLICY).read_bytes()
        a.verify_snapshot(c,bp,y)
        assert a.verify_policy(f,x,prior)==a.verify_policy(c,y,prior)
        # Original Stage796 and motion gate still run independently and can remain red.
        report.update(stage799Gate=True,exactPrior3143RawAck=True,exactEarlier1405RawAck=True,
                      newNaturalCanonicalSensorWitness=w,newPreviouslyFailedTargetRaw=raw[t.TARGET],
                      newPreviouslyFailedTargetAck=ack[t.TARGET],sameColdFullPhysicalAuthority=True,
                      actualPairedCompactions=pair,verifiedDiskTargets=len(disk),verifiedTotalTargets=len(ack))
    except Exception as exc:
        failure=exc;report['error']=type(exc).__name__+': '+str(exc)
    finally:
        if e.is_dir():
            (e/'stage799-extra-gate.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
        print('P121_STAGE799_EXTRA_GATE '+json.dumps(report,sort_keys=True),flush=True)
    if failure:raise failure
if __name__=='__main__':
    contracts()
    if sys.argv[1:]!=['--contracts']:
        assert len(sys.argv)==5
        verify(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3]),sys.argv[4])
