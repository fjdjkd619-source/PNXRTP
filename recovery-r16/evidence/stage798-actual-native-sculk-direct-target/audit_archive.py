#!/usr/bin/env python3
"""Independent Stage798 actual artifact / physical per-record replay. No native run."""
import gzip, hashlib, io, json, pathlib, re, struct, sys, zipfile

ARCHIVE_SHA='2a8e10d0f84fbdee6ef55d8f4cf4a808faafa2c707e29f6a8c5fe64c6a9c7b7c'
ARCHIVE_SIZE=6135921
GATE_SHA='4de550c7a90aa0589eb56ead1423e8ab55874c2914e55e16a0f8650c46b44187'
WORLD='world|999|dimension=0'
TARGET=(-13,-26,-478)
TC='-1,-30'
def h(b):return hashlib.sha256(b).hexdigest()
T=[]
for i in range(256):
    c=i
    for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
    T.append(c)
def crc(b):
    c=0xffffffff
    for x in b:c=T[(c^x)&255]^(c>>8)
    return c^0xffffffff
assert crc(b'123456789')==0xe3069283

class Reader:
    def __init__(self,b,p=0):self.b=b;self.p=p
    def take(self,n):
        assert 0<=n<=len(self.b)-self.p
        b=self.b[self.p:self.p+n];self.p+=n;return b
    def fmt(self,s):return struct.unpack(s,self.take(struct.calcsize(s)))
    def data(self,maxn=1048576,empty=False):
        n,=self.fmt('>i');assert (0 if empty else 1)<=n<=maxn;return self.take(n)
    def string(self):return self.data(empty=True).decode('utf-8','strict')
    def count(self,maxn):
        n,=self.fmt('>i');assert 0<=n<=maxn;return n

def nbt(raw):
    r=Reader(raw);assert r.take(3)==b'\x0a\x00\x00'
    def string():
        n,=r.fmt('<H');return r.take(n).decode('utf-8','strict')
    def comp(depth):
        assert depth<=3;value={};where={}
        while True:
            p=r.p;t=r.take(1)[0]
            if t==0:return value,where
            key=string();assert key not in value
            if t==10:v=comp(depth+1)[0]
            elif t==8:v=string()
            elif t==3:v=r.fmt('<i')[0]
            else:raise AssertionError(t)
            value[key]=v;where[key]=(p,r.p)
    value,spans=comp(0);assert r.p==len(raw)
    k='PNXTerraIntentHash';p,q=spans[k];assert h(raw[:p]+raw[q:])==value[k]
    return value

def scan(raw):
    pos=0;seq=0;records={};acks={};witnesses=[];kinds={};logical=hashlib.sha256()
    while pos<len(raw):
        magic,n=struct.unpack_from('>II',raw,pos);assert magic==0x50584a31 and 14<=n<=64*1024**2
        data=raw[pos+8:pos+8+n];tail=raw[pos+8+n:pos+12+n];assert len(data)==n and len(tail)==4
        assert crc(data)==struct.unpack('>I',tail)[0]
        pos+=n+12;seq+=1
        ver,k,s=struct.unpack_from('>BBq',data);assert ver==4 and s==seq and 1<=k<=4
        logical.update(data[1:]);kinds[str(k)]=kinds.get(str(k),0)+1
        r=Reader(data,10);world=r.string();assert world==WORLD
        if k==1:
            seed,x,z=r.fmt('>qii');assert seed==999
            fe,st=r.string(),r.string()
            origin=r.fmt('>iii');rot,ordinal=r.fmt('>iq')
            key=(k,world,seed,x,z,fe,st,*origin,rot,ordinal)
            for _ in range(r.count(2000000)):
                b=r.take(13);assert b[-1] in (0,1);r.data(65536)
            bes=r.count(65536)
            for _ in range(bes):
                loc=r.fmt('>iii');name=r.string();p=r.p;body=r.data();q=r.p
                if loc==TARGET:
                    witnesses.append({'metadata':{'anchor':[x,z],'feature':fe,'structure':st,'origin':list(origin),'rotation':rot,'ordinal':ordinal,'pos':list(loc),'type':name,'seq':seq},'key':key,'body':body,'otherRecordBytesWithoutSequenceOrNbt':data[10:p]+data[q:]})
            for _ in range(r.count(2000000)):
                b=r.take(13);assert b[-1] in (0,1)
            for _ in range(r.count(65536)):
                r.take(16);r.string();r.take(32);r.data(empty=True)
        else:
            x,z=r.fmt('>ii');key=(k,world,x,z)
            if k==4:
                dig=r.string();assert re.fullmatch('[a-f0-9]{64}',dig);coord=f'{x},{z}';assert coord not in acks;acks[coord]=dig
        assert r.p==len(data) and key not in records
        records[key]=data[10:]  # direct bytes, not hash equivalence
    assert pos==len(raw)
    w,=witnesses
    return {'frames':seq,'kinds':kinds,'rawSHA':h(raw),'logicalSHA':logical.hexdigest(),'acks':acks,'records':records,'witness':w}

