#!/usr/bin/env python3
"""Independent re-read of actual Stage798 stopped authority and native logs."""
import hashlib
import json
import pathlib
import struct
import sys
import authority_target
import target_support as t

def h(b):return hashlib.sha256(b).hexdigest()
def strtag(s):
    b=s.encode('utf-8');return struct.pack('<H',len(b))+b

def contracts():
    old=bytes.fromhex(t.OLD_NBT);oldtag=t.decode_le(old)
    assert oldtag=={'id':'SculkSensor','x':-13,'y':-26,'z':-478,'PNXTerraIntentHash':t.HASHES['old']}
    marker=b'\x08'+strtag('PNXTerraIntentHash')
    assert old.count(marker)==1
    i=old.index(marker)
    # Native createInitialData first tag; expected actual Java25 witness hash is pinned.
    idle=b'\x0a'+strtag('VibrationListener')+b'\x0a'+strtag('selector')+b'\x00\x00'
    no_hash=old[:3]+idle+old[3:i]+b'\x00'
    assert h(no_hash)==t.HASHES['fresh']
    new=no_hash[:-1]+marker+strtag(t.HASHES['fresh'])+b'\x00'
    assert t.decode_le(new)=={**oldtag,'PNXTerraIntentHash':t.HASHES['fresh'],'VibrationListener':{'selector':{}}}
    for neg in (old[:-1],new[:-3]+b'00'+new[-1:],new+b'\x00'):
        try:t.decode_le(neg)
        except (AssertionError,UnicodeDecodeError,struct.error,KeyError):pass
        else:raise AssertionError('malformed witness unexpectedly accepted')
    print('P121_STAGE798_NBT_CONTRACTS_PASS oldBytes='+str(len(old))+' newBytes='+str(len(new))+' exactJava25Hash=true noNative=true')

def verify(root,prior_path,crc):
    result={'scope':'hosted direct exact native SculkSensor target diagnostic, no full-area or gameplay test',
            'targetGate':False,'phases':{},'productionAcceptance':False}
    failure=None
    try:
        prior=json.loads(prior_path.read_text())
        rows={}
        for phase in ('old','fresh','cold'):
            e=root/phase
            rec=json.loads((e/'result.json').read_text())
            assert rec['phase']==phase and rec['pass'] and (e/'driver-exit.txt').read_text().strip()=='0'
            phy=authority_target.replay_archives(e,crc)
            log=(e/'server.log').read_text(errors='replace');rawlog=log+'\n'+t.text(e/'native-root-logs/server.log')
            w,p=t.validate(e,rec,phy,log,rawlog,prior);assert w==rec['witnessProof'] and p==rec['policyProof']
            mem={k:int(v) for k,v in (l.split() for l in (e/'cgroup-memory-events.txt').read_text().splitlines())}
            peak=int((e/'cgroup-memory-peak.txt').read_text().strip())
            assert mem['oom']==mem['oom_kill']==0 and peak<=6442450944
            result['phases'][phase]={'actualResult':rec['state'],'physicalFrames':phy['frames'],'rawTargets':len(rec['raw']),
                 'ackTargets':len(phy['acks']),'targetWitness':w,'targetAck':phy['acks'].get(t.TARGET),'targetRaw':rec['raw'].get(t.TARGET),
                 'policy':p,'wallSeconds':json.loads((e/'target-monitor.json').read_text())['durationSeconds'],'cgroupPeakBytes':peak}
            rows[phase]=rec
        a,b,c=(rows[k] for k in ('old','fresh','cold'))
        # Different fresh engine identity by design; all other source policy fields exact.
        assert a['pins']['powernukkitx.jar']==b['pins']['powernukkitx.jar']
        assert {k:v for k,v in a['pins'].items() if k!='plugins/PNX-Terra-1.0.0.jar'}=={k:v for k,v in b['pins'].items() if k!='plugins/PNX-Terra-1.0.0.jar'}
        assert a['policyProof']['actualCandidateEngineIdentity']!=b['policyProof']['actualCandidateEngineIdentity']==c['policyProof']['actualCandidateEngineIdentity']
        wa,wb=a['witnessProof'],b['witnessProof']
        excluded={'seq','nbtHex','nbtSHA','bytes','decodedExact'}
        assert {k:v for k,v in wa.items() if k not in excluded}=={k:v for k,v in wb.items() if k not in excluded}
        common=set(a['physical']['acks'])&set(b['physical']['acks'])
        assert t.TARGET not in common
        assert all(a['physical']['acks'][k]==b['physical']['acks'][k] and a['raw'][k]==b['raw'][k] for k in common)
        assert b['physical']==c['physical'] and b['witnessProof']==c['witnessProof'] and not c['raw']
        result.update(targetGate=True,oldNegativeExact=True,targetFreshNativeAndColdNative=True,
                      exactCommonOldFreshRawAck=len(common),exactFreshColdWholeAuthority=True,
                      sameWitnessPlacementIdentityExceptSequenceAndDefaultPayload=True)
    except Exception as exc:
        failure=exc;result['error']=type(exc).__name__+': '+str(exc)
    finally:
        (root/'stage798-gate.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
        print('P121_STAGE798_DIRECT_TARGET_GATE '+json.dumps(result,sort_keys=True))
    if failure is not None:raise failure

if __name__=='__main__':
    contracts()
    if sys.argv[1:]!=['--contracts']:
        assert len(sys.argv)==4;verify(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]),sys.argv[3])
