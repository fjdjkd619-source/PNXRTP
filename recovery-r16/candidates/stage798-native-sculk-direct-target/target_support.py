#!/usr/bin/env python3
"""Stage798 actual direct-demand witness. No synthetic placement, no host."""
import hashlib
import json
import pathlib
import re
import shutil
import struct
import time
import fixture_config
import authority_target
import proof
import saved_area

ADAPTERS={'old':'079b54e6a621eba19896df845ecde2bb245c002d08564990abaf3e6b0f89a6f4',
          'fresh':'ed32a1002503622bc33ae261e8ad918de6a690547df64b6fa1156affbed680ac',
          'cold':'ed32a1002503622bc33ae261e8ad918de6a690547df64b6fa1156affbed680ac'}
HASHES={'old':'ecf4c84513eb49b747f11a5616fd9ce05719a2e8d65a85549795221e763148e0',
        'fresh':'4f10ee06f99cd36d1601f64d71268064b5910e7f9388d04707ed7881e1041620',
        'cold':'4f10ee06f99cd36d1601f64d71268064b5910e7f9388d04707ed7881e1041620'}
PROBE_SHA='7e5fc49fdc5f6d2f4f3eda8c257c2273cdc58d011f1e75169aa803205deeee2a'
OLD_NBT='0a000008020069640b005363756c6b53656e736f7203010078f3ffffff03010079e6ffffff0301007a22feffff081200504e585465727261496e74656e744861736840006563663463383435313365623439623734376631316135363136666439636530353731396132653864363561383535343937393532323165373633313438653000'
TARGET='-1,-30'
REQ=lambda phase:f'P121_STAGE797_TARGET_REQUEST phase={phase} chunk=-1,-30 seed=999'
PASS=lambda phase:f'P121_STAGE797_TARGET_PASS phase={phase} chunk=-1,-30 pos=-13,-26,-478 hash={HASHES[phase]} complete=true lighting=true available=true nativeSculkSensor=true idleListener=true'
OLD_MARKS=('Could not create a block entity of type SculkSensor with 0 args',
           'Missing VibrationListener compound',
           'PNX factory returned null for BlockEntity type SculkSensor',
           "Chunk generation task 'Initial Lighting' failed for chunk (-1, -30) in level 'world'; rolled back LIGHTING -> NEEDS_LIGHTING")
