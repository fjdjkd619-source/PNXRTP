#!/usr/bin/env python3
"""Read-only Stage793 actual archive replay; original red CI retained, no native rerun."""
import collections,ctypes,gzip,hashlib,io,json,pathlib,re,struct,sys,types,zipfile
C=ctypes.CDLL('libabsl_crc32c.so.20240722')._ZN4absl7debian713ComputeCrc32cENS0_11string_viewE
C.argtypes=[ctypes.c_char_p,ctypes.c_size_t];C.restype=ctypes.c_uint32
assert C(b'123456789',9)==0xe3069283 and C(b'',0)==0
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(("blob %d\0"%len(b)).encode()+b).hexdigest()
maphash=lambda m:sha(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
WORLD='world|999|dimension=0'

def open_exact(path,n,digest,members=None):
    data=pathlib.Path(path).read_bytes()
    assert len(data)==n and sha(data)==digest
    archive=zipfile.ZipFile(io.BytesIO(data))
    names=archive.namelist()
    assert archive.testzip() is None and len(names)==len(set(names))
    assert members is None or len(names)==members
    for name in names:
        p=pathlib.PurePosixPath(name)
        assert not p.is_absolute() and '..' not in p.parts and '\\' not in name
    return archive

def replay_wire(reader):
    """Independent byte framing and actual Abseil CRC32C over every record."""
    h=hashlib.sha256();size=0;seq=0;types=collections.Counter();ack={}
    while header:=reader.read(8):
        assert len(header)==8
        magic,n=struct.unpack('>II',header)
        assert magic==0x50584a31 and 14<=n<=256*1024*1024
        data=reader.read(n);tail=reader.read(4)
        assert len(data)==n and len(tail)==4
        assert C(data,n)==struct.unpack('>I',tail)[0],(seq,size)
        version,kind,actual=struct.unpack_from('>BBq',data);seq+=1
        assert version==4 and actual==seq and kind in (1,2,3,4)
        types[kind]+=1
        if kind==4:
            f=io.BytesIO(data[10:])
            def string():
                length=struct.unpack('>i',f.read(4))[0];assert length>0
                value=f.read(length);assert len(value)==length
                return value.decode('utf-8')
            world=string();assert world==WORLD
            x,z=struct.unpack('>ii',f.read(8));digest=string()
            assert re.fullmatch('[a-f0-9]{64}',digest) and not f.read(1)
            key=f'{x},{z}';assert key not in ack or ack[key]==digest
            ack[key]=digest
        for b in (header,data,tail):h.update(b)
        size+=8+n+4
    assert seq==sum(types.values()) and types[4]==len(ack)>0
    return {'sha256':h.hexdigest(),'bytes':size,'frames':seq,'kinds':dict(types),'acks':ack}

def replay_archive_wal(data):
    with gzip.GzipFile(fileobj=io.BytesIO(data),mode='rb') as f:
        return replay_wire(f)

def raw(log):
    out={}
    for line in log.splitlines():
        if 'DURABLE_PREPHYSICS_PROJECTION_PASS' not in line:continue
        row=line.split('DURABLE_PREPHYSICS_PROJECTION_PASS ',1)[1]
        m=re.fullmatch(r'ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})',row.strip())
        assert m,row
        x,z,n,digest=m.groups();k=f'{x},{z}';value=[int(n),digest]
        assert k not in out or out[k]==value
        out[k]=value
    return out

def verify_prior(path):
    with open_exact(path,11755034,'9794d5354ed86f6800ea7f73b09fbd560586d39069b9cd3b8df51ac85fe25df5',19) as z:
        jbytes=z.read('paired-stage747.json')
        assert sha(jbytes)=='228377b40e8d042ba70a88c5bc180500e47cf3818332bd4902bd6e5d0d0cea1d'
        j=json.loads(jbytes);assert j['seed']==999 and j['exactFreshRawAckCommon']==113 and not j['productionAcceptance']
        ret=[]
        for arm in ('off','on'):
            w=replay_wire(io.BytesIO(z.read(f'{arm}/fresh-stopped-native.wal')))
            m=raw(z.read(f'{arm}/offline-fresh.log').decode())
            report=j['arms'][arm]['fresh']['nativeDurability']
            assert w['frames']==report['walFrames']==75668 and w['kinds'][4]==113
            assert set(w['acks'])==set(m)=={f'{x},{z}' for x in range(-6,7) for z in range(-6,7) if x*x+z*z<=36}
            assert w['sha256']==report['walSha256'] and sha(z.read(f'{arm}/fresh-stopped-native.generation-policy'))==report['receiptSha256']
            assert w['acks']==report['acks'] and m==report['raw']
            ret.append({'raw':m,'ack':w['acks'],'policySha256':report['receiptSha256'],'walFrames':w['frames']})
        assert ret[0]==ret[1]
    return ret[0]

class ArchivePath:
    def __init__(self,z,p):self.z=z;self.p=p
    def __truediv__(self,n):return ArchivePath(self.z,self.p+'/'+str(n))
    def read_bytes(self):return self.z.read(self.p)
    def read_text(self):return self.read_bytes().decode('utf-8')
    def open(self,mode):
        assert mode=='rb';return io.BytesIO(self.read_bytes())
    def stat(self):return types.SimpleNamespace(st_size=self.z.getinfo(self.p).file_size)

def original_replay(z,priorreport,source_root):
    root=pathlib.Path(source_root)
    auditpath=root/'recovery-r16/candidates/stage793-nightly-join-native/audit.py'
    proofpath=root/'recovery-r16/candidates/saved-area-native-playback/proof.py'
    return original_replay_sources(z,priorreport,auditpath.read_bytes(),proofpath.read_bytes())

def original_replay_sources(z,priorreport,source,physical_source):
    assert blob(source)=='f4ee0582ccae9dcfc5599484d805160752c905e6'
    assert blob(physical_source)=='e84ff956112d53220b662a3d51ae7d931c1093e1'
    pmod=types.ModuleType('physical_proof')
    exec(compile(physical_source,'exact-original-physical-proof','exec'),pmod.__dict__)
    sys.modules['physical_proof']=pmod
    original=source.decode()
    old='''    with tempfile.TemporaryDirectory(prefix='stage793-replay-') as tmp:
        wal=pathlib.Path(tmp)/'proof.wal'
        with gzip.open(archive,'rb') as f,wal.open('xb') as z:shutil.copyfileobj(f,z,1024*1024)
        independently=physical.wal(wal,crc)
    assert independently=={k:v for k,v in w.items() if k!='archive'}
'''
    new='''    independently=replay_archive_wal(archive.read_bytes())
    recorded={k:v for k,v in w.items() if k!='archive'}
    assert set(independently)==set(recorded)
    different={k for k in independently if independently[k]!=recorded[k]}
    assert different=={'kinds'},different
    assert all(type(k) is int and type(v) is int for k,v in independently['kinds'].items())
    assert all(type(k) is str and k==str(int(k)) and type(v) is int for k,v in recorded['kinds'].items())
    normalized={str(k):v for k,v in independently['kinds'].items()}
    assert normalized==recorded['kinds']
    assert all(independently[k]==recorded[k] for k in independently if k!='kinds')
    NORMALIZATION.append({'cold':cold,'onlyDifferentField':sorted(different),'wireKindKeys':sorted(independently['kinds']),'jsonKindKeys':sorted(recorded['kinds']),'exactCounts':normalized,'verifiedOtherFields':sorted(set(recorded)-different)})
    independently=dict(independently,kinds=normalized)
    assert independently==recorded
'''
    changes=[(old,new),
      ("out=pathlib.Path(sys.argv[1]);crc=sys.argv[2];priorpath=pathlib.Path(sys.argv[3])",
       "out=ARCHIVE_ROOT;crc=None;priorpath=PRIOR_REPORT"),
      ("(out/'stage793-independent-proof.json').write_text(json.dumps(proof,indent=2)+'\\n')",
       "ARCHIVE_REPLAY_PROOF.update(proof)")]
    src=original
    for a,b in changes:
        assert src.count(a)==1,a;src=src.replace(a,b,1)
    inverse=src
    for a,b in reversed(changes):
        assert inverse.count(b)==1;inverse=inverse.replace(b,a,1)
    assert inverse==original
    norm=[];proof={}
    env={'__name__':'stage793_exact_read_only_replay','replay_archive_wal':replay_archive_wal,
         'ARCHIVE_ROOT':ArchivePath(z,'join-evidence'),'PRIOR_REPORT':priorreport,'NORMALIZATION':norm,'ARCHIVE_REPLAY_PROOF':proof}
    exec(compile(src,'exact-audit-with-read-only-archive-input-and-specific-kind-key-normalization','exec'),env)
    env['main']()
    assert proof['nativeJoinGuardGate'] and len(norm)==2 and [x['cold'] for x in norm]==[False,True]
    return proof,norm,sha(src.encode())

def audit(archive_path,prior_path,original_audit_source,physical_source):
    prior=verify_prior(prior_path)
    with open_exact(archive_path,32003493,'4c4e145a62781de627ef13bc20473b1f1098ad8d3afbef4b8eea0a83ff6f3f8d',148) as z,open_exact(prior_path,11755034,'9794d5354ed86f6800ea7f73b09fbd560586d39069b9cd3b8df51ac85fe25df5',19) as priorzip:
        priorreport=ArchivePath(priorzip,'paired-stage747.json')
        # Original audit uses prior path .read_text and exact prior file SHA; ArchivePath
        # is deliberately read-only and implements only those operations.
        p,norm,derived=original_replay_sources(z,priorreport,original_audit_source,physical_source)
        red=json.loads(z.read('join-evidence/stage793-independent-proof.json'))
        assert red['nativeJoinGuardGate'] is False and red['error']=='AssertionError: ' and not red['productionAcceptance']
        details={}
        stored={}
        for label in ('off','off-cold'):
            base='join-evidence/'+label+'/'
            result=json.loads(z.read(base+'result.json'));j=result['join']
            assert j==json.loads(z.read(base+'join-partial.json'))
            direct=raw(z.read(base+'server.log').decode())
            assert direct==result['raw']
            if label=='off':
                assert {k:direct[k] for k in prior['raw']}==prior['raw'] and {k:result['physical']['acks'][k] for k in prior['ack']}==prior['ack']
            record={'startupSeconds':result['startupSeconds'],'verifiedCursorSeconds':j['verifiedCursorSeconds'],'physicalFrames':result['physical']['frames'],'physicalBytes':result['physical']['bytes'],'physicalSHA':result['physical']['sha256'],
              'rawCells':sum(v[0] for v in direct.values()),'rawCount':len(direct),'rawMapSHA':maphash(direct),'ackCount':len(result['physical']['acks']),'ackMapSHA':maphash(result['physical']['acks']),
              'policySHA':result['policyAfter'],'memoryPeakBytes':int(z.read(base+'cgroup-memory-peak.txt')),'final':j['final'],'seed':result['seed'],'checkpointProof':result['checkpointProof'],
              'pluginStoppedState':result['pluginStoppedState'],'restoreProof':result['restoreProof']}
            if label=='off':
                transcript=[json.loads(line) for line in z.read(base+'command-transcript.jsonl').decode().splitlines()]
                first,last=j['firstHold'],j['lastHold'];held=[v for v in transcript if v['event']=='response' and v['cmd']=='rtpgen status' and first['monotonic']<=v['monotonic']<=last['monotonic']]
                data=z.read(base+'server.log')
                maprows=re.findall(r'P121_LOCAL_DUAL connected=1 distinct=1 online=1',data[first['startByte']:j['onlineList']['endByte']].decode())
                assert len(held)==p['join']['statusSamples']==116 and len(maprows)==117
                after=[v for v in transcript if v['event']=='response' and v['cmd']=='rtpgen status' and j['logoutList']['monotonic']<=v['monotonic']<=j['resumedEntry']['monotonic']]
                assert after[-1]==j['resumedEntry']
                healthy=next(v for v in after if v['disk'].endswith('; null'))
                pressure=[v for v in after if 'native-pressure' in v['detail']]
                assert pressure and healthy==pressure[0]
                record.update(clientSpawned=j['clientSpawned'],firstHold=first,lastHold=last,onlineList=j['onlineList'],logoutList=j['logoutList'],clientExit=j['clientExit'],
                  firstObservedResumeSeconds=j['resumedEntry']['monotonic']-j['logoutList']['monotonic'],firstHealthyDiskSampleSeconds=healthy['monotonic']-j['logoutList']['monotonic'],
                  lastNativePressureSampleSeconds=pressure[-1]['monotonic']-j['logoutList']['monotonic'],
                  postSpawnHeldSeconds=last['monotonic']-j['clientSpawned']['monotonic'],heldActualMapSamples=len(maprows))
                stored={'holdStatuses':held,'postLogoutStatuses':after,'onlineList':j['onlineList'],'logoutList':j['logoutList']}
            details[label]=record
        assert details['off']['physicalSHA']==details['off-cold']['physicalSHA']
        members={n:{'bytes':z.getinfo(n).file_size,'sha256':sha(z.read(n))} for n in z.namelist()}
    return {'ciRun':53318273615,'ciJob':165120775204,'ciConclusion':'failure','originalCiIndependentResult':red,'archiveId':18476125236,'outerBytes':32003493,
            'outerSHA':'4c4e145a62781de627ef13bc20473b1f1098ad8d3afbef4b8eea0a83ff6f3f8d','archiveMembers':len(members),'memberProof':members,
            'onlyJsonKindKeyTypeMismatch':True,'normalization':norm,'exactOriginalAuditSourceBlob':'f4ee0582ccae9dcfc5599484d805160752c905e6','replaySourceInverse':True,'replaySourceSHA':derived,
            'originalFullGateReadOnlyReplay':p,'independentPhysicalWalFramesBoth':sum(v['physicalFrames'] for v in details.values()),
            'actualNativeHostedJoinEvidence':True,'actualNexuz':False,'originalStrictMovementNotRun':True,'productionAcceptance':False,
            'priorPhysicalRawAckExact113':True,'phases':details},stored

if __name__=='__main__':
    assert len(sys.argv)==4,'usage: audit_archive.py actual.zip prior.zip repo_root'
    repo=pathlib.Path(sys.argv[3])
    proof,samples=audit(sys.argv[1],sys.argv[2],(repo/'recovery-r16/candidates/stage793-nightly-join-native/audit.py').read_bytes(),
       (repo/'recovery-r16/candidates/saved-area-native-playback/proof.py').read_bytes())
    # No archive/workspace writes.
    print('STAGE793_ARCHIVE_PROOF_JSON')
    print(json.dumps(proof,ensure_ascii=False,sort_keys=True))
    print('STAGE793_ARCHIVE_SAMPLES_JSON')
    print(json.dumps(samples,ensure_ascii=False,sort_keys=True))
