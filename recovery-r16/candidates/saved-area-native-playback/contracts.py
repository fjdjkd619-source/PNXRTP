#!/usr/bin/env python3
"""Synthetic verifier contracts, no native/process launch."""
import tempfile,pathlib,struct,sys
import proof
def crc(data):
    c=0xffffffff
    for b in data:
        c^=b
        for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
    return c^0xffffffff
def frame(world=proof.WORLD,seq=1):
    w=world.encode();d=struct.pack('>BBqi',4,4,seq,len(w))+w+struct.pack('>iii',0,0,64)+b'a'*64
    return struct.pack('>II',0x50584a31,len(d))+d+struct.pack('>I',crc(d))
def rejects(fn):
    try:fn()
    except (AssertionError,ValueError):return
    raise AssertionError('negative unexpectedly accepted')
with tempfile.TemporaryDirectory() as t:
    p=pathlib.Path(t)/'fixture.wal';p.write_bytes(frame())
    a=proof.wal(p);b=proof.wal(p,sys.argv[1]);assert a==b and a['acks']=={'0,0':'a'*64}
    for bad in (frame()[:-1],frame('wrong'),frame(seq=2),frame()[:-1]+bytes([frame()[-1]^1])):
        p.write_bytes(bad);rejects(lambda:proof.wal(p,sys.argv[1]))
a={'acks':{proof.key(*c):'a'*64 for c in proof.DISK},'frames':1,'sha256':'a'*64}
q={'acks':a['acks'],'raw':{k:[1,'b'*64] for k in a['acks']},'walFrames':1}
assert proof.persisted_proof(q,a)['diskTargets']==3209
q['raw'].pop('0,0');rejects(lambda:proof.persisted_proof(q,a))
logs={n:'LOCAL_SERVER_POSITION x=0 y=70 z=0 mode=NORMAL\nLOCAL_RECEIVED_COORD 0 0 bytes=42 atNanos=1\n' for n in proof.NAMES}
s=''.join('P121_SURVIVAL_STATE name='+n+' x=0 y=70 z=0 \n' for n in proof.NAMES)
r=proof.playback_boundary(s,logs,a['acks']);assert r['allObservedCentersInConservativeEnvelope'] and r['allReceivedPreviouslyAcknowledged']
logs[proof.NAMES[0]]+='LOCAL_SERVER_POSITION x=224 y=70 z=0 mode=NORMAL\nLOCAL_RECEIVED_COORD 100 0 bytes=42 atNanos=2\n'
r=proof.playback_boundary(s,logs,a['acks']);assert not r['allObservedCentersInConservativeEnvelope'] and not r['allReceivedPreviouslyAcknowledged']
assert proof.play_persistence(a,a,'',{})['savedOnlyEvidencePass']
assert not proof.play_persistence(a,{**a,'sha256':'b'*64},'',{})['savedOnlyEvidencePass']
assert not proof.play_persistence(a,{**a,'acks':{**a['acks'],'999,999':'a'*64}},'',{})['savedOnlyEvidencePass']
assert not proof.play_persistence(a,a,'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos[x=0, z=0] cells=0 sha256='+'c'*64,{})['savedOnlyEvidencePass']
print('P121_SAVED_AREA_SYNTHETIC_CONTRACTS_PASS noNative=true')