BAD=saved_area.BAD+('Could not create a block entity of type','Missing VibrationListener compound')
def sha(b):return hashlib.sha256(b).hexdigest()
def text(p):return p.read_text(errors='replace') if p.exists() else ''
def combined(root,e):return text(e/'server.log')+'\n'+text(root/'logs/server.log')
def dump(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')

def restore_target(root,e):
    fresh=e.parent/'fresh'
    f=json.loads((fresh/'result.json').read_text())
    assert f['phase']=='fresh' and f['pass'] and f['state']=='TARGET_WITNESS_PASS' and f['serverExit']==0 and not f['error']
    assert f['policyBefore']==f['policyAfter'] and (fresh/'driver-exit.txt').read_text().strip()=='0'
    pins=saved_area.pins(root);pins['plugins/Stage797TargetProbe-TEST-ONLY.jar']=fixture_config.sha(root/'plugins/Stage797TargetProbe-TEST-ONLY.jar')
    assert pins==f['pins']
    q=f['checkpointProof'];p=fresh/'stopped-world-inputs.json';original=fresh/'preboot-pnx.yml'
    assert fixture_config.sha(p)==q['stoppedStateSha256'] and fixture_config.sha(original)==q['prebootPnxSha256']
    before=fixture_config.canonical(fixture_config.snapshot(root));assert before==p.read_bytes()
    target=root/'pnx.yml';assert fixture_config.sha(target)==q['postPnxSha256']
    old=original.read_bytes()
    assert all(x in old for x in (b'  ip: 127.0.0.1\n',b'    signalingMode: builtin\n',b'    stun-servers: []\n',b'    ice-servers: []\n',b'    advertise-addresses: ["127.0.0.1"]\n'))
    (e/'preboot-pnx.yml').write_bytes(old);target.write_bytes(old)
    assert target.read_bytes()==old and fixture_config.canonical(fixture_config.snapshot(root))==before
    assert (root/'logs').is_dir() and not (root/'logs').is_symlink() and not (fresh/'native-root-logs').exists()
    shutil.move(str(root/'logs'),str(fresh/'native-root-logs'))
    assert fixture_config.canonical(fixture_config.snapshot(root))==before
    return {'freshStoppedStateSha256':q['stoppedStateSha256'],'actualBeforeRestoreSha256':sha(before),
            'actualAfterRestoreSha256':sha(before),'beforePnxSha256':q['postPnxSha256'],
            'restoredPnxSha256':fixture_config.sha(target),'freshPrebootPnxSha256':q['prebootPnxSha256'],
            'entries':q['entries'],'onlyRootPnxRestored':True}

def wait_target(server,root,e,phase,expected,sample):
    assert expected==HASHES[phase]
    begin=time.monotonic();limit=180 if phase=='cold' else 900
    while time.monotonic()-begin<limit and server.poll() is None:
        sample();log=text(e/'server.log');raw=combined(root,e)
        if phase=='old' and all(m in raw for m in OLD_MARKS) and REQ(phase) in log:
            assert 'P121_STAGE797_TARGET_PASS' not in log
            dump(e/'target-monitor.json',{'phase':phase,'durationSeconds':round(time.monotonic()-begin,3),'actualMatchingOldError':True})
            return 'OLD_WITNESS_REPRODUCED'
        if phase!='old' and (any(m in raw for m in BAD) or 'P121_STAGE797_TARGET_FAIL' in log):
            raise RuntimeError('candidate native failure before target readiness')
        if phase!='old' and PASS(phase) in log:
            assert log.count(REQ(phase))==1 and log.count(PASS(phase))==1
            dump(e/'target-monitor.json',{'phase':phase,'durationSeconds':round(time.monotonic()-begin,3),'actualMatchingProbePass':True})
            return 'TARGET_WITNESS_PASS'
        if phase=='old' and ('P121_STAGE797_TARGET_FAIL' in log or any(m in raw for m in saved_area.BAD)):
            raise RuntimeError('old direct demand failed without exact original witness stack')
        time.sleep(1)
    raise RuntimeError('direct target demand timeout or native exit; no acceptance')

def decode_le(raw):
    """Narrow independent little-endian decoder for this exact canonical witness (compound/int/string)."""
    i=0
    def take(n):
        nonlocal i
        assert n>=0 and i+n<=len(raw)
        out=raw[i:i+n];i+=n;return out
    def string():return take(struct.unpack('<H',take(2))[0]).decode('utf-8','strict')
    def compound(depth):
        assert depth<=3
        d={};spans={}
        while True:
            start=i;kind=take(1)[0]
            if kind==0:return d,spans
            name=string();assert name not in d
            if kind==8: val=string()
            elif kind==3: val=struct.unpack('<i',take(4))[0]
            elif kind==10: val=compound(depth+1)[0]
            else:raise AssertionError(('unexpected witness tag',kind,name))
            d[name]=val;spans[name]=(start,i)
    assert take(1)==b'\x0a' and string()==''
    value,spans=compound(0);assert i==len(raw)
    k='PNXTerraIntentHash';p,q=spans[k]
    assert sha(raw[:p]+raw[q:])==value[k]
    return value

def witness(physical,phase):
    w,=physical['targetWitnesses']
    assert w['anchor']==[-1,-30] and w['pos']==[-13,-26,-478] and w['type']=='SculkSensor'
    assert w['feature']=='SCULK_FLORA' and w['structure']=='com.dfsek.terra.addons.palette.shortcut.block.SingletonStructure'
    raw=bytes.fromhex(w['nbtHex']);assert len(raw)<=1024 and sha(raw)==w['nbtSHA']
    expected={'id':'SculkSensor','x':-13,'y':-26,'z':-478,'PNXTerraIntentHash':HASHES[phase]}
    if phase=='old':
        assert raw.hex()==OLD_NBT and sha(raw)=='6e62002b87b895ef224c6ce096668bfc79184b4ff4e74428c38ec682a7c17581'
    else:
        expected['VibrationListener']={'selector':{}}
    assert decode_le(raw)==expected
    return {**w,'bytes':len(raw),'decodedExact':expected}

def validate(e,record,physical,log,rawlog,prior):
    phase=record['phase'];assert phase in HASHES and record['probeHash']==HASHES[phase]
    assert record['error'] is None and record['serverExit']==0 and record['startupSeconds'] is not None
    assert record['pins']['plugins/PNX-Terra-1.0.0.jar']==ADAPTERS[phase]
    assert record['pins']['plugins/Stage797TargetProbe-TEST-ONLY.jar']==PROBE_SHA
    assert record['policyBefore']==record['policyAfter']==physical['policySHA256']
    assert log.count(REQ(phase))==1 and 'P121_LOCAL_IDENTITY name=' not in log and 'LOCAL_TERRA_SPAWN_PACKET_PASS' not in log
    assert re.search(r'P121_COMPUTE_BUDGET original=\d+ selected=2 processors=3',log)
    assert any('P121_HARD_TARGET_CGROUP_ATTACHED' in l for l in log.splitlines())
    w=witness(physical,phase)
    assert record['raw']==proof.raw(rawlog) and record['physical']==physical
    authority_target.verify_snapshot(e,physical,record)
    pp=authority_target.verify_policy(e,record,prior)
    ack=physical['acks'];raw=record['raw']
    if phase=='old':
        assert record['state']=='OLD_WITNESS_REPRODUCED' and all(m in rawlog for m in OLD_MARKS)
        assert 'P121_STAGE797_TARGET_PASS' not in log and TARGET not in ack and TARGET not in raw
        assert raw.keys()==ack.keys()
    else:
        assert record['state']=='TARGET_WITNESS_PASS' and log.count(PASS(phase))==1
        assert not any(m in rawlog for m in BAD) and 'P121_STAGE797_TARGET_FAIL' not in log
        assert TARGET in ack
        if phase=='fresh':
            assert TARGET in raw and raw[TARGET][0]>0 and raw.keys()==ack.keys()
            assert 'Cross-chunk target persisted chunk=ChunkPos[x=-1, z=-30]' in rawlog
        else:
            assert not raw and not re.search(r'Cross-chunk target persisted|DURABLE_PREPHYSICS_PROJECTION_PASS|terra_populate',rawlog)
            fresh=e.parent/'fresh';f=json.loads((fresh/'result.json').read_text())
            assert f['pass'] and f['state']=='TARGET_WITNESS_PASS'
            before=f['physical'];assert before==physical
            assert fresh.joinpath(authority_target.POLICY).read_bytes()==e.joinpath(authority_target.POLICY).read_bytes()
            assert w==f['witnessProof']
            q=f['checkpointProof'];r=record['restoreProof']
            assert r['freshStoppedStateSha256']==r['actualBeforeRestoreSha256']==r['actualAfterRestoreSha256']==q['stoppedStateSha256'] and r['onlyRootPnxRestored']
    return w,pp

def finish(root,e,phase,expected,server,startup,state,error,policy,policy_before,pins,restore,cgroup,metrics,fixture):
    import os
    result={'phase':phase,'probeHash':expected,'startupSeconds':startup,'serverExit':None if server is None else server.returncode,
            'state':state,'error':error,'pins':pins,'restoreProof':restore,'policyBefore':policy_before,
            'policyAfter':None,'checkpointProof':None,'physical':None,'raw':None,'pass':False,
            'cgroupSamples':cgroup,'productionAcceptance':False}
    try:
        # Forensic archives before validation even for native error. No live DB reads here.
        assert server is not None and server.poll() is not None
        result['policyAfter']=fixture_config.sha(policy)
        result['physical'],_=authority_target.capture(root,e,phase!='cold','off')
        rawlog=combined(root,e);log=text(e/'server.log')
        result['raw']=proof.raw(rawlog)
        result['checkpointProof']=fixture_config.checkpoint(root,e) if server.returncode==0 and result['policyAfter']==policy_before else None
        current=saved_area.pins(root)
        current['plugins/Stage797TargetProbe-TEST-ONLY.jar']=fixture_config.sha(root/'plugins/Stage797TargetProbe-TEST-ONLY.jar')
        assert current==pins and fixture_config.sha(root/'plugins/NetworkReadinessProbe.jar')==metrics and fixture_config.sha(root/'engine/powernukkitx.jar')==fixture
        prior=json.loads(pathlib.Path(os.environ['PNX_STAGE796_PRIOR']).read_text())
        result['witnessProof'],result['policyProof']=validate(e,result,result['physical'],log,rawlog,prior)
        result['pass']=True
    except Exception as exc:
        import traceback
        result['validationError']=type(exc).__name__+': '+str(exc)
        result['validationTraceback']=traceback.format_exc()
    finally:
        dump(e/'result.json',result)
    assert result['pass'],result.get('validationError',result['error'])