def raw_map(text):
    out={}
    for x,z,n,dig in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})',text):
        k=f'{x},{z}';v=[int(n),dig];assert k not in out or out[k]==v;out[k]=v
    return out

def audit(b):
    assert len(b)==ARCHIVE_SIZE and h(b)==ARCHIVE_SHA
    result={'artifactId':18482932840,'artifactBytes':len(b),'artifactSHA':h(b),'nativeRun':53341137171,'productionAcceptance':False}
    phases={}
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        assert len(z.namelist())==len(set(z.namelist()))==169 and z.testzip() is None
        result['zipMembers']=len(z.namelist())
        gateb=z.read('stage798-evidence/stage798-gate.json');assert h(gateb)==GATE_SHA;gate=json.loads(gateb)
        assert all(gate[k] for k in ('targetGate','oldNegativeExact','targetFreshNativeAndColdNative','exactFreshColdWholeAuthority','sameWitnessPlacementIdentityExceptSequenceAndDefaultPayload')) and not gate['productionAcceptance']
        result['gateSHA']=h(gateb)
        for phase in ('old','fresh','cold'):
            p=f'stage798-evidence/{phase}/';read=lambda name:z.read(p+name)
            rec=json.loads(read('result.json'));g=gate['phases'][phase];mo=json.loads(read('target-monitor.json'));meta=json.loads(read('stage796-authority-archives.json'))
            assert rec['phase']==phase and rec['pass'] and rec['serverExit']==0 and not rec['error'] and int(read('driver-exit.txt'))==0
            assert meta['checkpoint'] is None and meta['marker'] is None and not any(p+n in z.namelist() for n in ('stage796-stopped-checkpoint.gz','stage796-stopped-compaction-marker.gz'))
            tail=read('stage743-stopped-wal.gz');assert len(tail)==meta['tail']['gzipSize'] and h(tail)==meta['tail']['gzipSha256']
            raw=gzip.decompress(tail);assert len(raw)==meta['tail']['rawSize'] and h(raw)==meta['tail']['rawSha256']
            d=scan(raw);d['rawBytes']=len(raw)
            phy=rec['physical'];assert d['frames']==g['physicalFrames']==phy['frames'] and d['kinds']==phy['kinds'] and d['logicalSHA']==phy['logicalSHA256'] and d['rawSHA']==phy['tail']['sha256'] and d['acks']==phy['acks']
            assert len(d['records'])==d['frames']
            w=d['witness'];n=nbt(w['body'])
            assert h(w['body'])==g['targetWitness']['nbtSHA'] and w['body'].hex()==g['targetWitness']['nbtHex'] and len(w['body'])==g['targetWitness']['bytes'] and n==g['targetWitness']['decodedExact']
            assert all(g['targetWitness'][k]==v for k,v in w['metadata'].items())
            assert w['metadata']['feature']=='SCULK_FLORA' and w['metadata']['anchor']==[-1,-30] and w['metadata']['origin']==list(TARGET) and w['metadata']['ordinal']==502 and w['metadata']['seq']==604
            pol=read('stopped-native.generation-policy');d['policy']=pol
            assert h(pol)==meta['policySHA256']==phy['policySHA256']==g['policy']['policySHA256']==rec['policyBefore']==rec['policyAfter']
            lines=pol.decode('ascii').splitlines();pin=rec['pins']
            engine=h(('immutable-base-v1\0'+pin['engine/powernukkitx.jar']+'\0'+pin['plugins/PNX-Terra-1.0.0.jar']).encode())
            assert lines[-1]==engine==g['policy']['actualCandidateEngineIdentity']
            snapb=read('stopped-world-inputs.json');snap=json.loads(snapb);assert h(snapb)==rec['checkpointProof']['stoppedStateSha256']
            wal=[v for k,v in snap.items() if k.startswith('plugins/PNX-Terra/journal/') and k.endswith('.wal')]
            assert wal==[{'kind':'file','size':len(raw),'sha256':h(raw)}]
            pp=[v for k,v in snap.items() if k.startswith('plugins/PNX-Terra/journal/') and k.endswith('.wal.generation-policy')]
            assert pp==[{'kind':'file','size':len(pol),'sha256':h(pol)}]
            server=read('server.log').decode(errors='replace');native=read('native-root-logs/server.log').decode(errors='replace')
            both=server+'\n'+native;rm=raw_map(both);d['rawMap']=rm
            assert rm==rec['raw'] and len(rm)==g['rawTargets'] and len(d['acks'])==g['ackTargets']
            assert server.count(f'P121_STAGE797_TARGET_REQUEST phase={phase} chunk=-1,-30 seed=999')==1
            if phase=='old':
                assert all(x in both for x in ('Could not create a block entity of type SculkSensor with 0 args','Missing VibrationListener compound','PNX factory returned null for BlockEntity type SculkSensor',"Chunk generation task 'Initial Lighting' failed for chunk (-1, -30) in level 'world'; rolled back LIGHTING -> NEEDS_LIGHTING"))
                assert TC not in rm and TC not in d['acks'] and 'P121_STAGE797_TARGET_PASS' not in both
            else:
                token=f'P121_STAGE797_TARGET_PASS phase={phase} chunk=-1,-30 pos=-13,-26,-478 hash={n["PNXTerraIntentHash"]} complete=true lighting=true available=true nativeSculkSensor=true idleListener=true'
                assert server.count(token)==1 and not any(x in both for x in ('Could not create a block entity','Missing VibrationListener compound','P121_STAGE797_TARGET_FAIL','Permanent chunk generation failure'))
                if phase=='fresh':assert TC in rm and TC in d['acks']
                else:assert not rm
            mem=dict((k,int(v)) for k,v in (l.split() for l in read('cgroup-memory-events.txt').decode().splitlines()))
            peak=int(read('cgroup-memory-peak.txt'));assert mem['oom']==mem['oom_kill']==0 and peak==g['cgroupPeakBytes']<=6442450944
            d['wholeWAL']=raw;d['restoreProof']=rec['restoreProof']
            d['summary']={'frames':d['frames'],'kinds':d['kinds'],'logicalSHA':d['logicalSHA'],'walSHA':d['rawSHA'],'walBytes':len(raw),
                          'policySHA':h(pol),'targetWitnessSHA':h(w['body']),'targetWitnessBytes':len(w['body']),'witnessMetadata':w['metadata'],
                          'targetWitnessHash':n['PNXTerraIntentHash'],'targetAck':d['acks'].get(TC),'targetRaw':rm.get(TC),
                          'allAckCount':len(d['acks']),'allRawCount':len(rm),'startupSeconds':rec['startupSeconds'],'monitorSeconds':mo['durationSeconds'],
                          'cgroupPeakBytes':peak,'memoryEvents':mem,'stoppedSnapshotSHA':h(snapb)}
            phases[phase]=d
    a,b,c=(phases[k] for k in ('old','fresh','cold'))
    assert b['wholeWAL']==c['wholeWAL'] and b['policy']==c['policy'] and b['records']==c['records'] and b['acks']==c['acks'] and not c['rawMap']
    assert a['policy'].splitlines()[:6]==b['policy'].splitlines()[:6] and a['policy'].splitlines()[-1]!=b['policy'].splitlines()[-1]
    r=c['restoreProof'];assert r['onlyRootPnxRestored'] and r['freshStoppedStateSha256']==r['actualBeforeRestoreSha256']==r['actualAfterRestoreSha256']==b['summary']['stoppedSnapshotSHA']
    aa,bb=a['records'],b['records'];assert aa.keys()<=bb.keys()
    added=bb.keys()-aa.keys();changed={k for k in aa if aa[k]!=bb[k]}
    assert added=={(4,WORLD,-1,-30)} and changed=={a['witness']['key']}=={b['witness']['key']}
    assert a['witness']['otherRecordBytesWithoutSequenceOrNbt']==b['witness']['otherRecordBytesWithoutSequenceOrNbt']
    assert (a['acks'].keys()&b['acks'].keys())==set(a['acks'])
    assert all(a['acks'][k]==b['acks'][k] and a['rawMap'][k]==b['rawMap'][k] for k in a['acks'])
    result.update({'phases':{k:v['summary'] for k,v in phases.items()},'allOldFreshLogicalRecordKeysExactExceptTargetAck':True,
                   'oldFreshChangedLogicalRecordBodies':1,'oldFreshAddedLogicalRecordBodies':1,
                   'changedRecordOtherBytesExactExceptSequenceAndNbt':True,'oldFreshUnchangedLogicalRecordBodies':len(aa)-1,'oldFreshDirectByteComparison':True,
                   'exactCommonOldFreshRawAck':len(a['acks']),'candidateColdFreshSnapshotVerified':True,
                   'freshColdWholePhysicalWALExact':True,'freshColdPolicyExact':True,'knownOldNaturalFailureAndCandidateNativeFreshCold':True})
    return result

if __name__=='__main__':
    source=pathlib.Path(sys.argv[1]);r=audit(source.read_bytes())
    print(json.dumps(r,sort_keys=True,indent=2))
    if len(sys.argv)>2:pathlib.Path(sys.argv[2]).write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
